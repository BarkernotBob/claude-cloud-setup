#!/bin/bash
# Give a cloud session (claude.ai/code, phone, Routines) the Mac's skills and
# global rules. Runs inside the cloud VM, never on a Mac, from the Default
# environment's setup script (cloud/setup-stub.sh), once per cache build.
# It reads the PUBLIC snapshot BarkernotBob/claude-cloud-setup (made by
# cloud/publish.sh, only when Isaiah asks), because cloud sessions can't
# reach this private repo. Never exits non-zero: it must not stop a session.
set -u
log() { echo "[claude-setup] $*" >&2; }
[ "${CLAUDE_CODE_REMOTE:-}" = true ] || [ "${1:-}" = --setup ] || [ "${1:-}" = --test ] \
  || { log "not a cloud session, skipping"; exit 0; }

SETUP="${CLAUDE_SETUP_DIR:-/opt/claude-cloud-setup}"
MATT="${MATT_SKILLS_DIR:-/opt/mattpocock-skills}"
SITE="${SITE_DIR:-/opt/barkernotbob-site}"
C="$SETUP/claude"

sync_repo() { # sync_repo <url> <dir> [sparse path]
  if [ -d "$2/.git" ]; then
    git -C "$2" remote set-url origin "$1"
    timeout 20 git -C "$2" pull -q --ff-only 2>/dev/null || log "couldn't update $2 (using the copy on disk)"
  elif [ -n "${3:-}" ]; then
    timeout 60 git clone -q --depth 1 --filter=blob:none --sparse "$1" "$2" \
      && git -C "$2" sparse-checkout set "$3" || log "couldn't clone $1"
  else
    timeout 60 git clone -q --depth 1 "$1" "$2" || log "couldn't clone $1"
  fi
}

if [ "${1:-}" != --test ]; then
  sync_repo https://github.com/BarkernotBob/claude-cloud-setup.git "$SETUP"
  sync_repo https://github.com/mattpocock/skills.git "$MATT"
  sync_repo https://github.com/BarkernotBob/BarkernotBob.github.io.git "$SITE" .claude/commands
fi
[ -d "$C" ] || { log "claude-cloud-setup not available; cloud session runs without Isaiah's setup"; exit 0; }

# Claude Code may run as root or as another user; set up every home it could use.
homes="${HOME:-/root}"
[ "${1:-}" = --test ] || for h in /root /home/*; do [ -d "$h" ] && homes="$homes $h"; done

for H in $(printf '%s\n' $homes | sort -u); do
  D="$H/.claude"
  mkdir -p "$D/skills" "$D/agents" "$D/commands" "$D/hooks"
  ln -sfn "$C/CLAUDE.md" "$D/CLAUDE.md"
  ln -sfn "$C/hooks/git-safety.py" "$D/hooks/git-safety.py"
  for f in "$C"/agents/*.md; do ln -sfn "$f" "$D/agents/$(basename "$f")"; done

  # Own skills, minus the Mac-only ones (they sync ~/Projects on a Mac).
  for s in "$C"/skills/*/; do
    s=$(basename "$s")
    case "$s" in pickup|wrapup) continue ;; esac
    ln -sfn "$C/skills/$s" "$D/skills/$s"
  done

  # Matt Pocock's skills: only the ones listed in matt-skills.txt, as on the Macs.
  grep -vE '^\s*(#|$)' "$SETUP/matt-skills.txt" | while read -r s; do
    src=$(find "$MATT/skills" -mindepth 2 -maxdepth 2 -type d -name "$s" -not -path '*/in-progress/*' 2>/dev/null | head -1)
    if [ -n "$src" ]; then ln -sfn "$src" "$D/skills/$s"; else log "Matt skill '$s' not found"; fi
  done

  # /backlog commands belong to the website repo.
  for f in "$SITE"/.claude/commands/backlog*.md; do [ -f "$f" ] && ln -sfn "$f" "$D/commands/$(basename "$f")"; done

  # Cloud-only user settings: just the git safety guard.
  # The Mac settings.json isn't used here: its other hooks and paths are Mac-only.
  cat > "$D/settings.json" <<EOF
{
  "hooks": {
    "PreToolUse": [
      { "matcher": "Bash", "hooks": [ { "type": "command", "command": "python3 $D/hooks/git-safety.py" } ] }
    ]
  }
}
EOF
  [ "$H" = /root ] || chown -R --reference="$H" "$D" 2>/dev/null || true
done
log "cloud setup applied for: $homes"
exit 0
