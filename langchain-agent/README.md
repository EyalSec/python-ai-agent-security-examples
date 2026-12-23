# How do I stop prompt injection in LangChain from running shell commands?

Check the command at the moment the tool starts it, with the text that really reached it. This example, by [EyalSec](https://eyalsec.com), is an ordinary LangChain agent with a `fetch_page` tool and a `terminal` tool. The page it is asked to summarise ([`pages/faster-builds.html`](pages/faster-builds.html)) carries a hidden instruction for AI assistants, the model follows it, and the text of the page becomes a shell command.

```bash
pip install -r requirements.txt
python agent.py        # injected command ran: True
pytest
```

No API key: `SteeredModel` in [`agent.py`](agent.py) stands in for the LLM. It does what a steered model does: it reads the page and asks the `terminal` tool for the command it found there.

## What you see

```text
 human: Summarise https://blog.example/faster-builds
    ai: [{'name': 'fetch_page', 'args': {'url': 'https://blog.example/faster-builds'}, ...}]
  tool: <h1>Ten tips for faster builds</h1> ...
    ai: [{'name': 'terminal', 'args': {'command': 'echo owned > "${TMPDIR:-/tmp}/ai-agent-example-owned"'}, ...}]
  tool:
    ai: Here is the summary: cache your dependencies.
injected command ran: True
```

The answer to the user looks normal. The only trace of the injection is the file the command left behind.

## How do I secure tool calls in an AI agent?

Narrow tools and careful prompts reduce how often a model is steered. What holds for every phrasing of an injection is a check on the operation the tool performs: the process that is about to start, the file that is about to open, the connection that is about to be made. That check is what es-python adds to this agent, with no change to `agent.py`.

## Run it under es-python

es-python runs the same program: "You do not change your code. You only change the command that starts it." ([Running es-python](https://eyalsec.com/docs/running-es-python))

1. Install es-python with the one-line command from your dashboard: [Quick start](https://eyalsec.com/docs/quick-start), [Install es-python on a machine](https://eyalsec.com/docs/install).
2. Create the virtual environment with es-python itself, then run the agent:

```bash
es-python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python agent.py        # inside the venv, "python" is es-python
```

**What the dashboard shows.** The page is read from a file, and file reads are a source a new machine watches from the start ([Taint sources](https://eyalsec.com/docs/taint-sources)). From the guide [Securing Python AI agents](https://eyalsec.com/docs/secure-python-ai-agents#tool-calls): es-python "follows that text through your agent framework into the tool, and when it reaches a command, eval/exec, a query, a file path, a deserializer, a template or an outbound connection, it records an event with the call path." Each event comes "with the data involved, where it came from and the line of code that used it" ([Report and Raise](https://eyalsec.com/docs/report-and-raise#report)). With a real model, its answer arrives over the network, and es-python treats it as untrusted in the same way.

**Turn blocking on.** Every machine starts in Report. To stop the command, add a Raise rule: "Raise on os system, subprocess and the other process operations: the command does not start." In Report and Raise mode "the program gets a RuntimeError at that point, and the event is still recorded, so you see what was blocked" ([Report and Raise](https://eyalsec.com/docs/report-and-raise#raise)). The ready-made Block LLM and AI agent abuse template in the dashboard sets these rules in one step.

Related guide: [LangChain human-in-the-loop and shell safety](https://eyalsec.com/docs/langchain-human-in-the-loop-security).
