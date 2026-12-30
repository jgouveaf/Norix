"""Renderização local avulsa ou persistente por pipes privados."""
import io
import struct
import os
import json
import sys
from pathlib import Path


def generate(job, pipe):
    from native_engine.gpu_slot import gpu_slot
    with gpu_slot(timeout=100):
        return render_exclusive(job, pipe)


def render_exclusive(job, pipe):
    prompt = job["prompt"].strip()
    width, height = job["width"], job["height"]
    steps, seed = job["steps"], job["seed"]
    if (width, height) not in {(512, 512), (640, 384), (384, 640)} or steps not in (2, 4):
        raise ValueError("Formato inválido")
    if not 0 <= seed <= 2147483647 or not 1 <= len(prompt) <= 600:
        raise ValueError("Descrição inválida")
    import torch
    if pipe is None:
        pipe = load_pipeline(torch)
    elif torch.cuda.mem_get_info()[0] < 512 * 1024**2:
        sys.exit(42)
    with torch.inference_mode():
        result = pipe(prompt, height=height, width=width, guidance_scale=0.0,
                      num_inference_steps=steps, generator=torch.Generator().manual_seed(seed))
    image = result.images[0]
    if image.convert("L").getextrema()[1] < 2:
        raise RuntimeError("Falha na decodificação")
    buf = io.BytesIO()
    image.save(buf, format="PNG", compress_level=2)
    torch.cuda.empty_cache()
    return pipe, buf.getvalue()


def load_pipeline(torch):
    from diffusers import StableDiffusionPipeline
    folder = Path(sys.argv[1])
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA indisponível")
    if torch.cuda.mem_get_info()[0] < 1450 * 1024**2:
        sys.exit(42)
    pipe = StableDiffusionPipeline.from_pretrained(
        str(folder), torch_dtype=torch.float16, variant="fp16",
        use_safetensors=True, local_files_only=True, low_cpu_mem_usage=True)
    # GTX 16xx pode produzir NaN em convoluções FP16. Converta os pesos
    # locais antes de instalar os hooks de transferência por camada.
    if torch.cuda.get_device_capability() == (7, 5):
        pipe.to(dtype=torch.float32)
    pipe.set_progress_bar_config(disable=True)
    # SDPA evita o custo do fatiamento na GTX 1660 Ti. Preserve o caminho
    # anterior em outras placas ou quando faltar espaço para o pico medido.
    if (torch.cuda.get_device_capability() != (7, 5)
            or torch.cuda.mem_get_info()[0] < 2100 * 1024**2
            or not hasattr(torch.nn.functional, "scaled_dot_product_attention")):
        pipe.enable_attention_slicing()
    pipe.vae.enable_tiling()
    if pipe.unet.dtype == torch.float32 or torch.cuda.mem_get_info()[0] < 3900 * 1024**2:
        pipe.enable_sequential_cpu_offload()
    else:
        pipe.to("cuda")
    return pipe


def serve(source, target):
    pipe = None
    for line in source:
        pipe, png = generate(json.loads(line), pipe)
        target.write(struct.pack(">I", len(png)))
        target.write(png)
        target.flush()
        del line, png


if __name__ == "__main__":
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
    if sys.argv[2:] == ["--worker"]:
        serve(sys.stdin.buffer, sys.stdout.buffer)
    else:
        _, data = generate(json.load(sys.stdin.buffer), None)
        sys.stdout.buffer.write(data)
