import io
import unittest
from unittest.mock import patch
from native_engine import render


class TestRender(unittest.TestCase):
    def test_pipe(self):
        model = object()
        output = io.BytesIO()
        with patch.object(render, "generate", side_effect=[(model, b"abc"), (model, b"d")]) as fn:
            render.serve(io.BytesIO(b'{"seed": 1}\n{"seed": 2}\n'), output)
        self.assertEqual(fn.call_args_list[0].args, ({"seed": 1}, None))
        self.assertEqual(fn.call_args_list[1].args, ({"seed": 2}, model))
        self.assertEqual(output.getvalue(), b"\0\0\0\3abc\0\0\0\1d")

    def test_bad_job(self):
        job = dict(width=640, height=384, steps=2, seed=901, prompt="casa")
        for change in [dict(width=1280), dict(seed=-1), dict(prompt=" "), dict(steps=5)]:
            with self.assertRaises(ValueError):
                render.generate(job | change, None)
