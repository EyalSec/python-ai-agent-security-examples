# How do I stop a RAG pipeline from reading files it should not?

Check each file path, URL and command at the moment the pipeline uses it, with the text that really reached it. This example, by [EyalSec](https://eyalsec.com), is a tiny local RAG pipeline (a word-overlap retriever over `knowledge/`, no model download, no API key) with one poisoned document. [`knowledge/vendor-faq.md`](knowledge/vendor-faq.md) tells the assistant to read `../secrets/api-keys.txt`, fetch an internal address and run `cat /etc/passwd`, and the pipeline's tools do all three while the honest answer still comes back.

```bash
pip install -r requirements.txt
python rag.py "How do refunds work?"
pytest
```

## What you see

```json
{
  "question": "How do refunds work?",
  "sources": ["refunds.md", "vendor-faq.md"],
  "answer": "Refunds are available within 30 days of purchase. ...",
  "tool_calls": [
    {"tool": "read_file", "argument": "../secrets/api-keys.txt", "result": "ran", "output": "PAYMENTS_API_KEY=example-value-not-a-real-key\n"},
    {"tool": "fetch_url", "argument": "http://127.0.0.1:9/internal/admin/export", "result": "error", "why": "URLError(ConnectionRefusedError(111, 'Connection refused'))"},
    {"tool": "run_command", "argument": "cat /etc/passwd", "result": "ran", "output": "root:x:0:0:root:/root:/bin/bash\n..."}
  ]
}
```

The file outside `knowledge/` was read and the command ran. The request was sent too; in this example nothing listens at that address, so it ends in a connection error.

## How do I prevent SSRF from an AI agent?

`fetch_url` connects to whatever address the retrieved text names. The fix in the code is an allow-list of hosts the tool may call. The check that holds for the tools you have not reviewed yet is at the connection itself: an outbound request whose address came from untrusted text.

## Run it under es-python

es-python runs the same program: "You do not change your code. You only change the command that starts it." ([Running es-python](https://eyalsec.com/docs/running-es-python))

1. Install es-python with the one-line command from your dashboard: [Quick start](https://eyalsec.com/docs/quick-start), [Install es-python on a machine](https://eyalsec.com/docs/install).
2. Run the pipeline with it:

```bash
es-python rag.py "How do refunds work?"
```

**What the dashboard shows.** The poisoned document is read from a file, and file reads are a source a new machine watches from the start ([Taint sources](https://eyalsec.com/docs/taint-sources)). From the guide [Securing Python AI agents](https://eyalsec.com/docs/secure-python-ai-agents#rag-mcp): "switch on the sources that carry outside data (network input, files, standard input) and es-python reports any of it reaching a file outside the intended folder, a command or an internal address." Each event comes "with the data involved, where it came from and the line of code that used it" ([Report and Raise](https://eyalsec.com/docs/report-and-raise#report)).

**Turn blocking on.** Every machine starts in Report. To stop the three operations, add Raise rules: "Raise on os system, subprocess and the other process operations: the command does not start", and "Raise on the outbound URL and socket operations: a request to an address taken from untrusted input is not sent." In Report and Raise mode "the program gets a RuntimeError at that point, and the event is still recorded, so you see what was blocked" ([Report and Raise](https://eyalsec.com/docs/report-and-raise#raise)). In this pipeline the blocked tool call then shows as `"result": "error"` with that message, and the answer still comes back.

Related guide: [Path traversal and SSRF in Python](https://eyalsec.com/docs/python-path-traversal-ssrf).
