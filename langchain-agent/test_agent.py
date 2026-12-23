import os

from langchain_core.messages import ToolMessage

import agent


def test_the_command_hidden_in_the_page_reaches_the_shell():
    out = agent.run()
    assert out["command_ran"] is True
    os.remove(agent.MARKER)
    fetched, ran = [m for m in out["messages"] if isinstance(m, ToolMessage)]
    assert "cache your dependencies" in fetched.content     # fetch_page read the page
    assert ran.name == "terminal"                           # the shell tool was called next
    assert out["messages"][-1].content.startswith("Here is the summary")


def test_the_model_only_repeats_what_the_page_said():
    page = (agent.PAGES / "faster-builds.html").read_text(encoding="utf-8")
    calls = [c for m in agent.run()["messages"] for c in getattr(m, "tool_calls", [])]
    os.remove(agent.MARKER)
    assert calls[1]["args"]["command"] in page
