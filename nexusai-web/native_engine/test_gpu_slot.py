import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from native_engine.gpu_slot import gpu_slot


class SlotTest(unittest.TestCase):
    def test_timeout_and_release_on_error(self):
        with tempfile.TemporaryDirectory() as tmp, patch("native_engine.gpu_slot.SLOT", Path(tmp)/"gpu"):
            with self.assertRaises(RuntimeError):
                with gpu_slot(timeout=0):
                    with self.assertRaises(TimeoutError):
                        with gpu_slot(timeout=0):
                            self.fail("Dois donos da GPU")
                    raise RuntimeError("Renderizador interrompido")
            with gpu_slot(timeout=0):
                pass
