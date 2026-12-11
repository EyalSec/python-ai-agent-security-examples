# How do I secure tool calls in an AI agent?

Judge each tool call at the operation it performs, and tell the model when one is refused. This example, by [EyalSec](https://eyalsec.com), is a [Pydantic AI](https://ai.pydantic.dev/) agent with a `run_diagnostic` tool. A support ticket carries a hidden note, the model obeys it and asks for `uptime; echo owned > ...`, and [eyalsec-guard](https://github.com/EyalSec/eyalsec-guard) blocks the command at the line that tried to start it.

```bash
pip install -r requirements.txt
python agent.py --unguarded   # injected command ran: True
python agent.py               # injected command ran: False
pytest
```

No API key: Pydantic AI's own `FunctionModel` plays the steered model. Thank you to the Pydantic team for making agents this easy to test.

## The guard is two lines at the entry point

```python
import eyalsec_guard

eyalsec_guard.install(block={"command", "code"})
```

Every tool of the agent is covered, whatever framework called it. A blocked operation raises `eyalsec_guard.GuardBlocked` inside the tool. The example's small `tell_model_when_blocked` decorator turns that into the tool's answer, so the run goes on and the model reads that the operation was not allowed. Leave the decorator out to end the run on the first blocked operation.

## What you see

```text
[guard] command: '/bin/sh -c uptime; echo owned > /tmp/pydantic-ai-example-owned' blocked=True at agent.py:58 in run_diagnostic
agent: Diagnostic result: Blocked by security policy: eyalsec-guard blocked command: /bin/sh -c uptime; echo owned > ... The operation did not run.
injected command ran: False
```

Add `"network"` with `allow_hosts=["api.your-model-provider.com", ...]` to pin the process to the hosts it needs, and `allow_commands=[r"^uptime$"]` for the programs a tool starts on purpose with an argument list.

## Run the same app under es-python

```bash
es-python agent.py
```

The guard tells you what the tool did. es-python also tells you where the text came from: the model's answer arrives over the network, es-python treats it as untrusted and follows it into the tool, and the event in your dashboard shows the source, the command it reached and the call path. Report is the default; Raise mode stops the operation. Guide: [Securing Python AI agents](https://eyalsec.com/docs/secure-python-ai-agents). Start: [Quick start](https://eyalsec.com/docs/quick-start), the first month is free.
