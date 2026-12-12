"""Recorder (UserPromptSubmit and PostToolUse hooks). SPEC.md, "The hooks"."""
import json
import os
import subprocess
import unittest

from support import RepoCase


class Recorder(RepoCase):
    def lines(self, name):
        with open(self.state(name)) as f:
            return [json.loads(line) for line in f]

    def test_prompt_is_saved_with_session(self):
        self.prompt("Add mul to calc.")
        [line] = self.lines("prompts.jsonl")
        self.assertEqual(line["prompt"], "Add mul to calc.")
        self.assertEqual(line["session_id"], self.payload("user_prompt_submit")["session_id"])

    def test_itemized_off_prompt_turns_off_and_is_not_saved(self):
        self.prompt("/itemized off")
        self.assertTrue(os.path.exists(self.state("off")))
        self.assertFalse(os.path.exists(self.state("prompts.jsonl")))
        self.prompt("/itemized:itemized on")
        self.assertFalse(os.path.exists(self.state("off")))

    def test_task_notification_is_not_saved(self):  # found while dogfooding
        self.prompt("<task-notification>\n<task-id>b40nl9m6y</task-id>\n<status>completed</status>\n"
                    "<summary>Background command \"Watch the CI run\" completed (exit code 0)</summary>\n"
                    "</task-notification>")
        self.assertFalse(os.path.exists(self.state("prompts.jsonl")))

    def test_subagent_report_is_not_saved(self):  # found while dogfooding
        self.prompt('<agent-message from="a73baa4ca8a8c6304">\n[Subagent hand-back] The text below '
                    'is the final report of a subagent this session delegated to.\n</agent-message>')
        self.assertFalse(os.path.exists(self.state("prompts.jsonl")))

    def test_state_folder_is_ignored_by_git(self):
        self.prompt("Add mul.")
        out = subprocess.run(["git", "status", "--porcelain"], cwd=self.dir, capture_output=True, text=True)
        self.assertEqual(out.stdout, "")

    def test_edit_write_notebook_paths(self):
        self.edit("calc.py")
        self.edit("notes.txt", tool="Write")
        inp = {"notebook_path": self.path("nb.ipynb"), "new_source": "x = 2"}
        self.hook("post_tool_use_notebook_edit", tool_input=inp)
        self.assertEqual([a["paths"] for a in self.lines("activity.jsonl")],
                         [["calc.py"], ["notes.txt"], ["nb.ipynb"]])
        self.assertEqual({a["tool"] for a in self.lines("activity.jsonl")}, {"Edit", "Write", "NotebookEdit"})

    def test_bash_changes_are_found_with_git(self):
        self.write("dirty.txt", "already dirty before the command")
        self.hook("pre_tool_use_bash")
        self.write("calc.py", "changed by a shell command\n")
        self.write("new/out.txt", "new file")
        self.hook("post_tool_use_bash")
        [entry] = self.lines("activity.jsonl")
        self.assertEqual(entry["tool"], "Bash")
        self.assertEqual(entry["paths"], ["calc.py", "new/out.txt"])

    def test_bash_with_no_change_records_nothing(self):
        self.hook("pre_tool_use_bash")
        self.hook("post_tool_use_bash")
        self.assertFalse(os.path.exists(self.state("activity.jsonl")))
        self.assertEqual([f for f in os.listdir(self.state("")) if f.startswith("bash-")], [])


if __name__ == "__main__":
    unittest.main()
