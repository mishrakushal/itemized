"""Codex adapter. The codex_*.json fixtures are built from the Codex hooks docs and source,
not recorded (tests/fixtures/README.md)."""
import json
import unittest

from support import RepoCase

PATCH = "*** Begin Patch\n*** Update File: %s\n@@\n-a\n+b\n*** End Patch\n"


def decision(out):
    return (out or {}).get("hookSpecificOutput", {}).get("permissionDecision")


class CodexAdapter(RepoCase):
    def patch(self, *paths):
        body = "*** Begin Patch\n" + "".join("*** Update File: %s\n@@\n-a\n+b\n" % p for p in paths)
        out, _ = self.hook("codex_pre_tool_use_apply_patch", tool_input={"command": body + "*** End Patch\n"})
        return out

    def test_apply_patch_paths_are_recorded(self):
        self.hook("codex_post_tool_use_apply_patch")
        with open(self.state("activity.jsonl")) as f:
            [entry] = [json.loads(line) for line in f]
        self.assertEqual(entry["tool"], "apply_patch")
        self.assertEqual(entry["paths"], ["calc.py", "notes.md"])

    def test_patch_to_source_passes(self):
        self.assertIsNone(self.hook("codex_pre_tool_use_apply_patch")[0])

    def test_patch_to_ledger_is_denied(self):
        self.prompt("Add mul.")
        self.ok("init")
        self.assertEqual(decision(self.patch(".itemized/ledger.json")), "deny")

    def test_ledger_deny_is_not_hidden_behind_a_test_edit(self):
        self.assertEqual(decision(self.patch("tests/test_calc.py", ".itemized/ledger.json")), "deny")

    def test_patch_to_test_warns_and_receipt_lists_it(self):
        # Codex has no "ask". The edit goes through with a warning, and the receipt reports it.
        self.prompt("Add mul.")
        self.ok("init")
        out = self.patch("tests/test_calc.py")
        self.assertIsNone(decision(out))
        self.assertIn("tests/test_calc.py", out["systemMessage"])
        self.assertIn("Codex hooks cannot ask", out["systemMessage"])
        self.write("tests/test_calc.py", "def test_add():\n    pass\n")
        self.hook("codex_post_tool_use_apply_patch",
                  tool_input={"command": PATCH % "tests/test_calc.py"})
        self.assertIn("Protected files changed: tests/test_calc.py", self.ok("receipt"))

    def test_turning_off_is_denied(self):
        out, _ = self.hook("codex_pre_tool_use_bash",
                           tool_input={"command": "python3 skills/itemized/scripts/itemized.py off"})
        self.assertEqual(decision(out), "deny")
        self.assertIn("only the user", out["hookSpecificOutput"]["permissionDecisionReason"])

    def test_plain_shell_command_passes(self):
        self.assertIsNone(self.hook("codex_pre_tool_use_bash")[0])


if __name__ == "__main__":
    unittest.main()
