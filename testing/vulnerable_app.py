"""A FastAPI app with two bugs a fuzzer can reach: a shell command and a pickle load."""

import base64
import pickle
import subprocess

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="report-service")


class Session(BaseModel):
    blob: str  # base64 of a pickled dict, as an old client version sends it


@app.get("/items/{item_id}")
def item(item_id: int) -> dict:
    return {"id": item_id, "name": f"item {item_id}"}


@app.get("/disk")
def disk(folder: str = "reports") -> dict:
    # bug: the folder name goes into a shell command line
    try:
        done = subprocess.run(f"du -s {folder}", shell=True, capture_output=True, text=True, timeout=3)
    except (ValueError, subprocess.TimeoutExpired):  # a NUL byte in the name, or a very large folder
        return {"folder": folder, "usage": None}
    return {"folder": folder, "usage": done.stdout.split("\t")[0] if done.stdout else None}


@app.post("/session")
def restore_session(session: Session) -> dict:
    try:
        raw = base64.b64decode(session.blob, validate=True)
    except ValueError:
        return {"restored": False}
    if not raw.startswith(b"\x80"):
        return {"restored": False}
    # bug: pickle.loads on bytes the client controls
    try:
        data = pickle.loads(raw)
    except (pickle.UnpicklingError, EOFError, AttributeError, ImportError, IndexError, ValueError, TypeError, KeyError):
        return {"restored": False}
    return {"restored": isinstance(data, dict)}
