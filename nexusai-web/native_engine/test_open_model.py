"""Testes da ponte de streaming do modelo aberto, sem baixar pesos."""
import io
import json
import unittest
from unittest.mock import patch

from native_engine import open_model


class OpenModelTests(unittest.TestCase):
    def test_extracts_visible_text_only(self):
        events = [
            {"choices": [{"delta": {"reasoning_content": "interno"}}]},
            {"choices": [{"delta": {"content": "Olá"}}]},
            {"choices": [{"delta": {"content": ", mundo"}}]},
        ]
        body = b"".join(("data: " + json.dumps(event) + "\n\n").encode() for event in events)
        self.assertEqual("".join(open_model.deltas(io.BytesIO(body + b"data: [DONE]\n"))), "Olá, mundo")

    def test_vision_rejects_remote_and_previous_version(self):
        for version in ("nexus-0.6", "nexus-0.7"):
            with self.assertRaises(ValueError):
                open_model.open_stream([{"role":"user","content":"oi"}], release=version, image="https://invalid.example/a.jpg")

    def test_vision_discovery(self):
        with patch.dict("os.environ", {"NEXUS_ENGINE_TOKEN":"a" * 40}):
            for active in (True, False):
                props = json.dumps({"modalities":{"vision":active}}).encode()
                with patch.object(open_model, "urlopen", return_value=io.BytesIO(props)):
                    self.assertEqual(open_model.vision_available(), active)

    def test_requires_last_user_message(self):
        with self.assertRaises(ValueError):
            open_model.open_stream([{"role": "assistant", "content": "oi"}])

    def test_reports_token_limit_instead_of_claiming_completion(self):
        body = b'data: {"choices":[{"delta":{"content":"codigo parcial"}}]}\n\n'
        body += b'data: {"choices":[{"delta":{},"finish_reason":"length"}]}\n\n'
        stream = open_model.deltas(io.BytesIO(body))
        self.assertEqual(next(stream), "codigo parcial")
        with self.assertRaisesRegex(RuntimeError, "limite de tamanho"):
            next(stream)

    def test_sends_history_to_local_server(self):
        with patch.dict("os.environ", {"NEXUS_ENGINE_TOKEN": "a" * 40}), patch.object(open_model, "urlopen", return_value=io.BytesIO()) as call:
            open_model.open_stream([{"role": "assistant", "content": "resposta"}, {"role": "user", "content": "pergunta"}], 32)
        request = call.call_args.args[0]
        payload = json.loads(request.data)
        self.assertEqual(request.full_url, "http://127.0.0.1:8003/v1/chat/completions")
        self.assertEqual(payload["messages"][-2:], [{"role": "assistant", "content": "resposta"}, {"role": "user", "content": "pergunta"}])
        self.assertEqual(payload["max_tokens"], 32)


if __name__ == "__main__":
    unittest.main()
