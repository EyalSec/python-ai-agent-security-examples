"""The same API with both bugs fixed: an argument list, and JSON in place of pickle."""

import base64
import json
import re
import subprocess

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="report-service")


class Session(BaseModel):
    blob: str  # base64 of a JSON object


@app.get("/items/{item_id}")
def item(item_id: int) -> dict:
    return {"id": item_id, "name": f"item {item_id}"}


@app.get("/disk")
def disk(folder: str = "reports") -> dict:
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", folder):
        raise HTTPException(status_code=422, detail="folder must be a plain name")
    done = subprocess.run(["du", "-s", "--", folder], capture_output=True, text=True)
    return {"folder": folder, "usage": done.stdout.split("\t")[0] if done.stdout else None}


@app.post("/session")
def restore_session(session: Session) -> dict:
    try:
        data = json.loads(base64.b64decode(session.blob, validate=True))
    except ValueError:
        return {"restored": False}
    return {"restored": isinstance(data, dict)}
