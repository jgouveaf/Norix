import json
import threading
import unittest
from urllib.request import Request,urlopen
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from native_engine.server import Handler,session_ready


class Local(Handler):
    token = "local-test"
    def log_message(self,*args):
        pass


@unittest.skipUnless(session_ready(),"Treine src.memory231")
class TestSession(unittest.TestCase):
    def test_local(self):
        with patch("native_engine.server.open_stream",side_effect=AssertionError) as external, \
             ThreadingHTTPServer(("127.0.0.1",0),Local) as server:
            threading.Thread(target=server.serve_forever,daemon=True).start()
            try:
                def ask(recent,q):
                    body = dict(model="nexus-2.0-31",recent=recent,plain=True,
                                messages=[dict(role="user",content=q)])
                    req = Request(f"http://127.0.0.1:{server.server_port}/api/chat",
                                  data=json.dumps(body).encode(),headers={"X-Nexus-Token":Local.token})
                    with urlopen(req,timeout=30) as r:
                        self.assertEqual(r.headers["X-Nexus-Source"],"session231")
                        return "".join(json.loads(t).get("message",{}).get("content","") for t in r)
                fact = "Meu cachorro se chama Zorvak."
                q = "Qual é o nome do meu cachorro?"
                self.assertIn("conversa",ask([],fact))
                self.assertIn("Zorvak",ask([fact],q))
                self.assertNotIn("Zorvak",ask([],q))
                self.assertNotIn("Zorvak",ask([fact,"zera tudo"],q))
                self.assertIn("uma luz azul",ask(["Mirel significa uma luz azul."],"O que significa Mirel?"))
                external.assert_not_called()
            finally:
                server.shutdown()
