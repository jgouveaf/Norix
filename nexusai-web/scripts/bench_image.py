"""Compare dois orçamentos de inferência, sem gravar imagens na conta."""
import io
import json
import subprocess
import sys
import time
from PIL import Image

for steps in (4, 2, 2, 4):
    job = dict(width=640, height=384, seed=901, steps=steps,
               prompt="Gouache painting, red lighthouse on a rocky island at sunset")
    start = time.perf_counter()
    raw = subprocess.run([sys.executable, "-X", "utf8", "-m", "native_engine.render",
                          "D:/NEXUS-runtime/image-models/sd-turbo"],
                         input=json.dumps(job).encode(), stdout=subprocess.PIPE,
                         timeout=300, check=True).stdout
    elapsed = time.perf_counter() - start
    image = Image.open(io.BytesIO(raw))
    assert image.format == "PNG" and image.size == (640, 384)
    assert sum(n > 0 for n in image.convert("L").histogram()) > 50
    print(f"{steps} passos: {elapsed:.2f} s, {len(raw)} bytes", flush=True)
