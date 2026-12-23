# How do I secure tool calls in an AI agent?

Check each tool call at the operation it performs, with the text that really reached it. This example, by [EyalSec](https://eyalsec.com), is an ordinary [Pydantic AI](https://ai.pydantic.dev/) support agent with a `run_diagnostic` tool. The ticket it is asked about ([`tickets/1042.txt`](tickets/1042.txt)) carries a hidden note for the assistant, the model follows it and asks the tool for `uptime; echo owned > ...`, and both commands run.

```bash
pip install -r requirements.txt
python agent.py        # injected command ran: True
pytest
```

No API key: Pydantic AI's own `FunctionModel` plays the steered model. Thank you to the Pydantic team for making agents this easy to test.

## What you see

```text
agent: Diagnostic result: <the line `uptime` prints on your host>
injected command ran: True
```

The agent's answer is the diagnostic the tool is meant for. Nothing in it shows that a second command ran after `uptime`.

## Run it under es-python

es-python runs the same program: "You do not change your code. You only change the command that starts it." ([Running es-python](https://eyalsec.com/docs/running-es-python))

1. Install es-python with the one-line command from your dashboard: [Quick start](https://eyalsec.com/docs/quick-start), [Install es-python on a machine](https://eyalsec.com/docs/install).
2. Create the virtual environment with es-python itself, then run the agent:

```bash
es-python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python agent.py        # inside the venv, "python" is es-python
```

**What the dashboard shows.** The ticket is read from a file, and file reads are a source a new machine watches from the start ([Taint sources](https://eyalsec.com/docs/taint-sources)). From the guide [Securing Python AI agents](https://eyalsec.com/docs/secure-python-ai-agents#tool-calls): when untrusted text "reaches a command, eval/exec, a query, a file path, a deserializer, a template or an outbound connection, it records an event with the call path." Each event comes "with the data involved, where it came from and the line of code that used it" ([Report and Raise](https://eyalsec.com/docs/report-and-raise#report)). With a real model, its answer arrives over the network, and es-python treats it as untrusted in the same way.

**Turn blocking on.** Every machine starts in Report. To stop the command, add a Raise rule: "Raise on os system, subprocess and the other process operations: the command does not start." In Report and Raise mode "the program gets a RuntimeError at that point, and the event is still recorded, so you see what was blocked" ([Report and Raise](https://eyalsec.com/docs/report-and-raise#raise)).
