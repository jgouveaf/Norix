"""Memória de contexto, quadro branco e fatos vetoriais no SQLite local."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from threading import Lock

import sqlite_vec

from src.core.state import BlackboardState, Event, TaskStatus


class MemoryStore:
    def __init__(self, path: Path, vector_dim: int = 768):
        if not 1 <= vector_dim <= 4096:
            raise ValueError("Dimensão vetorial inválida.")
        path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.enable_load_extension(True)
        sqlite_vec.load(self.conn)
        self.conn.enable_load_extension(False)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.lock = Lock()
        self.vector_dim = vector_dim
        self.conn.executescript(f"""
            CREATE TABLE IF NOT EXISTS tasks (task_id TEXT PRIMARY KEY, state_json TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT NOT NULL,
                agent TEXT NOT NULL, kind TEXT NOT NULL, message TEXT NOT NULL,
                iteration INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS facts (
                id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT NOT NULL,
                text TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE VIRTUAL TABLE IF NOT EXISTS fact_vectors USING vec0(embedding float[{vector_dim}]);
        """)
        self.conn.commit()

    def close(self) -> None:
        with self.lock:
            self.conn.close()

    def save_state(self, state: BlackboardState) -> None:
        with self.lock, self.conn:
            self.conn.execute("INSERT INTO tasks(task_id,state_json) VALUES (?,?) "
                              "ON CONFLICT(task_id) DO UPDATE SET state_json=excluded.state_json",
                              (state.task_id, state.model_dump_json()))

    def load_state(self, task_id: str) -> BlackboardState | None:
        with self.lock:
            row = self.conn.execute("SELECT state_json FROM tasks WHERE task_id=?", (task_id,)).fetchone()
        return BlackboardState.model_validate_json(row["state_json"]) if row else None

    def recover_interrupted(self) -> int:
        """Resolve tarefas deixadas em RUNNING por encerramento do processo."""
        recovered = 0
        with self.lock, self.conn:
            rows = self.conn.execute("SELECT task_id,state_json FROM tasks").fetchall()
            for row in rows:
                state = BlackboardState.model_validate_json(row["state_json"])
                if state.status is not TaskStatus.RUNNING:
                    continue
                state.status = TaskStatus.BLOCKED
                state.open_issues.append("Execução interrompida pelo reinício do Nexus 2.0.")
                self.conn.execute("UPDATE tasks SET state_json=? WHERE task_id=?",
                                  (state.model_dump_json(), state.task_id))
                self.conn.execute("INSERT INTO events(task_id,agent,kind,message,iteration) VALUES (?,?,?,?,?)",
                                  (state.task_id, "orchestrator", "interrupted", state.open_issues[-1], state.iteration))
                recovered += 1
        return recovered

    def add_event(self, event: Event) -> None:
        with self.lock, self.conn:
            self.conn.execute("INSERT INTO events(task_id,agent,kind,message,iteration) VALUES (?,?,?,?,?)",
                              (event.task_id, event.agent, event.kind, event.message[:4000], event.iteration))

    def events(self, task_id: str) -> list[dict]:
        with self.lock:
            rows = self.conn.execute("SELECT agent,kind,message,iteration,created_at FROM events "
                                     "WHERE task_id=? ORDER BY id", (task_id,)).fetchall()
        return [dict(row) for row in rows]

    def add_fact(self, task_id: str, text: str, vector: list[float]) -> int:
        if not text.strip() or len(text) > 4000 or len(vector) != self.vector_dim:
            raise ValueError("Fato ou embedding inválido.")
        with self.lock, self.conn:
            cursor = self.conn.execute("INSERT INTO facts(task_id,text) VALUES (?,?)", (task_id, text))
            self.conn.execute("INSERT INTO fact_vectors(rowid,embedding) VALUES (?,?)",
                              (cursor.lastrowid, sqlite_vec.serialize_float32(vector)))
            return int(cursor.lastrowid)

    def search(self, vector: list[float], limit: int = 5) -> list[dict]:
        if len(vector) != self.vector_dim or not 1 <= limit <= 20:
            raise ValueError("Consulta vetorial inválida.")
        with self.lock:
            rows = self.conn.execute(
                "SELECT f.task_id,f.text,v.distance FROM fact_vectors v JOIN facts f ON f.id=v.rowid "
                "WHERE v.embedding MATCH ? AND k = ? ORDER BY v.distance",
                (sqlite_vec.serialize_float32(vector), limit)).fetchall()
        return [dict(row) for row in rows]
