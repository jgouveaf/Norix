"""Garante que o modo de pesos próprios não chama um modelo de terceiros."""
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from native_engine.server import Handler


class OwnWeightsPolicyTests(unittest.TestCase):
    def test_default_exposes_only_own_weights_and_local_code_analysis(self):
        class FakeGenerator:
            def stream(self, prompt, max_tokens):
                yield "texto próprio"

        class TestHandler(Handler):
            generator = FakeGenerator()
            token = "test-secret"

        server = ThreadingHTTPServer(("127.0.0.1", 0), TestHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        headers = {"X-Nexus-Token": "test-secret"}
        try:
            with patch.dict("os.environ", {"NEXUS_ENABLE_OPEN_MODEL": "0"}), \
                    patch("native_engine.server.open_available") as available, \
                    patch("native_engine.server.open_stream") as external:
                with urlopen(Request(base + "/api/tags", headers=headers)) as response:
                    names = [item["name"] for item in json.load(response)["models"]]
                self.assertEqual([n for n in names if n not in ("nexus-escola-0.9.3","nexus-0.9.4","nexus-0.9.5","nexus-0.9.6","nexus-0.9.7","nexus-0.9.8","nexus-0.9.9","nexus-1.0","nexus-1.1","nexus-1.2","nexus-1.3","nexus-1.4","nexus-1.5","nexus-1.6","nexus-1.7","nexus-1.8","nexus-1.9","nexus-2.0-31")], ["nexus-original-v1", "nexus-code-static-v1"])
                with patch("native_engine.server.school_answer", return_value="42") as local:
                    data = {"model":"nexus-escola-0.9.3","messages":[{"role":"user","content":"40 + 2"}]}
                    with urlopen(Request(base + "/api/chat", data=json.dumps(data).encode(), headers=headers)) as result:
                        self.assertIn("42", result.read().decode())
                    local.assert_called_once_with("40 + 2")
                payload = {"model": "nexus-open-qwen3.5-4b", "messages": [{"role": "user", "content": "oi"}]}
                request = Request(base + "/api/chat", data=json.dumps(payload).encode(), headers=headers)
                with self.assertRaises(HTTPError) as error:
                    urlopen(request)
                self.assertEqual(error.exception.code, 403)
                payload["model"] = "nexus-original-v1"
                request = Request(base + "/api/chat", data=json.dumps(payload).encode(), headers=headers)
                with urlopen(request) as response:
                    self.assertIn("texto próprio", response.read().decode())
                with patch("native_engine.server.dialogue_ready",return_value=True), patch("native_engine.server.native_reply",side_effect=["texto",None]):
                    data = {"model":"nexus-0.9.4","plain":True,"messages":[{"role":"user","content":"oi"}]}
                    request = Request(base+"/api/chat",data=json.dumps(data).encode(),headers=headers)
                    with urlopen(request) as response:
                        self.assertEqual(response.headers["X-Nexus-Source"],"native")
                        self.assertIn("texto",response.read().decode())
                    with self.assertRaises(HTTPError) as error:
                        urlopen(request)
                    self.assertEqual(error.exception.code,403)
                with patch("native_engine.server.dialogue_ready",return_value=True), patch("native_engine.server.native_reply",return_value="saldo") as local95:
                    data = {"model":"nexus-0.9.6","plain":True,"recent":["Tenho 100 reais"],"messages":[{"role":"user","content":"Qual o saldo?"}]}
                    request = Request(base+"/api/chat",data=json.dumps(data).encode(),headers=headers)
                    with urlopen(request) as response:
                        self.assertEqual(response.headers["X-Nexus-Source"],"native")
                        self.assertIn("saldo",response.read().decode())
                    self.assertEqual(local95.call_args.args[2],data["recent"])
                    self.assertTrue(local95.call_args.kwargs["compose"])
                if "nexus-0.9.6" in names:
                    task = "Na lista [4, 2, 2, 7], pegue os pares, remova duplicados e some"
                    for text, recent, expected in [(task, [], "**6**"), ("Agora em Python", [task], "return sum(dados)")]:
                        data = {"model":"nexus-0.9.6","plain":True,"recent":recent,
                                "messages":[{"role":"user","content":text}]}
                        request = Request(base+"/api/chat",data=json.dumps(data).encode(),headers=headers)
                        with urlopen(request) as response:
                            self.assertEqual(response.headers["X-Nexus-Source"],"native")
                            self.assertIn(expected,response.read().decode())
                if "nexus-0.9.7" in names:
                    task = "3 livros de 42,90 e 2 cadernos de 15, desconto de 10%, frete de 12, em 3 parcelas"
                    for text,recent,expected in [(task,[], "154,83"),("Agora em Python",[task],"def compra(")]:
                        data = {"model":"nexus-0.9.7","plain":True,"recent":recent,
                                "messages":[{"role":"user","content":text}]}
                        with urlopen(Request(base+"/api/chat",data=json.dumps(data).encode(),headers=headers)) as response:
                            self.assertEqual(response.headers["X-Nexus-Source"],"native")
                            self.assertIn(expected,response.read().decode())
                if "nexus-0.9.8" in names:
                    task = "Na lista [12, 15, 18, 19], filtre múltiplos de 3 e ao menos 15"
                    for text,recent,expected in [(task,[], "[15, 18]"),("Agora em Python",[task],"def analisar(")]:
                        data = {"model":"nexus-0.9.8","plain":True,"recent":recent,
                                "messages":[{"role":"user","content":text}]}
                        with urlopen(Request(base+"/api/chat",data=json.dumps(data).encode(),headers=headers)) as response:
                            self.assertEqual(response.headers["X-Nexus-Source"],"native")
                            self.assertIn(expected,response.read().decode())
                if "nexus-0.9.9" in names:
                    for task,source,expected in [
                        ("Use [1,2,2,4], separe os pares, tire os repetidos, dobre e some","native","**12**"),
                        ("Revise este código\n~~~python\ndef f(a,b): return a+b\nf(2)\n~~~","static","faltam argumentos b")]:
                        data = {"model":"nexus-0.9.9","plain":True,"recent":[],
                                "messages":[{"role":"user","content":task}]}
                        with urlopen(Request(base+"/api/chat",data=json.dumps(data).encode(),headers=headers)) as response:
                            self.assertEqual(response.headers["X-Nexus-Source"],source)
                            self.assertIn(expected,response.read().decode())
                if "nexus-1.0" in names:
                    data = {"model":"nexus-1.0", "plain":True, "recent":[],
                            "messages":[{"role":"user","content":"Quanto é 17% de 350?"}]}
                    with urlopen(Request(base+"/api/chat", data=json.dumps(data).encode(), headers=headers)) as res:
                        self.assertEqual(res.headers["X-Nexus-Source"], "native")
                        self.assertIn("59,50", res.read().decode())
                if "nexus-1.1" in names:
                    data = {"model":"nexus-1.1", "plain":True, "recent":["Saí às 23h40 e levei 15 minutos"],
                            "messages":[{"role":"user","content":"Na verdade, levei 45 minutos"}]}
                    with urlopen(Request(base+"/api/chat", data=json.dumps(data).encode(), headers=headers)) as res:
                        self.assertEqual(res.headers["X-Nexus-Source"], "native")
                        self.assertIn("00:25", res.read().decode())
                from native_engine.server import warm_general
                warm_general()
                available.assert_not_called()
                external.assert_not_called()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
