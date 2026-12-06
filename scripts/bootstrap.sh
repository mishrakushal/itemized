#!/usr/bin/env bash
# Prepares this folder for the itemized project.
# Run it once, from a terminal, before you start Claude Code:
#   bash scripts/bootstrap.sh
# It never reads or prints a token. It only uses the gh login you already have.
set -euo pipefail

GH_USER="mishrakushal"
PROFILE_SRC="design/diagram-profile-itemized.md"
PROFILE_DIR="$HOME/.diagram-design/profiles"
PROFILE_DEST="$PROFILE_DIR/itemized.md"

say()  { printf '%s\n' "$*"; }
step() { printf '\n== %s\n' "$*"; }
fail() { printf '\nbootstrap: %s\n' "$*" >&2; exit 1; }

cd "$(dirname "$0")/.."
[ -f CLAUDE.md ] && [ -f "$PROFILE_SRC" ] || fail "Run this script from the unzipped itemized folder."

step "1/5 Tools"
for t in git gh python3 node npx; do
  command -v "$t" >/dev/null 2>&1 || fail "Missing tool: $t. Install it, then run this script again."
done
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
  || fail "Python 3.9 or later is required."
HAVE_CLAUDE=1
command -v claude >/dev/null 2>&1 || HAVE_CLAUDE=0
say "ok: git, gh, python3, node, npx"
if [ "$HAVE_CLAUDE" = 1 ]; then
  say "ok: claude"
else
  say "note: the claude command is not on PATH. Step 5 will tell you what to run inside Claude Code."
fi

step "2/5 GitHub account: $GH_USER"
gh auth status --hostname github.com >/dev/null 2>&1 \
  || fail "gh is not logged in. Run: gh auth login --hostname github.com (log in as $GH_USER), then run this script again."
ACTIVE="$(gh api user --jq .login 2>/dev/null || true)"
if [ "$ACTIVE" != "$GH_USER" ]; then
  say "The active gh account is '${ACTIVE:-unknown}'. Switching to $GH_USER."
  gh auth switch --hostname github.com --user "$GH_USER" >/dev/null 2>&1 \
    || fail "The account $GH_USER is not logged in to gh. Run: gh auth login --hostname github.com, then run this script again."
  ACTIVE="$(gh api user --jq .login)"
  [ "$ACTIVE" = "$GH_USER" ] || fail "Could not switch gh to $GH_USER."
fi
# Lets git use the gh login for https pushes to github.com.
gh auth setup-git --hostname github.com
say "ok: gh uses $GH_USER"

step "3/5 Local git repository and identity"
if [ ! -d .git ]; then
  git init -b main >/dev/null
  say "Created a git repository on branch main."
fi
GIT_NAME="$(gh api user --jq '.name // .login')"
[ -n "$GIT_NAME" ] || GIT_NAME="$GH_USER"
# The noreply address keeps your real email out of public commits.
GIT_EMAIL="$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"
git config --local user.name "$GIT_NAME"
git config --local user.email "$GIT_EMAIL"
say "ok: commits will use: $GIT_NAME <$GIT_EMAIL>"

step "4/5 Impeccable (design skill, project scope)"
npx --yes impeccable install --providers=claude --scope=project --yes
npx --yes impeccable hooks on
if ! npx --yes impeccable doctor --json >/tmp/impeccable-doctor.json 2>&1; then
  say "note: impeccable doctor reported findings (saved in /tmp/impeccable-doctor.json). Claude Code fixes them in Phase 0."
fi
say "ok: Impeccable installed in .claude/skills/impeccable"

step "5/5 Diagram Design (profile and plugin)"
mkdir -p "$PROFILE_DIR"
if [ -f "$PROFILE_DEST" ] && ! cmp -s "$PROFILE_SRC" "$PROFILE_DEST"; then
  BACKUP="$PROFILE_DEST.bak.$(date +%Y%m%d%H%M%S)"
  cp "$PROFILE_DEST" "$BACKUP"
  say "Saved your old itemized profile as $BACKUP"
fi
cp "$PROFILE_SRC" "$PROFILE_DEST"
say "ok: profile copied to $PROFILE_DEST"

PLUGIN_OK=0
if [ "$HAVE_CLAUDE" = 1 ]; then
  claude plugin marketplace add cathrynlavery/diagram-design >/dev/null 2>&1 || true
  if claude plugin install diagram-design@diagram-design >/dev/null 2>&1; then
    PLUGIN_OK=1
    say "ok: diagram-design plugin installed"
  fi
fi
if [ "$PLUGIN_OK" = 0 ]; then
  say "ACTION NEEDED: start Claude Code in this folder and run these two commands first:"
  say "  /plugin marketplace add cathrynlavery/diagram-design"
  say "  /plugin install diagram-design@diagram-design"
fi

step "Done"
say "Next:"
say "  1. Start Claude Code in this folder:  claude"
say "  2. Paste the prompt from KICKOFF.md as your first message."
