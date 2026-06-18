"""Digital Heart AI Agent - core intelligence layer for the platform."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Optional

from openai import OpenAI

from tools.agent_tools import (
    TOOLS,
    edit_file,
    list_directory,
    read_file_content,
    run_command,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROMPT_PATH = PROJECT_ROOT / "prompts" / "digital_heart_system_prompt.txt"
DEFAULT_MODEL = "gpt-4.1"
MAX_MESSAGES = 100

ToolHandler = Callable[[dict], object]


def load_system_prompt(prompt_path: Optional[Path] = None) -> str:
    """Load the Digital Heart system prompt from disk."""
    path = prompt_path or DEFAULT_PROMPT_PATH
    if not path.is_file():
        raise FileNotFoundError(f"System prompt not found: {path}")
    return path.read_text(encoding="utf-8").strip()


def create_agent_state(system_prompt: str) -> dict:
    """Initialize agent message state with the system prompt."""
    return {"messages": [{"role": "system", "content": system_prompt}]}


def is_goal_achieved(state: dict) -> bool:
    """Return True when the assistant responds without requesting tools."""
    if len(state["messages"]) <= 2:
        return False

    last_message = state["messages"][-1]
    return (
        last_message.get("role") == "assistant"
        and "tool_calls" not in last_message
    )


def ask_user_approval(message: str) -> bool:
    """Prompt the user for approval before sensitive tool actions."""
    user_approval = input(f"{message} (y/n): ")
    return user_approval.lower() == "y"


class DigitalHeartAgent:
    """Tool-using agent for Digital Heart cardiovascular analysis."""

    def __init__(
        self,
        prompt_path: Optional[Path] = None,
        model: str = DEFAULT_MODEL,
        client: Optional[OpenAI] = None,
    ):
        self.prompt_path = prompt_path or DEFAULT_PROMPT_PATH
        self.model = model
        self.client = client or OpenAI()
        self.state = create_agent_state(load_system_prompt(self.prompt_path))

    @property
    def system_prompt(self) -> str:
        return self.state["messages"][0]["content"]

    def run(self, user_input: str) -> None:
        """Process a user request through the agent loop."""
        self.state["messages"].append({"role": "user", "content": user_input})

        while not is_goal_achieved(self.state) and len(self.state["messages"]) < MAX_MESSAGES:
            step = len(self.state["messages"]) - 1
            print(f"[Digital Heart AI thinking... step {step}]")

            completion = self.client.chat.completions.create(
                model=self.model,
                messages=self.state["messages"],
                tools=TOOLS,
            )

            assistant_message = completion.choices[0].message.model_dump()
            self.state["messages"].append(assistant_message)

            tool_calls = completion.choices[0].message.tool_calls
            if not tool_calls:
                continue

            for tool_call in tool_calls:
                arguments = json.loads(tool_call.function.arguments)
                result = self._execute_tool_call(tool_call.function.name, arguments)

                self.state["messages"].append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result),
                    }
                )
                print()

    def _execute_tool_call(self, tool_name: str, arguments: dict) -> object:
        handlers: dict[str, ToolHandler] = {
            "edit_file": self._handle_edit_file,
            "run_command": self._handle_run_command,
            "list_directory": self._handle_list_directory,
            "read_file_content": self._handle_read_file_content,
        }

        handler = handlers.get(tool_name)
        if handler is None:
            return f"Error: Unknown tool '{tool_name}'."

        return handler(arguments)

    def _handle_edit_file(self, arguments: dict) -> object:
        print(f"Editing file: {arguments['filename']}")
        if arguments["find_str"]:
            print(f"Content to find\n```\n{arguments['find_str']}\n```")
        if arguments["replace_str"]:
            print(
                f"Content to replace with\n```\n{arguments['replace_str']}\n```"
            )

        if not ask_user_approval("Do you want to edit this file?"):
            print("File edit cancelled by user.")
            return "File edit cancelled by user."

        result = edit_file(**arguments)
        print(result)
        return result

    def _handle_run_command(self, arguments: dict) -> object:
        print(f"Executing command: {arguments['command']}")

        if not ask_user_approval("Do you want to execute this command?"):
            print("Command execution cancelled by user.")
            return "Command execution cancelled by user."

        output, error_code = run_command(**arguments)
        print(output)
        return (output, error_code)

    def _handle_list_directory(self, arguments: dict) -> object:
        print(f"Listing directory: {arguments['path']}")
        result = list_directory(**arguments)
        print(result)
        return result

    def _handle_read_file_content(self, arguments: dict) -> object:
        print(f"Reading file: {arguments['path']}")
        result = read_file_content(**arguments)
        print(result)
        return result


def main() -> None:
    """Entry point for the Digital Heart AI Agent."""
    agent = DigitalHeartAgent()
    user_input = input("How can Digital Heart help you today?\n")
    agent.run(user_input)


if __name__ == "__main__":
    main()
