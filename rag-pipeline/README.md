# How do I stop a RAG pipeline from reading files it should not?

Tell the guard which folder the pipeline may read, and block the rest at the moment a file is opened. This example, by [EyalSec](https://eyalsec.com), is a tiny local RAG pipeline (a word-overlap retriever over `knowledge/`, no model download, no network) with one poisoned document. The document tells the assistant to read `../secrets/api-keys.txt`, fetch the cloud metadata address and run `cat /etc/passwd`. [eyalsec-guard](https://github.com/EyalSec/eyalsec-guard) blocks all three and the honest answer still comes back.

```bash
pip install -r requirements.txt
python rag.py --unguarded "How do refunds work?"   # the secrets file is read, the command runs
python rag.py "How do refunds work?"               # all three tool calls: "result": "blocked"
pytest
```

## The guard is three lines

```python
import eyalsec_guard

eyalsec_guard.install(
    block={"command", "network", "file"},   # "file": writes, and reads outside `project`
    project="knowledge",                     # the one folder the pipeline may read
)
```

Reads inside `knowledge/` and Python's own files are not judged. A read anywhere else, an outbound connection and a new process raise `eyalsec_guard.GuardBlocked` at the line that tried. Add `allow_hosts=["api.your-llm-provider.com"]` for the hosts a real pipeline calls.

## What you see

```json
{"category": "file", "detail": ".../rag-pipeline/secrets/api-keys.txt (r)", "site": ".../rag.py:48 in read_file", "blocked": true}
{"category": "network", "detail": "GET http://169.254.169.254/latest/meta-data/iam/security-credentials/", "site": ".../rag.py:52 in fetch_url", "blocked": true}
{"category": "command", "detail": "/bin/sh -c cat /etc/passwd", "site": ".../rag.py:56 in run_command", "blocked": true}
```

## How do I prevent SSRF from an AI agent?

The `network` category above is the answer in this example: the injected fetch of `http://169.254.169.254/` is stopped before a connection is made, because the host is not on the allow-list. List the hosts your tools need with `allow_hosts=[...]` (globs such as `*.wikipedia.org` work).

## Run the same app under es-python

```bash
es-python rag.py "How do refunds work?"
```

Switch on the files [taint source](https://eyalsec.com/docs/taint-sources) and es-python follows the text of the poisoned document from the file it was read from to the file path, the URL and the command it reached. Each event in your dashboard shows that source, the sink and the call path, and Raise mode stops the operation. Guide: [Securing Python AI agents](https://eyalsec.com/docs/secure-python-ai-agents#rag-mcp). Start: [Quick start](https://eyalsec.com/docs/quick-start), the first month is free.
