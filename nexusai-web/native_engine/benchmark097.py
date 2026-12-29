"""Compare attention backends on the same local pipeline and seed."""
from pathlib import Path
import tempfile
import time
import sys
from .render import generate

if __name__ == "__main__":
    character = "--character" in sys.argv
    if character:
        sys.argv.remove("--character")
    if len(sys.argv)==1:
        sys.argv.append("D:/NEXUS-runtime/image-models/sd-turbo")
    import torch
    job = dict(width=512,height=512,steps=2,seed=9701,
               prompt="red lighthouse on a rocky island at sunset")
    pipe = None
    if character:
        for mode,prompt in [
            ("old","Sonic the Hedgehog, blue hedgehog with red shoes and white gloves"),
            ("frame","Sonic the Hedgehog, blue hedgehog with red shoes and white gloves, full body in frame, clear silhouette, balanced composition"),
            ("cartoon","Sonic the Hedgehog, clean cartoon illustration, standing upright, red sneakers, white gloves, simple background"),
            ("simple","Sonic the Hedgehog")]:
            for steps in ([2,4] if mode=="simple" else [2]):
                for seed in (9701,9702):
                    job.update(prompt=prompt,steps=steps,seed=seed)
                    pipe,png = generate(job,pipe)
                    (Path(tempfile.gettempdir())/f"nexus097-{mode}-{steps}-{seed}.png").write_bytes(png)
        sys.exit(0)
    for mode in ("cold","sliced","sdpa","sliced","sdpa","detail"):
        if pipe:
            if mode=="sliced":
                pipe.enable_attention_slicing()
            else:
                pipe.disable_attention_slicing()
        if mode=="detail":
            job.update(prompt=job["prompt"]+", wide establishing shot, natural light, fine textures")
        torch.cuda.reset_peak_memory_stats()
        start = time.monotonic()
        pipe,png = generate(job,pipe)
        print(mode,round(time.monotonic()-start,2),round(torch.cuda.max_memory_allocated()/2**20),flush=True)
        (Path(tempfile.gettempdir())/f"nexus097-{mode}.png").write_bytes(png)
