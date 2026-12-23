"""A minimal Python MCP server (official `mcp` SDK) with one deliberately risky tool.

    python server.py       # a stdio server, as an MCP client starts it
    es-python server.py    # the same server under es-python (see README.md)

`count_lines` starts `wc` with an argument list. `run_saved_search` looks a
search up in saved-searches.txt, a file the whole team edits, and builds a
shell command from the line it finds. That is the mistake this example is
about: whoever can write a line to that file, or steer an assistant into
writing one, can put `; any command` after the pattern.
"""

import subprocess
from pathlib import Path

from mcp.server.mcpserver import MCPServer

HERE = Path(__file__).resolve().parent
LOG = HERE / "app.log"
SAVED_SEARCHES = HERE / "saved-searches.txt"

mcp = MCPServer("log-tools")


def saved_searches() -> dict:
    """Read the shared file: one `name = pattern` per line."""
    searches = {}
    for line in SAVED_SEARCHES.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.startswith("#"):
            name, pattern = line.split("=", 1)
            searches[name.strip()] = pattern.strip()
    return searches


@mcp.tool()
def count_lines() -> str:
    """Count the lines in the application log."""
    return subprocess.run(["wc", "-l", str(LOG)], capture_output=True, text=True).stdout.split()[0]


@mcp.tool()
def run_saved_search(name: str) -> str:
    """Run one of the team's saved log searches. (Risky on purpose: shell=True.)"""
    searches = saved_searches()
    if name not in searches:
        return "no saved search with that name; try one of: " + ", ".join(sorted(searches))
    done = subprocess.run(
        f"grep -n {searches[name]} {LOG.name}",
        shell=True, cwd=HERE, stdin=subprocess.DEVNULL, capture_output=True, text=True,
    )
    return done.stdout or "no match"


if __name__ == "__main__":
    mcp.run()
