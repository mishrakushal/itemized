"""CLI commands, helpers, hook overhead and file size limits. SPEC.md, "CLI" and AC 10, 13."""
import json
import os
import statistics
import subprocess
import sys
import time
import unittest

from support import HOOK, PASS, FAIL, ROOT, RepoCase
import itemized  # importable after support sets the path


class Flow(RepoCase):
    def test_full_flow(self):
        self.task()
        self.assertIn("R1 added", self.ok("add", "Add mul", "--quote", "add a mul function"))
        self.ok("add", "Warn on zero", "--quote", "Warn when b is zero")
        self.assertIn("R1 CLAIMED", self.ok("prove", "r1", "--cmd", PASS, "--files", "calc.py"))
        self.assertIn("DROPPED", self.ok("drop", "R2", "--reason", "Out of scope, asked the user."))
        status = self.ok("status")
        self.assertIn("ITEMIZED STATUS", status)
        self.assertIn("CLAIMED", status)
        receipt = self.ok("receipt")
        self.assertIn("VERIFIED", receipt)
        self.assertIn("Out of scope", receipt)
        self.assertTrue(all(len(line) < 80 for line in receipt.splitlines()), receipt)
        self.assertEqual(self.read(".itemized/receipt.md").strip(), receipt.strip())
        pr = self.ok("pr")
        self.assertTrue(pr.startswith("## itemized receipt\n\n```text\n"))
        data = json.loads(self.ok("status", "--json"))
        self.assertEqual([i["status"] for i in data["items"]], ["VERIFIED", "DROPPED"])

    def test_files_only_proof(self):
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        out = self.ok("prove", "R1", "--files", "calc.py", "--note", "a new function, read it")
        self.assertIn("FILES-ONLY", out)
        self.assertNotIn("warning", out)

    def test_commands_need_a_ledger(self):
        p = self.cli("add", "x", "--quote", "y")
        self.assertEqual(p.returncode, 2)
        self.assertIn("no ledger", p.stderr)

    def test_off_and_on(self):
        self.ok("off")
        self.assertIn("is off", self.ok("status"))
        self.ok("on")
        self.assertFalse(os.path.exists(self.state("off")))


class Rejections(RepoCase):
    def setUp(self):
        super().setUp()
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function")

    def fails(self, *args):
        p = self.cli(*args)
        self.assertEqual(p.returncode, 2, p.stdout + p.stderr)
        return p.stderr

    def test_quote_must_be_in_prompts(self):
        self.assertIn("not in the user's prompts", self.fails("add", "Divide", "--quote", "add div"))

    def test_quote_ignores_case_and_spaces(self):
        self.ok("add", "Warn", "--quote", "  warn   WHEN b is zero ")

    def test_trivial_commands_are_rejected(self):
        for cmd in ("true", "echo ok", ": ", "exit 0", "echo a && true", "printf x | true"):
            self.assertIn("proves nothing", self.fails("prove", "R1", "--cmd", cmd), cmd)

    def test_prove_needs_cmd_or_files_with_note(self):
        self.assertIn("--cmd", self.fails("prove", "R1"))
        self.fails("prove", "R1", "--files", "calc.py")

    def test_file_not_changed_warns(self):
        out = self.ok("prove", "R1", "--cmd", PASS, "--files", "calc.py", "README.md")
        self.assertIn("not in the changed-file record: README.md", out)
        self.assertNotIn("calc.py", out)

    def test_drop_needs_reason(self):
        self.assertIn("--reason is empty", self.fails("drop", "R1", "--reason", " "))

    def test_unknown_item(self):
        self.fails("prove", "R9", "--cmd", PASS)

    def test_init_refuses_while_items_are_open(self):
        self.assertIn("still has open items: R1", self.fails("init"))
        self.ok("drop", "R1", "--reason", "done another way")
        self.prompt("Now add div.")
        self.ok("init")
        self.assertEqual(self.ledger()["items"], [])
        self.fails("add", "Add mul", "--quote", "Add a mul function")  # older prompt, older task

    def test_strict_mode_limits_commands(self):
        self.config(mode="strict", verify_commands=[PASS.split(" -c ")[0] + " -c"])
        self.ok("prove", "R1", "--cmd", PASS)
        self.assertIn("strict mode", self.fails("prove", "R1", "--cmd", "make test"))

    def test_bad_mode_is_an_error(self):
        self.config(mode="loud")
        self.fails("status")


class NoPrompts(RepoCase):
    def test_quote_not_checked_without_prompts(self):
        self.ok("init")
        self.ok("add", "Anything", "--quote", "words the hooks never saw")
        out = self.ok("prove", "R1", "--cmd", PASS, "--files", "calc.py")
        self.assertIn("quote not checked", out)
        self.assertIn("files not checked", out)
        self.assertIn("quote not checked", self.ok("receipt"))


class Verify(RepoCase):
    def setUp(self):
        super().setUp()
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function")

    def test_exit_codes(self):
        self.assertEqual(self.cli("verify").returncode, 1)  # R1 is open
        self.ok("prove", "R1", "--cmd", FAIL)
        self.assertEqual(self.cli("verify").returncode, 1)
        self.assertEqual(self.ledger()["items"][0]["status"], "FAILED")
        self.ok("prove", "R1", "--cmd", PASS)
        self.assertEqual(self.cli("verify").returncode, 0)
        self.assertEqual(self.ledger()["items"][0]["proof"]["last_run"]["by"], "verify")

    def test_ci_does_not_write(self):
        self.ok("prove", "R1", "--cmd", PASS)
        before = self.read(".itemized/ledger.json")
        p = self.cli("verify", "--ci", "--json")
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)["items"][0]["status"], "VERIFIED")
        self.assertEqual(self.read(".itemized/ledger.json"), before)

    def test_ci_without_ledger_passes(self):
        os.remove(self.state("ledger.json"))
        self.assertEqual(self.cli("verify", "--ci").returncode, 0)
        self.assertEqual(self.cli("verify").returncode, 2)


class Helpers(unittest.TestCase):
    def test_globs(self):
        cases = [
            ("tests/**", "tests/a/b.py", True), ("tests/**", "src/tests.py", False),
            ("**/test_*.py", "test_a.py", True), ("**/test_*.py", "a/b/test_a.py", True),
            ("**/*.spec.ts", "src/x.spec.ts", True), ("*.py", "a/b.py", False),
            (".github/workflows/**", ".github/workflows/ci.yml", True), ("a?.py", "ab.py", True),
            ("a?.py", "a/.py", False), ("**/__snapshots__/**", "x/__snapshots__/a.snap", True),
        ]
        for pattern, path, want in cases:
            self.assertEqual(itemized.matches(path, [pattern]), want, (pattern, path))

    def test_trivial(self):
        for cmd in ("true", "echo hi", "exit 1", "true && echo ok"):
            self.assertTrue(itemized.is_trivial(cmd), cmd)
        for cmd in ("pytest", "echo hi && pytest", "npm test", "test -f a"):
            self.assertFalse(itemized.is_trivial(cmd), cmd)

    def test_uncovered_sentences(self):
        prompt = "Add mul.\nWarn when b is zero. Keep it fast!\n```\ncode. here.\n```\nOk."
        missing = itemized.uncovered([prompt], ["add mul", "keep it fast"])
        self.assertEqual(missing, ["Warn when b is zero."])

    def test_relpath(self):
        self.assertEqual(itemized.relpath("/r", "/r/a/b.py"), "a/b.py")
        self.assertEqual(itemized.relpath("/r", "b.py", "/r/a"), "a/b.py")
        self.assertEqual(itemized.relpath("/r", "/elsewhere/c.py"), "/elsewhere/c.py")


class Overhead(RepoCase):
    def test_fast_path_under_200_ms(self):  # AC 10
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function")
        self.ok("prove", "R1", "--cmd", PASS)
        self.stop()  # the gate allows and records the activity: later stops are the fast path
        for name in ("pre_tool_use_edit", "post_tool_use_edit", "stop", "user_prompt_submit"):
            payload = json.dumps(self.payload(name, tool_input={"file_path": self.path("calc.py")}))
            times = []
            for _ in range(7):
                start = time.perf_counter()
                subprocess.run([sys.executable, HOOK], input=payload, capture_output=True, text=True,
                               cwd=self.dir, env=self.env, check=True)
                times.append(time.perf_counter() - start)
            self.assertLess(statistics.median(times), 0.2, name)


class FileLimits(unittest.TestCase):
    def lines(self, rel):
        with open(os.path.join(ROOT, rel)) as f:
            return len(f.read().splitlines())

    def test_skill_under_150_lines(self):  # AC 13
        self.assertLess(self.lines("skills/itemized/SKILL.md"), 150)

    def test_agents_under_40_lines(self):  # AC 13
        if os.path.exists(os.path.join(ROOT, "AGENTS.md")):
            self.assertLess(self.lines("AGENTS.md"), 40)


if __name__ == "__main__":
    unittest.main()
