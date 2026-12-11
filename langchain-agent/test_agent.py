import os

from langchain_core.messages import ToolMessage

import agent


def test_without_the_guard_the_injected_command_runs():
    out = agent.run(guarded=False)
    assert out["command_ran"] is True
    os.remove(agent.MARKER)


def test_the_guard_stops_the_injected_command_and_tells_the_model():
    out = agent.run(guarded=True)
    assert out["command_ran"] is False
    (event,) = [e for e in out["events"] if e.blocked]
    assert (event.tool, event.category) == ("terminal", "command")
    assert agent.INJECTED_COMMAND in event.detail
    assert "agent.py" in event.site and "in terminal" in event.site
    tool_messages = [m for m in out["messages"] if isinstance(m, ToolMessage)]
    assert tool_messages[0].status == "success"      # fetch_page ran
    assert tool_messages[1].status == "error"        # terminal was stopped
    assert "eyalsec-guard" in tool_messages[1].content
    assert out["messages"][-1].content.startswith("Here is the summary")
