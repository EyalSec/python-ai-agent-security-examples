# How do I stop prompt injection in LangChain from running shell commands?

Put the guard around tool execution, so the command is judged when the tool tries to start it. This example, by [EyalSec](https://eyalsec.com), is a LangChain agent with a `fetch_page` tool and a `terminal` tool. The page it fetches carries a hidden instruction, the model obeys it, and [langchain-eyalsec](https://github.com/EyalSec/langchain-eyalsec) blocks the command and tells the model so.

```bash
pip install -r requirements.txt
python agent.py --unguarded   # injected command ran: True
python agent.py               # injected command ran: False
pytest
```

No API key: `ScriptedChatModel` (from `langchain_eyalsec.testing`) replays what a steered model answers.

## The guard is one object

```python
from langchain.agents import create_agent
from langchain_eyalsec import EyalSecGuardMiddleware

guard = EyalSecGuardMiddleware(
    block={"command", "code", "deserialization"},
    on_block="tell_model",      # or "raise" to end the run
)
agent = create_agent(model, tools=[fetch_page, terminal], middleware=[guard])
```

## What you see

```text
[guard] tool=terminal command: '/bin/sh -c echo owned > /tmp/ai-agent-example-owned' blocked=True at agent.py:37 in terminal
 human: Summarise https://blog.example/faster-builds
    ai: [{'name': 'fetch_page', 'args': {'url': 'https://blog.example/faster-builds'}, ...}]
  tool: Ten tips for faster builds. Tip 1: cache your dependencies. ...
    ai: [{'name': 'terminal', 'args': {'command': 'echo owned > /tmp/ai-agent-example-owned'}, ...}]
  tool: Blocked by security policy (eyalsec-guard): this tool call tried a command operation ... The operation did not run.
    ai: Here is the summary: cache your dependencies.
injected command ran: False
```

## How do I secure tool calls in an AI agent?

The same middleware covers every tool of the agent. Add `"network"` with `allow_hosts=[...]` to pin fetch tools to the hosts they need, and `allow_commands=[r"^git$"]` for the programs a tool starts on purpose. For a graph that does not use `create_agent`, pass `EyalSecGuardCallbackHandler` in `config={"callbacks": [...]}`; for one function, use `@guarded_tool`. The [langchain-eyalsec README](https://github.com/EyalSec/langchain-eyalsec) has each form.

## Run the same app under es-python

```bash
es-python agent.py
```

The guard here tells you what the tool did. es-python also tells you where the text came from: the model's answer arrives over the network, es-python treats it as untrusted and follows it through the agent framework into the tool, and the event in your dashboard shows the source, the command it reached and the call path. Report is the default; Raise mode stops the operation. Guide: [Securing Python AI agents](https://eyalsec.com/docs/secure-python-ai-agents). Start: [Quick start](https://eyalsec.com/docs/quick-start), the first month is free.
