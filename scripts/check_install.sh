#!/bin/sh
# Install itemized three ways in clean temp folders. For each, run the hook command that the
# install docs give and make sure that the installed hook entry records a prompt.
# No model calls. Needs claude, npx, git and python3. Telemetry for npx skills is off.
#
# Usage: scripts/check_install.sh [SOURCE]
#   SOURCE: a local clone (absolute path) or owner/repo. Default: mishrakushal/itemized.
set -eu
SRC=${1:-mishrakushal/itemized}
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
export DISABLE_TELEMETRY=1 DO_NOT_TRACK=1

project() { mkdir -p "$T/$1/sub" && git -C "$T/$1" init -q -b main && echo "$T/$1"; }

# $1 label, $2 project folder, $3 hook command. The command runs from a subfolder through sh,
# as the agents run it.
check() {
  printf '{"session_id":"check","cwd":"%s","hook_event_name":"UserPromptSubmit","prompt":"Add mul."}' "$2" \
    | (cd "$2/sub" && sh -c "$3")
  if grep -q '"Add mul."' "$2/.itemized/prompts.jsonl" 2>/dev/null; then
    echo "ok    $1"
  else
    echo "FAIL  $1"; exit 1
  fi
}

# Claude Code plugin, in an empty Claude configuration folder.
P=$(project plugin)
export CLAUDE_CONFIG_DIR="$T/config"
(cd "$P" && claude plugin marketplace add "$SRC" >/dev/null && claude plugin install itemized@itemized --scope project >/dev/null)
ROOT=$(dirname "$(dirname "$(dirname "$(dirname "$(find "$T/config/plugins" -name itemized_hook.py | head -1)")")")")
CMD=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["hooks"]["UserPromptSubmit"][0]["hooks"][0]["command"])' "$ROOT/hooks/hooks.json")
CLAUDE_PLUGIN_ROOT="$ROOT" check "claude plugin install ($(basename "$ROOT"))" "$P" "$CMD"
unset CLAUDE_CONFIG_DIR

# npx skills for Claude Code, with the hooks from docs/install.md in .claude/settings.json.
P=$(project npx-claude-code)
(cd "$P" && npx -y skills add "$SRC" -s itemized -a claude-code -y >/dev/null)
CLAUDE_PROJECT_DIR="$P" check "npx skills add -a claude-code" "$P" \
  'python3 "$CLAUDE_PROJECT_DIR/.claude/skills/itemized/scripts/itemized_hook.py" || true'

# npx skills for Codex, with the hooks from docs/install.md in .codex/hooks.json.
P=$(project npx-codex)
(cd "$P" && npx -y skills add "$SRC" -s itemized -a codex -y >/dev/null)
check "npx skills add -a codex" "$P" \
  'python3 "$(git rev-parse --show-toplevel)/.agents/skills/itemized/scripts/itemized_hook.py" || true'
