"""Uma inferência pesada por vez, inclusive entre processos Python distintos."""
import os
import time
from contextlib import contextmanager
from pathlib import Path

if os.name == "nt":
    import msvcrt
else:
    import fcntl

SLOT = Path.home() / ".noryzi-gpu.lock"


@contextmanager
def gpu_slot(timeout=150):
    # O sistema libera a trava também se o renderizador for encerrado à força.
    deadline = time.monotonic() + timeout
    with SLOT.open("a+b") as handle:
        while True:
            try:
                if os.name == "nt":
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError as exc:
                if time.monotonic() >= deadline:
                    raise TimeoutError("GPU ocupada") from exc
                time.sleep(.1)
        yield
