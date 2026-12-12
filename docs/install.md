# Install itemized

itemized needs Python 3.9 or later and git. It runs on macOS and Linux. Version 0.1 does not support Windows directly. On Windows, use WSL (Windows Subsystem for Linux) and install inside it.

Pick the section for your agent.

| Agent | Install method | Hooks |
|---|---|---|
| Claude Code | Plugin | Installed with the plugin |
| Claude Code | `npx skills` | You add them to `.claude/settings.json` |
| Codex | `npx skills` | You add them to `.codex/hooks.json` |
| Other agents | The skill or `AGENTS.md` | None. Soft mode, plus a git pre-push check |

A hook is a command that Claude Code or Codex runs at a fixed point, for example before a tool call. The agent does not decide whether it runs. itemized uses hooks to record your prompts and to guard test files. When the agent stops, a hook checks the ledger. Without hooks, itemized runs in soft mode: the agent follows the skill, but nothing blocks it.

## Claude Code: plugin

```
claude plugin marketplace add mishrakushal/itemized
claude plugin install itemized@itemized
```

This installs the skill and the hooks for all your projects. To install for one project only, add `--scope project` to the second command. That writes `.claude/settings.json` in the project, which you can commit for your team.

To make sure that it works, start Claude Code and type `/itemized:itemized`. It shows the ledger status. In a project with no ledger, it says "No ledger".

## Claude Code: npx skills

```
npx skills add mishrakushal/itemized -s itemized -a claude-code
```

This copies the skill to `.claude/skills/itemized/` in the current project. The skill alone runs in soft mode. To add the hooks, put this in `.claude/settings.json` in the project:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {"hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/skills/itemized/scripts/itemized_hook.py\" || true", "timeout": 10}]}
    ],
    "PreToolUse": [
      {"matcher": "Edit|Write|NotebookEdit|Bash",
       "hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/skills/itemized/scripts/itemized_hook.py\" || true", "timeout": 10}]}
    ],
    "PostToolUse": [
      {"matcher": "Edit|Write|NotebookEdit|Bash",
       "hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/skills/itemized/scripts/itemized_hook.py\" || true", "timeout": 10}]}
    ],
    "PostToolUseFailure": [
      {"matcher": "Bash",
       "hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/skills/itemized/scripts/itemized_hook.py\" || true", "timeout": 10}]}
    ],
    "Stop": [
      {"hooks": [{"type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/skills/itemized/scripts/itemized_hook.py\" || true", "timeout": 660}]}
    ]
  }
}
```

If your `.claude/settings.json` already has a `hooks` key, add these events to it. The `|| true` at the end makes sure that a missing hook file never blocks the agent. The Stop hook gets 660 seconds, because the gate can spend up to 600 seconds on proof commands.

To make sure that it works, start Claude Code and type `/itemized`. It shows the ledger status.

`npx skills` is a third-party tool. It sends anonymous usage data unless you set `DISABLE_TELEMETRY=1`. itemized itself makes no network calls.

## Codex

```
npx skills add mishrakushal/itemized -s itemized -a codex
```

This copies the skill to `.agents/skills/itemized/` in the current project. Codex loads skills from that folder. To add the hooks, create `.codex/hooks.json` in the project:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {"hooks": [{"type": "command", "command": "python3 \"$(git rev-parse --show-toplevel)/.agents/skills/itemized/scripts/itemized_hook.py\" || true", "timeout": 10}]}
    ],
    "PreToolUse": [
      {"matcher": "apply_patch|Bash",
       "hooks": [{"type": "command", "command": "python3 \"$(git rev-parse --show-toplevel)/.agents/skills/itemized/scripts/itemized_hook.py\" || true", "timeout": 10}]}
    ],
    "PostToolUse": [
      {"matcher": "apply_patch|Bash",
       "hooks": [{"type": "command", "command": "python3 \"$(git rev-parse --show-toplevel)/.agents/skills/itemized/scripts/itemized_hook.py\" || true", "timeout": 10}]}
    ],
    "Stop": [
      {"hooks": [{"type": "command", "command": "python3 \"$(git rev-parse --show-toplevel)/.agents/skills/itemized/scripts/itemized_hook.py\" || true", "timeout": 660}]}
    ]
  }
}
```

Codex runs a project hook only after you trust it. Start Codex, type `/hooks`, and trust each itemized hook. If a hook definition changes, Codex asks again.

Codex differs from Claude Code in two ways:

- Codex hooks cannot ask you for permission. If the agent changes a protected file (an existing test or CI file), the change goes through. Codex shows a warning, and the receipt lists the file under "Protected files changed".
- The Codex support follows the Codex hooks documentation (https://learn.chatgpt.com/docs/hooks) and the Codex source code. It was not tested in a live Codex session yet. If something does not work, open an issue.

To turn itemized off in Codex, start Codex with `ITEMIZED_OFF=1`, or run this in your terminal:

```
python3 .agents/skills/itemized/scripts/itemized.py off
```

## Other agents: soft mode and a pre-push check

1. Copy the skill folder into your project. `npx skills` supports many agents. For example:
   `npx skills add mishrakushal/itemized -s itemized -a cursor`.
2. If your agent reads a rules file, copy the text of `AGENTS.md` from this repository into it. If the skill folder is not in `.agents/skills/itemized/`, change the path in it.

In soft mode, the agent keeps the ledger because the rules tell it to. Nothing blocks it. To add a check that does not depend on the agent, add a git pre-push hook:

```
cat > .git/hooks/pre-push <<'EOF'
#!/bin/sh
exec python3 .agents/skills/itemized/scripts/itemized.py verify --ci
EOF
chmod +x .git/hooks/pre-push
```

Before each push, `verify --ci` runs every proof command again. It exits 1 while an item is not done, and git stops the push. If there is no ledger, it exits 0. It does not change the ledger.

If `.git/hooks/pre-push` already exists, this command replaces it. In that case, add the `exec` line to your hook instead.

A CI step can run the same command. But the ledger lives in `.itemized/`, and itemized tells git to ignore that folder. A CI job sees no ledger, so the step passes, unless you commit the ledger yourself.

## Turn itemized off

- Claude Code plugin: type `/itemized:itemized off`. Type `/itemized:itemized on` to turn it on again.
- Claude Code with `npx skills`: type `/itemized off` and `/itemized on`.
- Any agent: set the environment variable `ITEMIZED_OFF=1` before you start the agent.
- Any project: set `"mode": "soft"` in `.itemized.json`.

When itemized is off, nothing blocks and nothing asks. The hooks still record your prompts.

## Uninstall

Claude Code plugin:

```
claude plugin uninstall itemized@itemized
claude plugin marketplace remove itemized
```

If you installed with `--scope project`, add `--scope project` to the first command.

`npx skills`:

```
npx skills remove itemized -y
```

Do not add `-a` to this command. With `-a codex`, version 1.10.1 reported success but left the files in place.

Then remove the itemized hooks from `.claude/settings.json` or `.codex/hooks.json`. If you added a pre-push hook, remove it too.

Each project also has a `.itemized/` folder with the ledger, the receipts, and the recorded prompts. Delete it with `rm -rf .itemized`.
