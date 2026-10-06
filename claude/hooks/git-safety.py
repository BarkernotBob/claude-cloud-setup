#!/usr/bin/env python3
"""PreToolUse(Bash) guard: blocks git commands that throw away work or rewrite
pushed history. Plain `git push` is fine; only the destructive forms stop.

Escape hatch: once Isaiah OKs a specific command in chat, re-run it with
ALLOW_DESTRUCTIVE_GIT=1 in front.
"""
import json
import re
import shlex
import sys

GLOBAL_OPTS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}


def reason_for(args):
    """Return a reason string if this git invocation is destructive, else None."""
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in GLOBAL_OPTS_WITH_VALUE else 1
    if i >= len(args):
        return None
    sub, rest = args[i], args[i + 1:]

    if sub == "push":
        for a in rest:
            if a in ("--force", "--force-with-lease", "--force-if-includes", "--mirror", "--delete", "-d") \
                    or a.startswith("--force-with-lease=") \
                    or re.fullmatch(r"-[a-zA-Z]*[fd][a-zA-Z]*", a) \
                    or (a.startswith("+") and len(a) > 1) \
                    or (a.startswith(":") and len(a) > 1):
                return "force-push / remote delete rewrites or removes history on GitHub"
    if sub == "reset" and "--hard" in rest:
        return "reset --hard throws away uncommitted work"
    if sub == "clean" and any(a == "--force" or re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", a) for a in rest):
        return "clean -f permanently deletes untracked files"
    if sub == "branch" and any(a == "-D" or re.fullmatch(r"-[a-zA-Z]*D[a-zA-Z]*", a) for a in rest):
        return "branch -D deletes a branch even if it was never merged"
    if sub == "checkout" and (any(a in (".", ":/") for a in rest) or "-f" in rest or "--force" in rest):
        return "checkout . / -f discards uncommitted changes"
    if sub == "restore" and any(a in (".", ":/") for a in rest) and ("--staged" not in rest or "--worktree" in rest):
        return "restore . discards uncommitted changes"
    if sub == "stash" and rest[:1] and rest[0] in ("drop", "clear"):
        return "stash drop/clear deletes saved work"
    if sub in ("filter-branch", "filter-repo"):
        return "history rewrite"
    return None


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    cmd = (data.get("tool_input") or {}).get("command") or ""
    if "git" not in cmd or "ALLOW_DESTRUCTIVE_GIT=1" in cmd:
        return
    for segment in re.split(r"&&|\|\||;|\||\n", cmd):
        try:
            tokens = shlex.split(segment)
        except ValueError:
            tokens = segment.split()
        for idx, tok in enumerate(tokens):
            if tok == "git" or tok.endswith("/git"):
                why = reason_for(tokens[idx + 1:])
                if why:
                    print(json.dumps({"hookSpecificOutput": {
                        "hookEventName": "PreToolUse",
                        "permissionDecision": "deny",
                        "permissionDecisionReason": (
                            f"Blocked by git-safety hook: {why}. Find a non-destructive route "
                            "(new commit, git revert, git stash, git branch -d). If Isaiah explicitly "
                            "approves this exact command in chat, re-run it prefixed with ALLOW_DESTRUCTIVE_GIT=1."
                        ),
                    }}))
                    return
                break


if __name__ == "__main__":
    main()
