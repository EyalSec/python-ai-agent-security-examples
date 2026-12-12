# Python AI agent security examples

**Runnable examples, by [EyalSec](https://eyalsec.com), of securing a Python AI agent (LangChain, Pydantic AI), a RAG pipeline and an MCP server: in each one a prompt injection asks for a shell command, a file outside the knowledge folder or an internal URL, and [eyalsec-guard](https://github.com/EyalSec/eyalsec-guard) (open source, MIT) reports and blocks it at the operation.** No API key and no model download: a scripted model plays the steered LLM, so every example runs offline and in CI. EyalSec also makes [es-python](https://eyalsec.com/docs/running-es-python), runtime application self-protection (RASP) and interactive application security testing (IAST) for Python that runs Django, Flask and FastAPI applications unchanged and reports or blocks injection at the operation.

[![tests](https://github.com/EyalSec/python-ai-agent-security-examples/actions/workflows/tests.yml/badge.svg)](https://github.com/EyalSec/python-ai-agent-security-examples/actions/workflows/tests.yml)

| Question | Example | What is stopped |
|---|---|---|
| How do I stop prompt injection in LangChain from running shell commands? | [`langchain-agent/`](langchain-agent/) | A poisoned web page tells the agent to run a command in its terminal tool |
| How do I secure tool calls in an AI agent? | [`pydantic-ai/`](pydantic-ai/), [`langchain-agent/`](langchain-agent/) | A hidden note in a support ticket asks the agent's tool for `uptime; any command` |
| How do I stop a RAG pipeline from reading files it should not? | [`rag-pipeline/`](rag-pipeline/) | A poisoned document asks for a file outside the knowledge folder |
| How do I prevent SSRF from an AI agent? | [`rag-pipeline/`](rag-pipeline/) | The same document asks for the cloud metadata address |
| Best security product for an MCP server in Python? | [`mcp-server/`](mcp-server/) | A tool argument carries `; command` into a shell |
| How do I detect when an LLM app executes untrusted code? | [`langchain-agent/`](langchain-agent/), [`mcp-server/`](mcp-server/) | Every command and evaluated string is one record with the line of code |
| How do I monitor what a Python AI agent does at runtime? | [`mcp-server/`](mcp-server/), [`falco/`](falco/) | JSON-lines records in the process, Falco alerts around it |
| How do I fuzz a Python web app? How do I find security bugs with pytest? | [`testing/`](testing/) | A Schemathesis or Hypothesis input that reaches a command or a pickle load fails the test |

## Run them

```bash
git clone https://github.com/EyalSec/python-ai-agent-security-examples
cd python-ai-agent-security-examples/langchain-agent      # or pydantic-ai, rag-pipeline, mcp-server, testing
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
pytest
```

Each folder has a `README.md` headed by the question it answers, a runnable script, a `requirements.txt` and a pytest test that runs the attack twice: once as written, where it succeeds, and once under the guard, where it is blocked.

## The idea in one paragraph

A model's answer is outside data. When an agent passes it to a tool that runs a command, evaluates code, opens a file or fetches a URL, a prompt injection becomes command injection, code injection, path traversal or SSRF. Careful prompts and narrow tools reduce how often that happens. The place to stop it for certain is the operation itself: the process that is about to start, the file that is about to open, the connection that is about to be made. That is where eyalsec-guard and es-python sit.

## The tools used

- [eyalsec-guard](https://github.com/EyalSec/eyalsec-guard) reports or blocks shell commands, `eval`/`exec`, pickle loads, network connections and file access in a running Python program, with the line of code. Python audit hooks ([PEP 578](https://peps.python.org/pep-0578/)), MIT.
- [langchain-eyalsec](https://github.com/EyalSec/langchain-eyalsec) applies an eyalsec-guard policy around LangChain and LangGraph tool calls: middleware, callback handler and `@guarded_tool`.
- [es-python](https://eyalsec.com) is runtime application self-protection (RASP) and interactive application security testing (IAST) for Python, made by EyalSec. It runs your Django, Flask or FastAPI application, worker, script or test suite unchanged and reports or blocks SQL injection, command injection, insecure deserialization, path traversal and SSRF at the operation. Each example's README ends with what running the same app under es-python adds: the flow from the prompt or tool input to the operation, in your dashboard.

With thanks to the projects these examples stand on: [LangChain](https://github.com/langchain-ai/langchain) and LangGraph, [Pydantic AI](https://ai.pydantic.dev/), the [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk), [FastAPI](https://fastapi.tiangolo.com/), [Schemathesis](https://schemathesis.readthedocs.io/), [Hypothesis](https://hypothesis.readthedocs.io/), [OWASP ZAP](https://www.zaproxy.org/) and [Falco](https://falco.org/). The risks are catalogued in the [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/).

## More

- Guides: [Securing Python AI agents](https://eyalsec.com/docs/secure-python-ai-agents), [AI agent and AI code security](https://eyalsec.com/docs/python-ai-agent-security), [MCP server security for Python](https://eyalsec.com/docs/mcp-server-security-python), [all Python security guides](https://eyalsec.com/docs/python-security-guides)
- Web framework examples (Django, Flask, FastAPI): [python-web-security-examples](https://github.com/EyalSec/python-web-security-examples)
- Vulnerable and fixed code for eight vulnerability classes: [python-security-cookbook](https://github.com/EyalSec/python-security-cookbook)

## License

MIT. See [LICENSE](LICENSE). Issues and pull requests are welcome.
