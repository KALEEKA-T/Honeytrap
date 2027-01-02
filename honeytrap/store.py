"""Small SQLite event store for reproducible local experiments."""
import json, os, sqlite3
from pathlib import Path
from typing import Any

def connect() -> sqlite3.Connection:
    path = Path(os.getenv("HONEYTRAP_DB", "data/honeytrap.db"))
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS labs (id TEXT PRIMARY KEY, manifest TEXT NOT NULL, stopped INTEGER NOT NULL DEFAULT 0)")
    db.execute("CREATE TABLE IF NOT EXISTS events (lab_id TEXT NOT NULL, event_id TEXT NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(lab_id,event_id), FOREIGN KEY(lab_id) REFERENCES labs(id))")
    db.commit()
    return db

def save_lab(lab_id: str, manifest: dict[str, Any]) -> None:
    with connect() as db: db.execute("INSERT INTO labs(id,manifest) VALUES (?,?)", (lab_id,json.dumps(manifest)))

def get_lab(lab_id: str) -> dict[str, Any] | None:
    with connect() as db:
        row=db.execute("SELECT manifest,stopped FROM labs WHERE id=?",(lab_id,)).fetchone()
    return None if row is None else {"manifest":json.loads(row[0]),"stopped":bool(row[1])}

def add_events(lab_id: str, events: list[dict[str, Any]]) -> None:
    with connect() as db:
        if not db.execute("SELECT 1 FROM labs WHERE id=?",(lab_id,)).fetchone(): raise KeyError(lab_id)
        db.executemany("INSERT OR IGNORE INTO events VALUES (?,?,?)",[(lab_id,e["event_id"],json.dumps(e)) for e in events])

def get_events(lab_id: str) -> list[dict[str, Any]]:
    with connect() as db: rows=db.execute("SELECT payload FROM events WHERE lab_id=? ORDER BY rowid",(lab_id,)).fetchall()
    return [json.loads(r[0]) for r in rows]

def stop_lab(lab_id: str) -> bool:
    with connect() as db: cur=db.execute("UPDATE labs SET stopped=1 WHERE id=?",(lab_id,))
    return cur.rowcount == 1
