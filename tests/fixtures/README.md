# Hook payload fixtures

The files without a `codex_` prefix are real hook payloads from Claude Code. The tests feed them to `skills/itemized/scripts/itemized_hook.py` on stdin.

- Claude Code version: 2.1.334
- Recorded on: 2026-12-07
- Doc page: https://code.claude.com/docs/en/hooks

## How they were recorded

1. A scratch git project got a `.claude/settings.json` with one command hook per event: `UserPromptSubmit`, `PreToolUse`, `PostToolUse` (matcher `Edit|Write|NotebookEdit|Bash`), and `Stop`. The hook wrote its stdin to a file.
2. One `claude -p` run used Edit, Write, NotebookEdit, and Bash, then stopped.
3. The `Stop` hook blocked the first stop once. This gave a second `Stop` payload with `stop_hook_active: true`.
4. A script replaced the project path with `/tmp/itemized-fixture/proj` and the transcript path with a path under `/home/user`. No other field changed.

The tests replace `/tmp/itemized-fixture/proj` with the path of a temporary repository.

## Files

| File | Event | Tool |
|---|---|---|
| `user_prompt_submit.json` | UserPromptSubmit | |
| `pre_tool_use_edit.json`, `post_tool_use_edit.json` | PreToolUse, PostToolUse | Edit (`file_path`) |
| `pre_tool_use_write.json`, `post_tool_use_write.json` | PreToolUse, PostToolUse | Write (`file_path`) |
| `pre_tool_use_notebook_edit.json`, `post_tool_use_notebook_edit.json` | PreToolUse, PostToolUse | NotebookEdit (`notebook_path`) |
| `pre_tool_use_bash.json`, `post_tool_use_bash.json` | PreToolUse, PostToolUse | Bash (`command`) |
| `post_tool_use_failure_bash.json` | PostToolUseFailure | Bash command that exits 1 |
| `stop.json` | Stop | `stop_hook_active: false` |
| `stop_hook_active.json` | Stop | `stop_hook_active: true` |

If Claude Code changes a field, record the payloads again with the same steps.

## Codex fixtures (built, not recorded)

The `codex_*.json` files were written by hand, because no logged-in Codex CLI was available. They follow the Codex hooks docs (https://learn.chatgpt.com/docs/hooks, read 2026-12-07) and the payload code in openai/codex (`apply_patch.rs`, `context.rs`, `hook_names.rs`). The `model`, `session_id`, `turn_id` and `tool_response` values are placeholders.

| File | Event | Tool |
|---|---|---|
| `codex_pre_tool_use_apply_patch.json`, `codex_post_tool_use_apply_patch.json` | PreToolUse, PostToolUse | apply_patch (patch text in `command`) |
| `codex_pre_tool_use_bash.json` | PreToolUse | Bash (`command`) |

If a logged-in Codex CLI is available, record real payloads with the steps above and replace these files.
