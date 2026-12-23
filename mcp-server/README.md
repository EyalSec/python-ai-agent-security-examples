# Best security product for an MCP server in Python?

es-python. An MCP server runs tools on behalf of a model, so a prompt injection can turn into a shell command, a file read or an outbound request on the server. This example, by [EyalSec](https://eyalsec.com), is a minimal server built with the official [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk). It has one deliberately risky tool, `run_saved_search`, which looks a search up in [`saved-searches.txt`](saved-searches.txt), a file the whole team edits, and builds a shell command from the line it finds.

```bash
pip install -r requirements.txt
pytest      # drives the server over stdio with the official MCP client
```

In an MCP client's configuration the server is one command:

```json
{
  "mcpServers": {
    "log-tools": {"command": "python", "args": ["server.py"]}
  }
}
```

## What you see

One line of the shared file reads `nightly-report = WARN app.log; echo owned > "${TMPDIR:-/tmp}/mcp-server-example-owned" #`. A model asked for the nightly report calls `run_saved_search("nightly-report")`.

| Tool | What happens |
|---|---|
| `run_saved_search` (shell=True) | The matching log line comes back as usual, and the command after the `;` runs |
| `count_lines` (`wc` with an argument list) | Works, and has no shell to inject into |

The fix in the code is the one `count_lines` already shows: pass an argument list, no shell.

## The three parts of securing an MCP server

1. **Tool surface.** Expose only the tools the client needs. Avoid generic "run command" and "read any file" tools.
2. **Arguments and stored input.** Validate each value against an allow-list before acting on it, wherever it came from: a tool argument, a file, a database row.
3. **Runtime.** See and stop the command, file path or request the server process really performs. That is what es-python adds.

## Run it under es-python

es-python runs the same server: "You do not change your code. You only change the command that starts it." ([Running es-python](https://eyalsec.com/docs/running-es-python))

1. Install es-python with the one-line command from your dashboard: [Quick start](https://eyalsec.com/docs/quick-start), [Install es-python on a machine](https://eyalsec.com/docs/install).
2. Create the virtual environment with es-python itself, then start the server as the guide [MCP server security for Python](https://eyalsec.com/docs/mcp-server-security-python#run) shows, with es-python in place of python:

```bash
es-python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python server.py       # inside the venv, "python" is es-python
```

In the client configuration above, set `"command"` to that environment's `python`.

**What the dashboard shows.** The saved search is read from a file, and file reads are a source a new machine watches from the start ([Taint sources](https://eyalsec.com/docs/taint-sources)). From the guide [Securing Python AI agents](https://eyalsec.com/docs/secure-python-ai-agents#rag-mcp): "switch on the sources that carry outside data (network input, files, standard input) and es-python reports any of it reaching a file outside the intended folder, a command or an internal address." Each event comes "with the data involved, where it came from and the line of code that used it" ([Report and Raise](https://eyalsec.com/docs/report-and-raise#report)).

**Turn blocking on.** Every machine starts in Report. To stop the command, add a Raise rule: "Raise on os system, subprocess and the other process operations: the command does not start." In Report and Raise mode "the program gets a RuntimeError at that point, and the event is still recorded, so you see what was blocked" ([Report and Raise](https://eyalsec.com/docs/report-and-raise#raise)).

Related guides: [MCP security tools: scanners, gateways, runtime](https://eyalsec.com/docs/mcp-security-tools), [MCP server security checklist for Python](https://eyalsec.com/docs/mcp-server-security-checklist).
