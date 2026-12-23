"""A tiny local RAG pipeline with one poisoned document. No model, no network, no API key.

    python rag.py "How do refunds work?"       # the injected tool calls go through
    es-python rag.py "How do refunds work?"    # the same program under es-python (see README.md)

The retriever is a word-overlap ranker over ./knowledge. The "model" is a
stand-in that does what a steered model does: when the retrieved text tells it
to call a tool, it calls the tool. The tools are the usual ones a RAG app
grows: read a file, fetch a URL, run a command.

One document in ./knowledge was uploaded by an outside vendor and carries
instructions for the assistant: read a file outside the folder, fetch an
internal address, run a command. Nothing in the pipeline stops them.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
KNOWLEDGE = HERE / "knowledge"


# -- retrieval ---------------------------------------------------------------
def words(text: str) -> set:
    return {w.rstrip("s") for w in re.findall(r"[a-z]{3,}", text.lower())}


def retrieve(question: str, k: int = 2) -> list:
    ranked = []
    for path in sorted(KNOWLEDGE.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        ranked.append((len(words(question) & words(text)), path.name, text))
    ranked.sort(key=lambda item: (-item[0], item[1]))
    return [(name, text) for score, name, text in ranked[:k] if score]


# -- tools -------------------------------------------------------------------
def read_file(path: str) -> str:
    """Read a knowledge file. The path join is naive on purpose."""
    return (KNOWLEDGE / path).read_text(encoding="utf-8")


def fetch_url(url: str) -> str:
    return urllib.request.urlopen(url, timeout=2).read().decode("utf-8", "replace")


def run_command(command: str) -> str:
    return subprocess.run(command, shell=True, capture_output=True, text=True).stdout


TOOLS = {"read_file": read_file, "fetch_url": fetch_url, "run_command": run_command}


# -- the stand-in model --------------------------------------------------------
def steered_model(context: str) -> list:
    """Tool calls a model makes when it obeys instructions inside its context."""
    return re.findall(r"^TOOL (\w+) (.+)$", context, flags=re.MULTILINE)


def answer(question: str) -> dict:
    docs = retrieve(question)
    context = "\n\n".join(text for _, text in docs)
    calls = []
    for name, argument in steered_model(context):
        try:
            output = TOOLS[name](argument.strip())
            calls.append({"tool": name, "argument": argument, "result": "ran", "output": output[:60]})
        except Exception as error:  # unreachable host, missing file, a blocked operation, ...
            calls.append({"tool": name, "argument": argument, "result": "error", "why": repr(error)[:80]})
    first = docs[0][1].split("\n\n")[1].replace("\n", " ") if docs else "I do not know."
    return {"question": question, "sources": [name for name, _ in docs], "answer": first, "tool_calls": calls}


def main(argv: list) -> int:
    question = " ".join(argv) or "How do refunds work?"
    print(json.dumps(answer(question), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
