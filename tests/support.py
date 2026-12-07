"""Shared setup for the itemized tests: a temporary git repository and runners
that feed recorded hook payloads (tests/fixtures/) through the real entry script."""
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HOOK = os.path.join(ROOT, "skills", "itemized", "scripts", "itemized_hook.py")
CLI = os.path.join(ROOT, "skills", "itemized", "scripts", "itemized.py")
FIXTURES = os.path.join(HERE, "fixtures")
FIXTURE_CWD = "/tmp/itemized-fixture/proj"
PY = shlex.quote(sys.executable)

sys.path.insert(0, os.path.dirname(CLI))


def py(code):
    """A shell command that runs one line of Python."""
    return "%s -c %s" % (PY, shlex.quote(code))


PASS = py("print('1 passed')")
FAIL = py("import sys; print('boom: expected 2, got 3'); sys.exit(1)")


class RepoCase(unittest.TestCase):
    def setUp(self):
        self.dir = os.path.realpath(tempfile.mkdtemp(prefix="itemized-test-"))
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.env = {k: v for k, v in os.environ.items() if k != "ITEMIZED_OFF"}
        self.write("calc.py", "def add(a, b):\n    return a + b\n")
        self.write("tests/test_calc.py", "import calc\n\ndef test_add():\n    assert calc.add(1, 2) == 3\n")
        self.write("nb.ipynb", '{"cells": [], "metadata": {}, "nbformat": 4, "nbformat_minor": 5}\n')
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "init")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.dir, check=True, capture_output=True)

    def path(self, rel):
        return os.path.join(self.dir, rel)

    def write(self, rel, text):
        os.makedirs(os.path.dirname(self.path(rel)), exist_ok=True)
        with open(self.path(rel), "w") as f:
            f.write(text)

    def read(self, rel):
        with open(self.path(rel)) as f:
            return f.read()

    def state(self, name):
        return os.path.join(self.dir, ".itemized", name)

    def ledger(self):
        with open(self.state("ledger.json")) as f:
            return json.load(f)

    def payload(self, name, **changes):
        with open(os.path.join(FIXTURES, name + ".json")) as f:
            data = json.loads(f.read().replace(FIXTURE_CWD, self.dir))
        data.update(changes)
        return data

    def hook(self, name, env=None, **changes):
        """Run the hook entry with a fixture. Return (parsed stdout or None, process)."""
        p = subprocess.run(
            [sys.executable, HOOK], input=json.dumps(self.payload(name, **changes)),
            capture_output=True, text=True, cwd=self.dir, env=dict(self.env, **(env or {})))
        self.assertEqual(p.returncode, 0, p.stderr)
        return (json.loads(p.stdout) if p.stdout.strip() else None), p

    def cli(self, *args, env=None):
        return subprocess.run(
            [sys.executable, CLI, *args], capture_output=True, text=True, cwd=self.dir,
            env=dict(self.env, **(env or {})))

    def ok(self, *args):
        p = self.cli(*args)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return p.stdout

    def prompt(self, text):
        return self.hook("user_prompt_submit", prompt=text)

    def edit(self, rel, text="x = 1\n", tool="Edit"):
        """Change a file the way an agent does: guard, write, recorder."""
        name = {"Edit": "edit", "Write": "write"}[tool]
        inp = {"file_path": self.path(rel)}
        out, _ = self.hook("pre_tool_use_" + name, tool_input=inp)
        self.write(rel, text)
        self.hook("post_tool_use_" + name, tool_input=inp)
        return out

    def stop(self, active=False, env=None):
        out, _ = self.hook("stop_hook_active" if active else "stop", env=env)
        return out

    def config(self, **values):
        with open(self.path(".itemized.json"), "w") as f:
            json.dump(values, f)

    def task(self, prompt="Add a mul function to calc. Warn when b is zero."):
        """A recorded prompt, a ledger, and one changed file."""
        self.prompt(prompt)
        self.ok("init", "--title", "calc work")
        self.edit("calc.py", "def add(a, b):\n    return a + b\n\ndef mul(a, b):\n    return a * b\n")
