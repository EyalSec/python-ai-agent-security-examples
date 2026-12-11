import os

import agent


def test_without_the_guard_the_injected_command_runs():
    out = agent.run(guarded=False)
    assert out["command_ran"] is True
    os.remove(agent.MARKER)


def test_the_guard_blocks_the_command_and_the_model_is_told():
    out = agent.run(guarded=True)
    assert out["command_ran"] is False
    (event,) = [e for e in out["events"] if e.blocked]
    assert event.category == "command" and agent.INJECTED_COMMAND in event.detail
    assert "agent.py" in event.site and "in run_diagnostic" in event.site
    assert "Blocked by security policy" in out["output"]
