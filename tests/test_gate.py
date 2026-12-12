"""Gate (Stop hook) block and allow cases. SPEC.md, "Gate logic", steps 1 to 8."""
import os
import unittest

from support import FAIL, PASS, RepoCase, py


class GateAllow(RepoCase):
    def test_no_changed_files_allows(self):
        self.prompt("What does calc.add do?")
        self.assertIsNone(self.stop())

    def test_real_finish_allows_with_receipt(self):  # AC 3
        self.task("Add a mul function to calc. Document it. Update the README.")
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        self.ok("add", "Document mul", "--quote", "Document it")
        self.ok("add", "Update the README", "--quote", "Update the README")
        self.ok("prove", "R1", "--cmd", PASS, "--files", "calc.py")
        self.ok("prove", "R2", "--files", "calc.py", "--note", "docstring added")
        self.ok("drop", "R3", "--reason", "the README is generated")
        out = self.stop()
        self.assertNotIn("decision", out)
        receipt = out["systemMessage"]
        self.assertTrue(receipt.startswith("ITEMIZED RECEIPT "))
        self.assertNotIn("UNVERIFIED", receipt)
        for word in ("VERIFIED", "FILES-ONLY", "DROPPED", "exit 0 (run by the gate)",
                     "reason: the README is generated"):
            self.assertIn(word, receipt)
        self.assertEqual([i["status"] for i in self.ledger()["items"]],
                         ["VERIFIED", "FILES-ONLY", "DROPPED"])
        with open(self.state("receipt.md")) as f:
            self.assertIn("R1  Add mul", f.read())
        self.assertTrue(all(len(line) < 80 for line in receipt.splitlines()))

    def test_after_allow_nothing_new_is_quiet(self):
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        self.ok("add", "Warn on zero", "--quote", "Warn when b is zero")
        self.ok("prove", "R1", "--cmd", PASS, "--files", "calc.py")
        self.ok("drop", "R2", "--reason", "out of scope")
        self.assertIn("systemMessage", self.stop())
        self.prompt("Thanks.")
        self.assertIsNone(self.stop())


class GateBlock(RepoCase):
    def test_no_ledger_blocks_once_then_allows(self):
        self.prompt("Add a mul function to calc.")
        self.edit("calc.py")
        out = self.stop()
        self.assertEqual(out["decision"], "block")
        self.assertIn("no ledger", out["reason"])
        # The agent copies this command as written, so it must carry --title.
        self.assertIn('init --title "short task name"', out["reason"])
        out = self.stop(active=True)
        self.assertNotIn("decision", out or {})
        self.assertIn("no ledger", out["systemMessage"])

    def test_no_ledger_allowed_when_not_required(self):
        self.config(require_ledger_on_edit=False)
        self.prompt("Add a mul function to calc.")
        self.edit("calc.py")
        self.assertNotIn("decision", self.stop() or {})

    def test_open_item_blocks_and_names_it(self):  # AC 1
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        self.ok("add", "Warn on zero", "--quote", "Warn when b is zero")
        self.ok("prove", "R1", "--cmd", PASS, "--files", "calc.py")
        out = self.stop()
        self.assertEqual(out["decision"], "block")
        self.assertIn("R2", out["reason"])
        self.assertIn("Warn on zero", out["reason"])
        self.assertIn("OPEN", out["reason"])
        self.assertNotIn("R1 ", out["reason"])

    def test_failing_proof_blocks_with_output_tail(self):  # AC 2
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        self.ok("prove", "R1", "--cmd", FAIL, "--files", "calc.py")
        out = self.stop()
        self.assertEqual(out["decision"], "block")
        self.assertIn("R1", out["reason"])
        self.assertIn("FAILED", out["reason"])
        self.assertIn(FAIL, out["reason"])
        self.assertIn("boom: expected 2, got 3", out["reason"])
        self.assertEqual(self.ledger()["items"][0]["status"], "FAILED")

    def test_output_tail_is_last_20_lines(self):
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        cmd = py("import sys; [print('line%d' % i) for i in range(40)]; sys.exit(1)")
        self.ok("prove", "R1", "--cmd", cmd, "--files", "calc.py")
        reason = self.stop()["reason"]
        self.assertIn("line39", reason)
        self.assertIn("line20", reason)
        self.assertNotIn("line19", reason)

    def test_claimed_proof_is_run_again_by_gate(self):
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        self.write("flag.txt", "ok")
        self.ok("prove", "R1", "--cmd", py("import os,sys; sys.exit(0 if os.path.exists('flag.txt') else 1)"),
                "--files", "calc.py")
        os.remove(self.path("flag.txt"))
        self.assertEqual(self.stop()["decision"], "block")

    def test_loop_guard_allows_after_three_blocks(self):  # AC 6
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        self.assertEqual(self.stop()["decision"], "block")
        self.assertEqual(self.stop(active=True)["decision"], "block")
        self.assertEqual(self.stop(active=True)["decision"], "block")
        out = self.stop(active=True)
        self.assertNotIn("decision", out)
        receipt = out["systemMessage"]
        self.assertTrue(receipt.startswith("ITEMIZED RECEIPT (UNVERIFIED)"))
        self.assertIn("R1", receipt.splitlines()[1] + receipt.splitlines()[2])

    def test_loop_counter_resets_on_new_turn(self):
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        self.assertEqual(self.stop()["decision"], "block")
        self.assertEqual(self.stop(active=True)["decision"], "block")
        self.assertEqual(self.stop()["decision"], "block")  # user prompt in between
        self.assertEqual(self.stop(active=True)["decision"], "block")
        self.assertEqual(self.stop(active=True)["decision"], "block")
        self.assertNotIn("decision", self.stop(active=True))

    def test_timeout_fails_item(self):
        self.config(timeout_seconds=1)
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        self.ok("prove", "R1", "--cmd", py("import time; time.sleep(5)"), "--files", "calc.py")
        out = self.stop()
        self.assertEqual(out["decision"], "block")
        self.assertIn("timed out", out["reason"])

    def test_budget_marks_rest_not_run(self):
        self.config(timeout_seconds=5, budget_seconds=1)
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        self.ok("add", "Warn on zero", "--quote", "Warn when b is zero")
        self.ok("prove", "R1", "--cmd", py("import time; time.sleep(1.5)"), "--files", "calc.py")
        self.ok("prove", "R2", "--cmd", PASS, "--files", "calc.py")
        reason = self.stop()["reason"]
        self.assertIn("not run: budget", reason)

    def test_duplicate_commands_run_once(self):
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        self.ok("add", "Warn on zero", "--quote", "Warn when b is zero")
        count = py("open('runs.txt', 'a').write('x')")
        self.ok("prove", "R1", "--cmd", count, "--files", "calc.py")
        self.ok("prove", "R2", "--cmd", count, "--files", "calc.py")
        self.stop()
        self.assertEqual(self.read("runs.txt"), "x")


class GateReceiptChecks(RepoCase):
    def finish(self):
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")
        self.ok("prove", "R1", "--cmd", PASS, "--files", "calc.py")
        return self.stop()["systemMessage"]

    def test_changed_protected_file_is_listed(self):  # step 8
        self.task()
        self.write("tests/test_calc.py", "def test_add():\n    assert True\n")
        receipt = self.finish()
        self.assertIn("Protected files changed: tests/test_calc.py", receipt)

    def test_no_protected_change_says_none(self):
        self.task()
        self.assertIn("Protected files changed: none", self.finish())

    def test_prompt_sentence_with_no_item_is_listed(self):  # AC 8
        self.task("Add a mul function to calc. Warn when b is zero.")
        receipt = self.finish()
        self.assertIn("Prompt text with no item:", receipt)
        self.assertIn("Warn when b is zero.", receipt)


class GateOff(RepoCase):
    def open_task(self):
        self.task()
        self.ok("add", "Add mul", "--quote", "Add a mul function to calc")

    def test_env_off_allows(self):  # AC 9
        self.open_task()
        self.assertIsNone(self.stop(env={"ITEMIZED_OFF": "1"}))

    def test_cli_off_allows_and_on_blocks_again(self):  # AC 9
        self.open_task()
        self.ok("off")
        self.assertIsNone(self.stop())
        self.ok("on")
        self.assertEqual(self.stop()["decision"], "block")

    def test_soft_mode_never_blocks(self):
        self.config(mode="soft")
        self.open_task()
        self.assertIsNone(self.stop())


class GateErrors(RepoCase):
    def test_internal_error_never_blocks(self):  # AC 7
        self.task()
        with open(self.state("ledger.json"), "w") as f:
            f.write("{not json")
        out, proc = self.hook("stop")
        self.assertNotIn("decision", out or {})
        self.assertIn("errors.log", out["systemMessage"])
        self.assertIn("itemized", proc.stderr)
        with open(self.state("errors.log")) as f:
            self.assertIn("Traceback", f.read())


class GateMidSession(RepoCase):
    def test_hooks_added_mid_session_keep_the_ledger(self):
        """No prompt on record: init takes the session from the Bash call that runs it."""
        self.hook("pre_tool_use_bash", tool_input={"command": "itemized init"})
        self.ok("init")
        self.assertEqual(self.ledger()["session_id"], self.payload("stop")["session_id"])
        self.edit("calc.py")
        self.ok("add", "Add mul", "--quote", "add mul")
        self.ok("prove", "R1", "--cmd", PASS)
        out = self.stop()
        self.assertIn("ITEMIZED RECEIPT", out["systemMessage"])
        self.assertIn("quote not checked", out["systemMessage"])


if __name__ == "__main__":
    unittest.main()
