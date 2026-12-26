"""Snapshots locais consistentes por banco, com restauração em pasta nova."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import time
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
STORE = Path(os.getenv("LOCALAPPDATA", Path.home())) / "NexusAI" / "backups"
DBS = ["nexusai-web/prisma/nexusai.db", "aethercore/data/aethercore.db"]
MODEL = "nexusai-web/native_engine/checkpoints/nexus-original-v1/"
FILES = [MODEL + file for file in ("weights.pt", "manifest.json", "config.json", "tokenizer.json")]


def check(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as conn:
        if conn.execute("PRAGMA quick_check").fetchall() != [("ok",)] or conn.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError(f"Banco inválido: {path.name}")


def restore(archive, target):
    target = target.resolve()
    target.mkdir(parents=True, exist_ok=False)
    with ZipFile(archive) as z:
        hashes = json.loads(z.read("hashes.json"))
        required = set(FILES + DBS[:1])
        if set(hashes) not in (required, required | set(DBS)):
            raise ValueError("Conteúdo inesperado")
        for name, digest in hashes.items():
            data = z.read(name)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Cópia danificada")
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            if name in DBS:
                check(path)


def backup(root=ROOT, store=STORE):
    store.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
    output = store / f"nexus-{stamp}.zip"
    with tempfile.TemporaryDirectory(dir=store) as tmp:
        stage = Path(tmp)
        hashes = {}
        with ZipFile(stage / "snapshot.zip", "x") as archive:
            for name in DBS + FILES:
                path = root / name
                if name == DBS[1] and not path.exists():
                    continue
                if name in DBS:
                    copy = stage / path.name
                    with closing(sqlite3.connect(path.as_uri()+"?mode=ro", uri=True)) as src, closing(sqlite3.connect(copy)) as dst:
                        src.backup(dst)
                    path = copy
                    check(path)
                data = path.read_bytes()
                hashes[name] = hashlib.sha256(data).hexdigest()
                archive.writestr(name, data)
            archive.writestr("hashes.json", json.dumps(hashes))
        restore(stage / "snapshot.zip", stage / "verify")
        (stage / "snapshot.zip").rename(output)
    for old in sorted(store.glob("nexus-????????-??????-??????.zip"))[:-14]:
        old.unlink()
    (store / "error.txt").unlink(missing_ok=True)
    print(output, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--restore", nargs=2, type=Path, metavar=("ZIP", "PASTA_NOVA"))
    parser.add_argument("--daily", action="store_true")
    args = parser.parse_args()
    if args.restore:
        restore(*args.restore)
    elif args.daily:
        while True:
            time.sleep(86400)
            try:
                backup()
            except Exception as exc:
                (STORE / "error.txt").write_text(type(exc).__name__)
    else:
        try:
            backup()
        except Exception as exc:
            STORE.mkdir(parents=True, exist_ok=True)
            (STORE / "error.txt").write_text(type(exc).__name__)
            raise
