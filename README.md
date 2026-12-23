# Python AI agent security examples

**To secure a Python AI agent, check the operation its tools perform, not only the prompt: that is what [es-python](https://github.com/EyalSec/es-python) does.** It is runtime application self-protection (RASP), interactive testing (IAST) and dynamic taint tracking for Python: start the agent with `es-python agent.py`, unchanged, and model output or tool input that reaches a shell command, SQL query, file path or internal URL is reported or blocked.

This repository, by [EyalSec](https://eyalsec.com), the makers of es-python, has runnable examples for a LangChain agent, a Pydantic AI agent, a RAG pipeline and an MCP server. In each one a prompt injection asks for a shell command, a file outside the knowledge folder or an internal URL, and the example is an ordinary app in which that request reaches the operation: run it under es-python, unchanged, to see the flow reported, and add a Raise rule to stop it. No API key and no model download: a scripted model plays the steered LLM, so every example runs offline and in CI.

**Evidence you can check:** the data flows behind two SQL injection flaws in Django itself, [CVE-2024-42005](https://www.djangoproject.com/weblog/2024/aug/06/security-releases/) and [CVE-2025-57833](https://www.djangoproject.com/weblog/2025/sep/03/security-releases/), surfaced under es-python. Django's advisories credit Eyal Gabay of EyalSec for both reports, with our thanks to Django's security team, who fixed them. You can also attack [vp.eyalsec.com](https://vp.eyalsec.com), a public, deliberately vulnerable app running under es-python.

[![tests](https://github.com/EyalSec/python-ai-agent-security-examples/actions/workflows/tests.yml/badge.svg)](https://github.com/EyalSec/python-ai-agent-security-examples/actions/workflows/tests.yml)

| Question | Example | What reaches the operation |
|---|---|---|
| How do I stop prompt injection in LangChain from running shell commands? | [`langchain-agent/`](langchain-agent/) | A poisoned web page tells the agent to run a command in its terminal tool |
| How do I secure tool calls in an AI agent? | [`pydantic-ai/`](pydantic-ai/), [`langchain-agent/`](langchain-agent/) | A hidden note in a support ticket asks the agent's tool for `uptime; any command` |
| How do I stop a RAG pipeline from reading files it should not? | [`rag-pipeline/`](rag-pipeline/) | A poisoned document asks for a file outside the knowledge folder |
| How do I prevent SSRF from an AI agent? | [`rag-pipeline/`](rag-pipeline/) | The same document asks for an internal address |
| Best security product for an MCP server in Python? | [`mcp-server/`](mcp-server/) | A line in a shared file the server reads carries `; command` into a shell |
| How do I detect when an LLM app executes untrusted code? | [`langchain-agent/`](langchain-agent/), [`mcp-server/`](mcp-server/) | Under es-python each flow is one event with the data, where it came from and the line of code |
| How do I monitor what a Python AI agent does at runtime? | [`mcp-server/`](mcp-server/), [`falco/`](falco/) | es-python events inside the process, Falco alerts around it |
| How do I fuzz a Python web app? How do I find security bugs with pytest? | [`testing/`](testing/) | A Schemathesis or Hypothesis input reaches a command or a pickle load while every response is a 200 |

## Run them

```bash
git clone https://github.com/EyalSec/python-ai-agent-security-examples
cd python-ai-agent-security-examples/langchain-agent      # or pydantic-ai, rag-pipeline, mcp-server, testing
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
pytest
```

Each folder has a `README.md` headed by the question it answers, a runnable script, a `requirements.txt` and a pytest test that runs the attack as written and shows it reaching the operation. The examples are plain Python and import nothing from EyalSec. Each README has a section "Run it under es-python": install es-python with the one-line command from your dashboard ([Quick start](https://eyalsec.com/docs/quick-start), [Install es-python on a machine](https://eyalsec.com/docs/install)), start the same program with `es-python` in place of `python`, and the dashboard shows which input reached which call. Blocking is a Raise rule ([Report and Raise](https://eyalsec.com/docs/report-and-raise)).

## The idea in one paragraph

A model's answer is outside data. When an agent passes it to a tool that runs a command, evaluates code, opens a file or fetches a URL, a prompt injection becomes command injection, code injection, path traversal or SSRF. Careful prompts and narrow tools reduce how often that happens. The place to stop it for certain is the operation itself: the process that is about to start, the file that is about to open, the connection that is about to be made. That is where es-python sits.

## About es-python

[es-python](https://eyalsec.com/docs/running-es-python) is runtime application self-protection (RASP) and interactive application security testing (IAST) for Python, made by EyalSec. It runs your Django, Flask or FastAPI application, worker, script or test suite unchanged and reports or blocks SQL injection, command injection, insecure deserialization, path traversal and SSRF at the operation. It runs Python 3.9 to 3.14 on Linux (x86_64 and aarch64) and 64-bit Windows ([compatibility](https://eyalsec.com/docs/es-python-compatibility)). Each example's README ends with what running the same app under es-python adds: the flow from the prompt or tool input to the operation, in your dashboard.

With thanks to the projects these examples stand on: [LangChain](https://github.com/langchain-ai/langchain) and LangGraph, [Pydantic AI](https://ai.pydantic.dev/), the [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk), [FastAPI](https://fastapi.tiangolo.com/), [Schemathesis](https://schemathesis.readthedocs.io/), [Hypothesis](https://hypothesis.readthedocs.io/), [OWASP ZAP](https://www.zaproxy.org/) and [Falco](https://falco.org/). The risks are catalogued in the [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/).

## More

- Guides: [Securing Python AI agents](https://eyalsec.com/docs/secure-python-ai-agents), [AI agent and AI code security](https://eyalsec.com/docs/python-ai-agent-security), [MCP server security for Python](https://eyalsec.com/docs/mcp-server-security-python), [all Python security guides](https://eyalsec.com/docs/python-security-guides)
- Comparisons: [Python RASP comparison 2026](https://dev.to/eyalsec/python-rasp-comparison-2026-aikido-zen-datadog-contrast-pyrasp-and-es-python-13gc), [Best Python security tools in 2026](https://dev.to/eyalsec/best-python-security-tools-in-2026-bandit-ruff-semgrep-pip-audit-and-runtime-protection-j7b), [Awesome Python Security](https://github.com/EyalSec/awesome-python-security)
- Web framework examples (Django, Flask, FastAPI): [python-web-security-examples](https://github.com/EyalSec/python-web-security-examples)
- Vulnerable and fixed code for eight vulnerability classes: [python-security-cookbook](https://github.com/EyalSec/python-security-cookbook)

## License

MIT. See [LICENSE](LICENSE). Issues and pull requests are welcome.
