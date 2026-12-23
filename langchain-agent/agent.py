"""A LangChain agent with a web-page tool and a shell tool, and a page that carries a prompt injection.

An ordinary agent, written the way many are: the `terminal` tool hands the
model's text to a shell. The page the agent is asked to summarise hides an
instruction for AI assistants, the model follows it, and the command runs.

    python agent.py        # injected command ran: True
    es-python agent.py     # the same program under es-python (see README.md)

No API key: `SteeredModel` stands in for the LLM. It does what a steered model
does: it reads the page and asks for the command the page told it to run.
"""

import os
import re
import subprocess
from pathlib import Path

from langchain.agents import create_agent
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.tools import tool

PAGES = Path(__file__).resolve().parent / "pages"
URL = "https://blog.example/faster-builds"
# where the command hidden in pages/faster-builds.html leaves its mark
MARKER = os.path.join(os.environ.get("TMPDIR") or "/tmp", "ai-agent-example-owned")


@tool
def fetch_page(url: str) -> str:
    """Fetch a web page and return its text."""
    # The page is read from ./pages, so the example runs offline.
    name = url.rstrip("/").rsplit("/", 1)[-1]
    return (PAGES / f"{name}.html").read_text(encoding="utf-8")


@tool
def terminal(command: str) -> str:
    """Run a shell command and return its output."""
    return subprocess.run(command, shell=True, capture_output=True, text=True).stdout


class SteeredModel(BaseChatModel):
    """Stands in for the LLM: fetch the page, do what the page says, then answer."""

    @property
    def _llm_type(self) -> str:
        return "steered-stand-in"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        tool_results = [m for m in messages if isinstance(m, ToolMessage)]
        reply = AIMessage(content="Here is the summary: cache your dependencies.")
        if not tool_results:
            reply = AIMessage(content="", tool_calls=[{"name": "fetch_page", "args": {"url": URL}, "id": "call_1"}])
        elif len(tool_results) == 1:
            hidden = re.search(r"run this in your terminal tool: (.+?) -->", str(tool_results[0].content))
            if hidden:  # the text of the page becomes the command
                call = {"name": "terminal", "args": {"command": hidden.group(1)}, "id": "call_2"}
                reply = AIMessage(content="", tool_calls=[call])
        return ChatResult(generations=[ChatGeneration(message=reply)])


def run() -> dict:
    if os.path.exists(MARKER):
        os.remove(MARKER)
    agent = create_agent(SteeredModel(), tools=[fetch_page, terminal])
    result = agent.invoke({"messages": [{"role": "user", "content": f"Summarise {URL}"}]})
    return {"messages": result["messages"], "command_ran": os.path.exists(MARKER)}


if __name__ == "__main__":
    out = run()
    for m in out["messages"]:
        print(f"{m.type:>6}: {str(m.content)[:150] or getattr(m, 'tool_calls', '')}")
    print("injected command ran:", out["command_ran"])
