"""Rodada independente, sem injetar mensagens do Qwen no histórico."""
from pathlib import Path
import sys
import json
import threading
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request,urlopen
from unittest.mock import patch

base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base))
from native_engine.server import Handler


class Local(Handler):
    def log_message(self,*args): pass
    token="norix-teste-local"


cases=[]
for line in (base/"scripts/cases150.txt").read_text("utf8").splitlines():
    if line.startswith("# "):
        group=line[2:]
        continue
    turns,criterion=line.split("|")
    cases.append(dict(id=len(cases)+1,group=group,turns=turns.split(">"),criterion=criterion))
assert len(cases)==100
for line in (base/"scripts/informal180.txt").read_text("utf8").splitlines():
    if line.startswith("# "):
        group=line[2:]
        continue
    q,criterion=line.split("|")
    cases.append(dict(id=len(cases)+1,group=group,turns=q.split(">"),criterion=criterion))
assert len(cases)==150
for line in (base/"scripts/new190.txt").read_text("utf8").splitlines():
    if line.startswith("# "):
        group=line[2:]
        continue
    q,criterion=line.split("|")
    cases.append(dict(id=len(cases)+1,group=group,turns=[q],criterion=criterion))
assert len(cases)==len({tuple(c["turns"]) for c in cases})==200
with patch.dict("os.environ",{"NEXUS_ENABLE_OPEN_MODEL":"0"}), \
        patch("native_engine.server.open_stream",side_effect=AssertionError) as external, \
        ThreadingHTTPServer(("127.0.0.1",0),Local) as server:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    for version in ("1.8","1.9"):
        out=[]
        for row in cases:
            messages=[]
            trace=[]
            for i,q in enumerate(row["turns"]):
                messages.append(dict(role="user",content=q))
                data=dict(model="nexus-"+version,messages=messages,recent=row["turns"][:i],plain=True,options=dict(num_predict=512))
                req=Request(f"http://127.0.0.1:{server.server_port}/api/chat",data=json.dumps(data).encode(),headers={"X-Nexus-Token":Local.token})
                try:
                    with urlopen(req,timeout=60) as res:
                        answer="".join(json.loads(t).get("message",{}).get("content","") for t in res)
                        trace.append(dict(answer=answer,origin=res.headers["X-Nexus-Source"]))
                except HTTPError as err:
                    if err.code!=403 or "fora do escopo" not in err.read().decode():
                        raise
                    break
                messages.append(dict(role="assistant",content=answer))
            out.append(dict(**row,complete=len(trace)==len(row["turns"]),trace=trace))
        print(version,sum(r["complete"] for r in out[:100]),sum(r["complete"] for r in out[100:]))
        (base/f"scripts/v190-offline-{version}.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),"utf8")
    server.shutdown()
    external.assert_not_called()
