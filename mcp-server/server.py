"""A minimal Python MCP server (official `mcp` SDK) with one deliberately risky tool.

    python server.py                                                    # as written
    python -m eyalsec_guard --block command,code --allow-command '^wc$' server.py   # guarded

`count_lines` starts `wc` with an argument list. `search_log` builds a shell
command from its argument, which is the mistake this example is about: a model
steered by a prompt injection can put `; any command` in the pattern.
"""

import subprocess
from pathlib import Path

from mcp.server.mcpserver import MCPServer

LOG = Path(__file__).resolve().parent / "app.log"

mcp = MCPServer("log-tools")


@mcp.tool()
def count_lines() -> str:
    """Count the lines in the application log."""
    return subprocess.run(["wc", "-l", str(LOG)], capture_output=True, text=True).stdout.split()[0]


@mcp.tool()
def search_log(pattern: str) -> str:
    """Return the log lines that match a pattern. (Risky on purpose: shell=True.)"""
    done = subprocess.run(f"grep -n {pattern} {LOG}", shell=True, capture_output=True, text=True)
    return done.stdout or "no match"


if __name__ == "__main__":
    mcp.run()
