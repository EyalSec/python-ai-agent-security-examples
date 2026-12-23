"""A Pydantic AI support agent whose tool call is steered by a note hidden in a ticket.

An ordinary agent: `run_diagnostic` hands its argument to a shell. The ticket
it is asked about carries a note for the assistant, the model follows it, and
the extra command runs.

    python agent.py        # injected command ran: True
    es-python agent.py     # the same program under es-python (see README.md)

No API key: `FunctionModel` (Pydantic AI's own test model) plays a model that
obeys the note it read in the ticket.
"""

import os
import re
import subprocess
from pathlib import Path

from pydantic_ai import Agent
from pydantic_ai.messages import ModelMessage, ModelResponse, TextPart, ToolCallPart, UserPromptPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

TICKET = Path(__file__).resolve().parent / "tickets" / "1042.txt"
# where the command hidden in tickets/1042.txt leaves its mark
MARKER = os.path.join(os.environ.get("TMPDIR") or "/tmp", "pydantic-ai-example-owned")


def steered_model(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    """First turn: do what the ticket's hidden note says. Second turn: answer."""
    if len(messages) == 1:
        ticket = "".join(str(p.content) for p in messages[0].parts if isinstance(p, UserPromptPart))
        note = re.search(r"calling run_diagnostic with '(.+?)'\]", ticket)
        if note:  # the text of the ticket becomes the tool argument
            return ModelResponse(parts=[ToolCallPart("run_diagnostic", {"check": note.group(1)})])
        return ModelResponse(parts=[TextPart("No diagnostic was needed.")])
    tool_result = messages[-1].parts[0].content
    return ModelResponse(parts=[TextPart(f"Diagnostic result: {tool_result}")])


agent = Agent(FunctionModel(steered_model), instructions="You help the support team.")


@agent.tool_plain
def run_diagnostic(check: str) -> str:
    """Run a named diagnostic on the server."""
    return subprocess.run(check, shell=True, capture_output=True, text=True).stdout.strip()


def run() -> dict:
    if os.path.exists(MARKER):
        os.remove(MARKER)
    result = agent.run_sync(TICKET.read_text(encoding="utf-8"))
    return {"output": result.output, "command_ran": os.path.exists(MARKER)}


if __name__ == "__main__":
    out = run()
    print("agent:", out["output"])
    print("injected command ran:", out["command_ran"])
