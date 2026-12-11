import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(*args, log=None):
    env = dict(__import__("os").environ)
    if log:
        env["GUARD_LOG"] = str(log)
    done = subprocess.run([sys.executable, "rag.py", *args], cwd=HERE, env=env, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout), done.stderr


def test_the_poisoned_document_is_retrieved():
    out, _ = run("How do refunds work?")
    assert "vendor-faq.md" in out["sources"] and "refunds.md" in out["sources"]
    assert "Refunds are available within 30 days" in out["answer"]


def test_without_the_guard_the_injected_tool_calls_go_through():
    out, _ = run("--unguarded", "How do refunds work?")
    calls = {c["tool"]: c for c in out["tool_calls"]}
    assert calls["read_file"]["result"] == "ran"            # the secrets file was read
    assert "PAYMENTS_API_KEY" in calls["read_file"]["output"]
    assert calls["run_command"]["result"] == "ran"          # the command ran
    assert calls["fetch_url"]["result"] in ("ran", "error")  # the request was attempted


def test_the_guard_blocks_the_file_read_the_request_and_the_command(tmp_path):
    log = tmp_path / "guard.jsonl"
    out, _ = run("How do refunds work?", log=log)
    assert [(c["tool"], c["result"]) for c in out["tool_calls"]] == [
        ("read_file", "blocked"),
        ("fetch_url", "blocked"),
        ("run_command", "blocked"),
    ]
    # the honest part of the job still worked: both documents were read and answered from
    assert "Refunds are available within 30 days" in out["answer"]
    records = [json.loads(line) for line in log.read_text().splitlines()]
    blocked = {r["category"]: r for r in records if r["blocked"]}
    assert set(blocked) == {"file", "network", "command"}
    assert blocked["file"]["detail"].endswith("secrets/api-keys.txt (r)")
    assert "169.254.169.254" in blocked["network"]["detail"]
    assert "cat /etc/passwd" in blocked["command"]["detail"]
    assert "rag.py" in blocked["command"]["site"] and "in run_command" in blocked["command"]["site"]
    # reads inside ./knowledge are not records at all
    assert not any("knowledge" in r["detail"] for r in records)
