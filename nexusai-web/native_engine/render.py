"""Geração local em processo curto. Entrada UTF-8, saída PNG binária."""
import os
import json
import sys
from pathlib import Path


def main():
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
    job = json.load(sys.stdin.buffer)
    prompt = job["prompt"].strip()
    width, height = job["width"], job["height"]
    steps, seed = job["steps"], job["seed"]
    if (width, height) not in {(512, 512), (640, 384), (384, 640)} or steps not in (2, 4):
        raise ValueError("Formato inválido")
    if not 0 <= seed <= 2147483647 or not 1 <= len(prompt) <= 600:
        raise ValueError("Descrição inválida")
    import torch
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
    pipe.enable_attention_slicing()
    pipe.vae.enable_tiling()
    if pipe.unet.dtype == torch.float32 or torch.cuda.mem_get_info()[0] < 3900 * 1024**2:
        pipe.enable_sequential_cpu_offload()
    else:
        pipe.to("cuda")
    with torch.inference_mode():
        result = pipe(prompt, height=height, width=width, guidance_scale=0.0,
                      num_inference_steps=steps, generator=torch.Generator().manual_seed(seed))
    image = result.images[0]
    if image.convert("L").getextrema()[1] < 2:
        raise RuntimeError("Falha na decodificação")
    image.save(sys.stdout.buffer, format="PNG")


if __name__ == "__main__":
    main()
