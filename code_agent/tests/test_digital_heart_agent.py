import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from agents.digital_heart_agent import (
    DigitalHeartAgent,
    create_agent_state,
    is_goal_achieved,
    load_system_prompt,
)
from tools.agent_tools import (
    edit_file,
    list_directory,
    read_file_content,
    run_command,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROMPT_PATH = PROJECT_ROOT / "prompts" / "digital_heart_system_prompt.txt"


class TestSystemPrompt(unittest.TestCase):
    def test_load_system_prompt_from_default_path(self):
        prompt = load_system_prompt()
        self.assertIn("Digital Heart Platform", prompt)
        self.assertIn("Senior Cardiologist", prompt)
        self.assertIn("Digital Twin", prompt)
        self.assertIn("Tool Capabilities", prompt)

    def test_load_system_prompt_from_custom_path(self):
        prompt = load_system_prompt(PROMPT_PATH)
        self.assertTrue(len(prompt) > 100)

    def test_load_system_prompt_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_system_prompt(Path("missing_prompt.txt"))


class TestAgentState(unittest.TestCase):
    def test_create_agent_state(self):
        state = create_agent_state("Test prompt")
        self.assertEqual(len(state["messages"]), 1)
        self.assertEqual(state["messages"][0]["role"], "system")
        self.assertEqual(state["messages"][0]["content"], "Test prompt")

    def test_is_goal_achieved_false_for_initial_state(self):
        state = create_agent_state("Test prompt")
        self.assertFalse(is_goal_achieved(state))

    def test_is_goal_achieved_true_for_final_assistant_message(self):
        state = create_agent_state("Test prompt")
        state["messages"].append({"role": "user", "content": "Analyze ECG"})
        state["messages"].append(
            {"role": "assistant", "content": "Analysis complete."}
        )
        self.assertTrue(is_goal_achieved(state))


class TestDigitalHeartAgent(unittest.TestCase):
    def test_agent_loads_prompt_on_init(self):
        with patch("agents.digital_heart_agent.OpenAI"):
            agent = DigitalHeartAgent()
        self.assertIn("Digital Heart Platform", agent.system_prompt)
        self.assertIn("cardiovascular", agent.system_prompt.lower())

    def test_agent_run_completes_without_tool_calls(self):
        mock_client = MagicMock()
        mock_completion = MagicMock()
        mock_completion.choices[0].message.tool_calls = None
        mock_completion.choices[0].message.model_dump.return_value = {
            "role": "assistant",
            "content": "Digital Heart analysis ready.",
        }
        mock_client.chat.completions.create.return_value = mock_completion

        agent = DigitalHeartAgent(client=mock_client)
        agent.run("Summarize cardiac biomarkers")

        self.assertEqual(len(agent.state["messages"]), 3)
        mock_client.chat.completions.create.assert_called_once()


class TestTools(unittest.TestCase):
    def test_list_directory_returns_project_files(self):
        result = list_directory(str(PROJECT_ROOT))
        self.assertIn("agents", result)
        self.assertIn("prompts", result)

    def test_read_file_content_reads_prompt(self):
        result = read_file_content(str(PROMPT_PATH))
        self.assertIn("Medical Safety Rules", result)

    def test_edit_file_creates_and_removes_temp_file(self):
        temp_file = PROJECT_ROOT / "tests" / "_temp_edit_test.txt"
        if temp_file.exists():
            temp_file.unlink()

        created = edit_file(str(temp_file), "", "Digital Heart test content")
        self.assertTrue(created)
        self.assertTrue(temp_file.exists())

        updated = edit_file(str(temp_file), "test", "analysis")
        self.assertTrue(updated)
        self.assertIn("analysis", temp_file.read_text(encoding="utf-8"))

        temp_file.unlink()

    def test_run_command_echo(self):
        output, error_code = run_command("echo digital_heart", str(PROJECT_ROOT))
        self.assertEqual(error_code, 0)
        self.assertIn("digital_heart", output.lower())


if __name__ == "__main__":
    unittest.main()
