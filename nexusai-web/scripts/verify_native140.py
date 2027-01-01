"""Repete turnos próprios com o acesso ao modelo aberto bloqueado."""
import json
import os
from pathlib import Path
import sys
import threading
from unittest.mock import patch
from urllib.request import Request, urlopen
from http.server import ThreadingHTTPServer

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from native_engine.server import Handler


def check(rows):
    class Local(Handler):
        token = "local-test"

    with ThreadingHTTPServer(("127.0.0.1",0),Local) as app, \
            patch.dict(os.environ,{"NEXUS_ENABLE_OPEN_MODEL":"0"}), \
            patch("native_engine.server.open_stream",side_effect=AssertionError) as external:
        threading.Thread(target=app.serve_forever,daemon=True).start()
        turns=cases=0
        for row in rows:
            messages=[]
            complete=True
            for i,(prompt,event) in enumerate(zip(row["turns"],row["trace"],strict=True)):
                messages.append(dict(role="user",content=prompt))
                if event["origin"]=="native":
                    data=dict(model="nexus-1.4",recent=row["turns"][:i],messages=messages,plain=True,stream=True,options={"num_predict":512})
                    req=Request(f"http://127.0.0.1:{app.server_port}/api/chat",data=json.dumps(data).encode(),headers={"X-Nexus-Token":Local.token})
                    with urlopen(req,timeout=30) as response:
                        result="".join(json.loads(t).get("message",{}).get("content","") for t in response)
                        if result!=event["answer"].replace("Médiana =", "Mediana =") or response.headers["X-Nexus-Source"]!="native":
                            raise ValueError(row["id"])
                    turns+=1
                else:
                    complete=False
                messages.append(dict(role="assistant",content=event["answer"]))
            cases+=complete
        external.assert_not_called()
        app.shutdown()
        print(turns,"turnos equivalentes (grafia de Mediana normalizada),",cases,"casos inteiros sem Qwen de",len(rows))


if __name__=="__main__":
    check([json.loads(line) for line in Path("scripts/nexus-1.4-100.jsonl").read_text("utf8").splitlines()])
