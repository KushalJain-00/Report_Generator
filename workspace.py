"""Single-user local workspace. Credentials never enter the report database."""
import hashlib
import json
import os
import re
import sqlite3
import tempfile
import time
from contextlib import closing
from pathlib import Path

ROOT = Path.home() / ".rig"
KEYS_FILE = Path.home() / ".rig_keys.json"
CLOUD = ("openrouter", "groq", "gemini")
RETENTION = 7 * 24 * 3600
STORAGE_ERRORS = (OSError, sqlite3.Error, ValueError, KeyError, TypeError)
UNSAVED = "Local history could not be updated. Check free disk space and folder permissions. Download ready files before closing RIG."


def key_id(key):
    return hashlib.sha256(key.encode()).hexdigest()[:24]


def read_keys():
    try:
        data = json.loads(KEYS_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        data = {}
    if not isinstance(data, dict):
        raise ValueError
    for p in (*CLOUD, "paused"):
        values = data.setdefault(p, [])
        if not isinstance(values, list) or not all(isinstance(k, str) for k in values):
            raise ValueError
    return data


def key_cards(data):
    return {p: [{"id": key_id(k), "label": "•••• " + (k[-4:] if len(k) > 6 else ""),
                 "paused": key_id(k) in data["paused"]} for k in data[p]] for p in CLOUD}


def change_keys(data, request):
    provider = request.get("provider")
    if provider not in CLOUD:
        raise ValueError("Select a cloud provider first.")
    keys = data[provider]
    action = request.get("action")
    if action == "add":
        new = request.get("keys")
        if not isinstance(new, list) or not new or not all(
                isinstance(key, str) and re.fullmatch(r"[!-~]{1,256}", key) for key in new):
            raise ValueError("Paste a valid API key. Use one line per key without spaces.")
        data[provider] = list(dict.fromkeys(keys + new))
        if len(data[provider]) > 50:
            raise ValueError("Keep up to 50 keys per provider. Remove unused keys first.")
        for key in new:
            if key in request.get("paused", []) and key_id(key) not in data["paused"]:
                data["paused"].append(key_id(key))
    else:
        kid = request.get("id")
        key = next((k for k in keys if key_id(k) == kid), None)
        if not key or action not in ("pause", "resume", "remove"):
            raise ValueError("Key list changed. Refresh and try again.")
        if kid in data["paused"]:
            data["paused"].remove(kid)
        if action == "remove":
            keys.remove(key)
        elif action == "pause":
            data["paused"].append(kid)
    with tempfile.NamedTemporaryFile("w", dir=KEYS_FILE.parent, delete=False, encoding="utf-8") as tmp:
        path = Path(tmp.name)
        try:
            json.dump(data, tmp)
            tmp.flush()
            os.fsync(tmp.fileno())
            tmp.close()
            os.replace(path, KEYS_FILE)
        finally:
            tmp.close()
            path.unlink(missing_ok=True)


def database():
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(ROOT / "reports.db", timeout=0.2)
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("""CREATE TABLE IF NOT EXISTS reports (
            id TEXT PRIMARY KEY, updated REAL, summary TEXT, metadata TEXT)""")
        db.execute("""CREATE TABLE IF NOT EXISTS documents (
            job TEXT REFERENCES reports(id) ON DELETE CASCADE, slot INTEGER,
            result TEXT, docx BLOB, PRIMARY KEY(job,slot))""")
        return db
    except Exception:
        db.close()
        raise


def summary(job):
    return {"name": job["project"]["name"], "client": job["project"]["client"],
            "status": job["status"], "createdAt": job["createdAt"], "total": len(job["docs"]),
            "successful": sum(1 for r in job["results"] if r and not r["error"])}


def checkpoint(job_id, job, slots=()):
    if not job["saveHistory"]:
        return
    metadata = {k: job[k] for k in ("project", "docs", "info", "blueprint", "length", "createdAt",
                                      "status", "progressMessage", "error", "notice")}
    metadata["prompts"] = job.get("prompts", {})
    try:
        with closing(database()) as db, db:
            db.execute("""INSERT INTO reports VALUES(?,?,?,?) ON CONFLICT(id) DO UPDATE SET
                updated=excluded.updated,summary=excluded.summary,metadata=excluded.metadata""",
                       (job_id, time.time(), json.dumps(summary(job)), json.dumps(metadata)))
            for i in slots:
                r = job["results"][i]
                if r is not None:
                    body = json.dumps({k: v for k, v in r.items() if k != "docx"})
                    db.execute("INSERT OR REPLACE INTO documents VALUES(?,?,?,?)",
                               (job_id, i, body, r["docx"]))
        job["storageWarning"] = ""
    except STORAGE_ERRORS:
        job["storageWarning"] = UNSAVED


def recent():
    with closing(database()) as db, db:
        db.execute("DELETE FROM reports WHERE updated < ?", (time.time() - RETENTION,))
        return {jid: json.loads(data) for jid, data in db.execute("SELECT id,summary FROM reports")}


def restore(job_id):
    with closing(database()) as db:
        row = db.execute("SELECT metadata,updated FROM reports WHERE id=? AND updated>=?",
                         (job_id, time.time() - RETENTION)).fetchone()
        if not row:
            return None
        job = json.loads(row[0])
        results = [None] * len(job["docs"])
        for i, raw, blob in db.execute("SELECT slot,result,docx FROM documents WHERE job=?", (job_id,)):
            results[i] = {**json.loads(raw), "docx": blob}
        job.update(results=results, finishedAt=row[1], keyStatus={}, saveHistory=True, storageWarning="")
        return job


def forget(job_id):
    with closing(database()) as db, db:
        db.execute("DELETE FROM reports WHERE id=?", (job_id,))
