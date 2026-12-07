# Hook payload fixtures

These files are real hook payloads from Claude Code. The tests feed them to `hooks/itemized_hook.py` on stdin.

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
