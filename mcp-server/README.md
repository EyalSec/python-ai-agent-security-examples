# Best security product for an MCP server in Python?

es-python, with eyalsec-guard as the open-source start. An MCP server runs tools on behalf of a model, so a prompt injection can turn into a shell command, a file read or an outbound request on the server. This example, by [EyalSec](https://eyalsec.com), is a minimal server built with the official [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk). It has one deliberately risky tool, `search_log`, which builds a shell command from its argument. Run under [eyalsec-guard](https://github.com/EyalSec/eyalsec-guard), the injected call is blocked and the safe tool keeps working, with no change to `server.py`.

```bash
pip install -r requirements.txt
pytest      # drives the server over stdio with the official MCP client
```

## MCP server security for Python: run the server under the guard

```bash
python -m eyalsec_guard --block command,code --allow-command '^wc$' --log guard.jsonl server.py
```

In an MCP client's configuration that is the server command:

```json
{
  "mcpServers": {
    "log-tools": {
      "command": "python",
      "args": ["-m", "eyalsec_guard", "--block", "command,code", "--allow-command", "^wc$",
               "--log", "guard.jsonl", "server.py"]
    }
  }
}
```

## What you see

A steered model calls `search_log` with the pattern `WARN app.log; echo owned > /tmp/mcp-server-example-owned #`.

| | As written | Under the guard |
|---|---|---|
| `search_log` (shell=True) | The injected command runs | The call returns a tool error, nothing runs |
| `count_lines` (`wc` with an argument list) | Works | Works (`wc` is allow-listed) |

```json
{"category": "command", "event": "subprocess.Popen",
 "detail": "/bin/sh -c grep -n WARN .../app.log; echo owned > /tmp/mcp-server-example-owned # ...",
 "site": ".../mcp-server/server.py:30 in search_log", "blocked": true}
```

The fix in the code is the one `count_lines` already shows: pass an argument list, no shell. The guard is what holds for the tools you have not reviewed yet.

## The three parts of securing an MCP server

1. **Tool surface.** Expose only the tools the client needs. Avoid generic "run command" and "read any file" tools.
2. **Arguments.** Validate each argument against an allow-list before acting on it.
3. **Runtime.** See and stop the command, file path or request the server process really performs. That is this example.

## Run the same server under es-python

```bash
es-python server.py
```

Tool arguments reach a stdio server on standard input, so switch on the stdin source (network input is on from the start for an HTTP server). es-python then follows each argument to the command, query, file path or request it reaches, and the event in your dashboard shows the value, the operation and the call path. Report is the default; Raise mode stops the operation. Guide: [MCP server security for Python](https://eyalsec.com/docs/mcp-server-security-python). Start: [Quick start](https://eyalsec.com/docs/quick-start), the first month is free.
