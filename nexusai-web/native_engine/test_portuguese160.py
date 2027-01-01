import json
import os
import unittest
import threading
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from urllib.request import Request,urlopen
from urllib.error import HTTPError

from native_engine.server import Handler,portuguese_ready
from native_engine.portuguese160 import match,reply
from mini_llm_scratch.src.corpus160 import split


class PortugueseTests(unittest.TestCase):
    def test_no_intercept(self):
        for q in ["Não convide Ana para a prova de sexta","Estou nervosa com a prova de hoje?",
                  "Convide Hugo para a viagem de sexta e mande por email",
                  "perdi o telefone no parque","Traduza estou ansiosa com a prova de hoje"]:
            self.assertIsNone(match(q))

    def test_holdout(self):
        train,val,test=split()
        self.assertEqual(len(train)+len(val)+len(test),len({q for q,_ in train+val+test}))
        self.assertFalse({a for _,a in train+val}&{a for _,a in test})

    @unittest.skipUnless(portuguese_ready(),"Treine lab160")
    def test_real_generation(self):
        self.assertIn("prova de amanhã",reply("Estou ansioso com a prova de amanhã"))
        self.assertIn("Ana",reply("Convide Ana para a reunião de sexta"))
        self.assertIn("mochila",reply("Perdi a mochila na escola"))

    @unittest.skipUnless(portuguese_ready(),"Treine lab160")
    def test_no_qwen_even_when_enabled(self):
        class Local(Handler):
            token="test"
        with ThreadingHTTPServer(("127.0.0.1",0),Local) as server, \
                patch.dict(os.environ,{"NEXUS_ENABLE_OPEN_MODEL":"1"}), \
                patch("native_engine.server.open_stream",side_effect=AssertionError) as ext:
            threading.Thread(target=server.serve_forever,daemon=True).start()
            for plain in (True,False):
                payload=dict(model="nexus-1.6",plain=plain,messages=[dict(role="user",content="Descreva a geografia de Marte em oito versos")])
                req=Request(f"http://127.0.0.1:{server.server_port}/api/chat",data=json.dumps(payload).encode(),headers={"X-Nexus-Token":Local.token})
                with self.assertRaises(HTTPError) as ctx:
                    urlopen(req,timeout=30)
                self.assertEqual(ctx.exception.code,403)
            ext.assert_not_called()
            server.shutdown()
