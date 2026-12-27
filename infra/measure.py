"""Compare os quatro servidores locais no Windows (pip install psutil)."""
import json
from pathlib import Path
from statistics import median
import subprocess
import time
from urllib.request import Request, urlopen
import psutil

ports = (3000, 8002, 8003, 8010)
base = Path(__file__).resolve().parents[1] / "nexusai-web"


def sample():
    processes = {c.laddr.port: psutil.Process(c.pid) for c in psutil.net_connections()
                 if c.status == "LISTEN" and c.laddr.port in ports and c.laddr.ip == "127.0.0.1"}
    rows = {}
    for port in ports:
        p = processes[port]
        values = [i.memory_info() for i in [p] + p.children(recursive=True)]
        rows[str(port)] = [sum(getattr(info, k) for info in values) / 2**20 for k in ("rss", "private")]
    rows["total"] = [sum(v[i] for v in rows.values()) for i in (0,1)]
    return rows


def report():
    snapshots = []
    for _ in range(5):
        snapshots.append(sample())
        time.sleep(1)
    print({k: [round(median(s[k][i] for s in snapshots),1) for i in (0,1)] for k in snapshots[0]}, flush=True)
    subprocess.run(["nvidia-smi","--query-gpu=memory.used","--format=csv"])


def query():
    token = next(l.split("=",1)[1].strip().strip('"') for l in (base/".env").read_text(encoding="utf-8-sig").splitlines() if l.startswith("NEXUS_ENGINE_TOKEN="))
    body = dict(model="nexus-0.7", messages=[dict(role="user",content="Quanto é 9 mais 8? Responda apenas o número.")], options=dict(num_predict=32))
    req = Request("http://127.0.0.1:8002/api/chat",data=json.dumps(body).encode(),headers={"X-Nexus-Token":token})
    t = time.monotonic()
    with urlopen(req,timeout=200) as response:
        text = ""
        for line in response:
            data = json.loads(line)
            if "error" in data:
                raise RuntimeError(data["error"])
            if not text:
                print("Primeiro trecho (s)",round(time.monotonic()-t,2),flush=True)
            text += data.get("message",{}).get("content","")
        print("Resposta", text, flush=True)
        assert "17" in text


if __name__ == "__main__":
    import sys
    if "--query" in sys.argv:
        query()
    report()
