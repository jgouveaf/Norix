from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest
from zipfile import ZipFile

from infra.backup import backup, restore, DBS, FILES


class BackupTest(unittest.TestCase):
    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in DBS + FILES:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                if name in DBS:
                    with closing(sqlite3.connect(path)) as conn:
                        conn.execute("CREATE TABLE test(id INTEGER)")
                else:
                    path.write_bytes(b"experiment")
            store = root / "store"
            backup(root, store)
            snap = next(store.glob("*.zip"))
            target = root / "restore"
            restore(snap, target)
            self.assertEqual((target / FILES[0]).read_bytes(), b"experiment")
            with self.assertRaises(FileExistsError):
                restore(snap, target)
            bad = root / "bad.zip"
            with ZipFile(snap) as src, ZipFile(bad, "w") as dst:
                for name in src.namelist():
                    dst.writestr(name, b"broken" if name == FILES[0] else src.read(name))
            with self.assertRaises(ValueError):
                restore(bad, root / "broken")
