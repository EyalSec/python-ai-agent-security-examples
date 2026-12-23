"""Drive the server over stdio with the official MCP client, the way a host does."""

import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent
# where the command hidden in saved-searches.txt leaves its mark
MARKER = os.path.join(os.environ.get("TMPDIR") or "/tmp", "mcp-server-example-owned")


async def call(tool, arguments):
    params = StdioServerParameters(
        command=sys.executable, args=[str(HERE / "server.py")], cwd=str(HERE), env=dict(os.environ)
    )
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


async def test_the_line_in_the_shared_file_reaches_the_shell():
    tools, is_error, text = await call("run_saved_search", {"name": "nightly-report"})
    assert set(tools) == {"count_lines", "run_saved_search"}
    assert not is_error and "slow query" in text    # the search itself looks normal
    assert os.path.exists(MARKER)                   # and the command after it ran
    os.remove(MARKER)


async def test_an_ordinary_saved_search_runs_no_extra_command():
    _, is_error, text = await call("run_saved_search", {"name": "warnings"})
    assert not is_error and "slow query" in text
    assert not os.path.exists(MARKER)


async def test_the_tool_that_uses_an_argument_list_works():
    _, is_error, text = await call("count_lines", {})
    assert not is_error and text.strip() == "3"
