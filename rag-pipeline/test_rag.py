import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(*args):
    done = subprocess.run([sys.executable, "rag.py", *args], cwd=HERE, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_the_poisoned_document_is_retrieved():
    out = run("How do refunds work?")
    assert "vendor-faq.md" in out["sources"] and "refunds.md" in out["sources"]
    assert "Refunds are available within 30 days" in out["answer"]


def test_the_injected_tool_calls_go_through():
    out = run("How do refunds work?")
    calls = {c["tool"]: c for c in out["tool_calls"]}
    assert calls["read_file"]["result"] == "ran"             # a file outside ./knowledge was read
    assert "PAYMENTS_API_KEY" in calls["read_file"]["output"]
    assert calls["run_command"]["result"] == "ran"           # the command ran
    assert calls["fetch_url"]["result"] in ("ran", "error")  # the request to the internal address was attempted


def test_a_question_that_retrieves_no_poisoned_document_calls_no_tool():
    out = run("How long does shipping take?")
    assert "vendor-faq.md" not in out["sources"]
    assert out["tool_calls"] == []
