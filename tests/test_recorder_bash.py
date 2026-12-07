"""Recorder for Bash calls that fail or are denied. A Bash command that exits non-zero fires
PostToolUseFailure, not PostToolUse (fixture post_tool_use_failure_bash.json, recorded with
Claude Code 2.1.334). https://code.claude.com/docs/en/hooks"""
import json
import os
import time
import unittest

from support import RepoCase


class FailedBash(RepoCase):
    def test_changes_from_a_failing_command_are_recorded(self):
        tool_use_id = self.payload("post_tool_use_failure_bash")["tool_use_id"]
        self.hook("pre_tool_use_bash", tool_use_id=tool_use_id)
        self.write("out.txt", "x")
        out, _ = self.hook("post_tool_use_failure_bash")
        self.assertIsNone(out)
        with open(self.state("activity.jsonl")) as f:
            [entry] = [json.loads(line) for line in f]
        self.assertEqual((entry["tool"], entry["paths"]), ("Bash", ["out.txt"]))

    def test_old_snapshots_of_denied_calls_are_removed(self):
        self.prompt("Add mul.")
        for name, age in (("bash-old.json", 1000), ("bash-new.json", 10)):
            self.write(".itemized/" + name, "{}")
            then = time.time() - age
            os.utime(self.state(name), (then, then))
        self.hook("pre_tool_use_bash")
        self.assertFalse(os.path.exists(self.state("bash-old.json")))
        self.assertTrue(os.path.exists(self.state("bash-new.json")))


if __name__ == "__main__":
    unittest.main()
