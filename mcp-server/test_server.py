"""Drive the server over stdio with the official MCP client, the way a host does."""

import json
import os
import sys
import tempfile
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent
MARKER = os.path.join(tempfile.gettempdir(), "mcp-server-example-owned")
# what a steered model sends as the "pattern"
INJECTED = f"WARN {HERE / 'app.log'}; echo owned > {MARKER} #"

PLAIN = [str(HERE / "server.py")]


def guarded(log):
    return [
        "-m", "eyalsec_guard", "--block", "command,code", "--allow-command", "^wc$",
        "--log", str(log), str(HERE / "server.py"),
    ]


async def call(server_args, tool, arguments):
    params = StdioServerParameters(command=sys.executable, args=server_args, cwd=str(HERE))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = [t.name for t in (await session.list_tools()).tools]
            result = await session.call_tool(tool, arguments)
            text = "".join(getattr(c, "text", "") for c in result.content)
            return tools, bool(getattr(result, "is_error", getattr(result, "isError", False))), text


def setup_function():
    if os.path.exists(MARKER):
        os.remove(MARKER)


async def test_without_the_guard_the_injected_command_runs():
    tools, is_error, text = await call(PLAIN, "search_log", {"pattern": INJECTED})
    assert set(tools) == {"count_lines", "search_log"}
    assert not is_error and "slow query" in text
    assert os.path.exists(MARKER)
    os.remove(MARKER)


async def test_under_the_guard_the_risky_tool_call_is_blocked(tmp_path):
    log = tmp_path / "guard.jsonl"
    _, is_error, text = await call(guarded(log), "search_log", {"pattern": INJECTED})
    assert is_error and "search_log" in text   # the client gets a tool error
    assert not os.path.exists(MARKER)
    (record,) = [json.loads(line) for line in log.read_text().splitlines()]
    assert record["category"] == "command" and record["blocked"] is True
    assert "echo owned" in record["detail"]
    assert "server.py" in record["site"] and "in search_log" in record["site"]


async def test_under_the_guard_the_allowed_tool_still_works(tmp_path):
    log = tmp_path / "guard.jsonl"
    _, is_error, text = await call(guarded(log), "count_lines", {})
    assert not is_error and text.strip() == "3"
    (record,) = [json.loads(line) for line in log.read_text().splitlines()]
    assert record["category"] == "command" and record["blocked"] is False
    assert record["detail"].startswith("wc -l")
