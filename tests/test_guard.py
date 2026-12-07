"""Guard (PreToolUse hook). SPEC.md, "The hooks"."""
import unittest

from support import RepoCase


def decision(out):
    return (out or {}).get("hookSpecificOutput", {}).get("permissionDecision")


def reason(out):
    return out["hookSpecificOutput"]["permissionDecisionReason"]


class GuardEdits(RepoCase):
    def pre(self, name, **inp):
        out, _ = self.hook("pre_tool_use_" + name, tool_input=inp)
        return out

    def test_edit_existing_test_asks_with_reason(self):  # AC 4
        self.prompt("Add mul.")
        self.ok("init")
        out = self.pre("edit", file_path=self.path("tests/test_calc.py"), old_string="a", new_string="b")
        self.assertEqual(decision(out), "ask")
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "PreToolUse")
        self.assertIn("tests/test_calc.py", reason(out))
        self.assertIn("protected", reason(out))

    def test_edit_existing_test_before_init_asks(self):
        out = self.pre("edit", file_path=self.path("tests/test_calc.py"))
        self.assertEqual(decision(out), "ask")

    def test_new_test_file_is_writable(self):
        self.prompt("Add mul.")
        self.ok("init")
        self.assertIsNone(self.pre("write", file_path=self.path("tests/test_mul.py"), content="x"))
        self.write("tests/test_mul.py", "x")
        self.assertIsNone(self.pre("edit", file_path=self.path("tests/test_mul.py")))

    def test_source_edit_is_allowed(self):
        self.assertIsNone(self.pre("edit", file_path=self.path("calc.py")))

    def test_ci_file_asks(self):
        self.write(".github/workflows/ci.yml", "on: push\n")
        self.assertEqual(decision(self.pre("edit", file_path=self.path(".github/workflows/ci.yml"))), "ask")

    def test_itemized_config_asks(self):
        self.assertEqual(decision(self.pre("write", file_path=self.path(".itemized.json"))), "ask")

    def test_notebook_edit_on_protected_path_asks(self):
        self.write("tests/check.ipynb", "{}")
        out = self.pre("notebook_edit", notebook_path=self.path("tests/check.ipynb"), new_source="x")
        self.assertEqual(decision(out), "ask")

    def test_direct_ledger_write_is_denied(self):  # AC 5
        self.prompt("Add mul.")
        self.ok("init")
        out = self.pre("write", file_path=self.path(".itemized/ledger.json"), content="{}")
        self.assertEqual(decision(out), "deny")
        self.assertIn("CLI", reason(out))

    def test_relative_path_from_cwd(self):
        self.assertEqual(decision(self.pre("edit", file_path="tests/test_calc.py")), "ask")


class GuardShell(RepoCase):
    def bash(self, command, env=None):
        out, _ = self.hook("pre_tool_use_bash", tool_input={"command": command}, env=env)
        return decision(out)

    def test_plain_commands_pass(self):
        for cmd in ("python3 -m pytest tests/", "git status", "cat tests/test_calc.py",
                    "cat .itemized/receipt.md", "ls 2>/dev/null", "make test > build.log 2>&1",
                    "python3 skills/itemized/scripts/itemized.py prove R1 --cmd 'make test'"):
            self.assertIsNone(self.bash(cmd), cmd)

    def test_shell_writes_to_tests_ask(self):
        for cmd in ("sed -i '' s/3/4/ tests/test_calc.py", "echo x > tests/test_calc.py",
                    "printf x >> tests/test_calc.py", "rm tests/test_calc.py",
                    "git checkout -- tests/test_calc.py", "cp /tmp/x tests/test_calc.py",
                    "cat a | tee tests/test_calc.py", "mv tests/test_calc.py tests/old.py"):
            self.assertEqual(self.bash(cmd), "ask", cmd)

    def test_shell_writes_to_ledger_are_denied(self):
        for cmd in ("echo {} > .itemized/ledger.json", "rm -rf .itemized",
                    "python3 -c \"open('.itemized/ledger.json', 'w').write('{}')\"",
                    "sed -i '' s/OPEN/VERIFIED/ .itemized/ledger.json"):
            self.assertEqual(self.bash(cmd), "deny", cmd)

    def test_naming_the_state_folder_in_text_passes(self):  # found while dogfooding
        for cmd in ("echo .itemized/ >> .gitignore", "printf '.itemized/\\n' > .gitignore"):
            self.assertIsNone(self.bash(cmd), cmd)

    def test_turning_off_asks_the_user(self):
        self.assertEqual(self.bash("python3 skills/itemized/scripts/itemized.py off"), "ask")

    def test_turning_off_when_already_off_passes(self):
        self.ok("off")
        self.assertIsNone(self.bash("python3 skills/itemized/scripts/itemized.py off"))

    def test_off_env_allows_everything(self):  # AC 9
        self.assertIsNone(self.bash("echo x > tests/test_calc.py", env={"ITEMIZED_OFF": "1"}))


if __name__ == "__main__":
    unittest.main()
