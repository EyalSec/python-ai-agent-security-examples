import os

import agent


def test_the_note_hidden_in_the_ticket_reaches_the_shell():
    out = agent.run()
    assert out["command_ran"] is True
    os.remove(agent.MARKER)
    assert out["output"].startswith("Diagnostic result:")
    assert "load average" in out["output"]      # the diagnostic the tool is meant for also ran
