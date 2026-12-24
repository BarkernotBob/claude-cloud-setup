#!/usr/bin/env python3
"""PreToolUse(Bash) guard: blocks git commands that throw away work or rewrite
pushed history. Plain `git push` is fine; only the destructive forms stop.

Also blocks git commands that rewrite many working-tree files at once in a
repo inside iCloud Drive (the Obsidian vault): iCloud answers a burst of
rewrites with "<name> 2.md" conflict copies (hundreds of them on 2026-10-11).

Escape hatch: once Isaiah OKs a specific command in chat, re-run it with
ALLOW_DESTRUCTIVE_GIT=1 (or ALLOW_ICLOUD_GIT=1 for the iCloud rule) in front.
"""
import json
import os
import re
import shlex
import sys

ICLOUD_MARKER = "/Library/Mobile Documents/"
# Subcommands that rewrite files across the working tree.
ICLOUD_REWRITERS = {"pull", "merge", "rebase", "switch", "checkout", "cherry-pick",
                    "revert", "am", "stash"}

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


def git_dir_arg(args):
    """Value of a leading `-C <dir>` global option, if any."""
    i = 0
    while i < len(args) and args[i].startswith("-"):
        if args[i] == "-C" and i + 1 < len(args):
            return args[i + 1]
        i += 2 if args[i] in GLOBAL_OPTS_WITH_VALUE else 1
    return None


def subcommand(args):
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in GLOBAL_OPTS_WITH_VALUE else 1
    return (args[i], args[i + 1:]) if i < len(args) else (None, [])


def icloud_reason_for(args, cwd):
    """Reason string if this git call would rewrite many files in an iCloud repo."""
    sub, rest = subcommand(args)
    if sub not in ICLOUD_REWRITERS:
        return None
    if sub == "stash" and rest[:1] and rest[0] in ("list", "show"):
        return None
    if sub == "checkout" and "--" in rest and rest.index("--") < len(rest) - 1 \
            and all(a not in (".", ":/") for a in rest[rest.index("--") + 1:]):
        return None  # restoring named files only
    target = git_dir_arg(args)
    path = os.path.join(cwd, os.path.expanduser(target)) if target else cwd
    if ICLOUD_MARKER not in os.path.abspath(path) + "/":
        return None
    return (f"git {sub} rewrites many files at once inside iCloud Drive, which makes iCloud "
            "spawn ' 2' conflict copies of notes. In the vault, only commit/push/fetch/status/"
            "log/diff. If a push is rejected, stop and tell Isaiah instead of pulling")


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    cmd = (data.get("tool_input") or {}).get("command") or ""
    if "git" not in cmd:
        return
    cwd = data.get("cwd") or os.getcwd()
    for segment in re.split(r"&&|\|\||;|\||\n", cmd):
        try:
            tokens = shlex.split(segment)
        except ValueError:
            tokens = segment.split()
        if len(tokens) >= 2 and tokens[0] == "cd":
            cwd = os.path.join(cwd, os.path.expanduser(tokens[1]))
            continue
        for idx, tok in enumerate(tokens):
            if tok == "git" or tok.endswith("/git"):
                why = None
                if "ALLOW_DESTRUCTIVE_GIT=1" not in cmd:
                    why = reason_for(tokens[idx + 1:])
                if not why and "ALLOW_ICLOUD_GIT=1" not in cmd:
                    icloud = icloud_reason_for(tokens[idx + 1:], cwd)
                    if icloud:
                        print(json.dumps({"hookSpecificOutput": {
                            "hookEventName": "PreToolUse",
                            "permissionDecision": "deny",
                            "permissionDecisionReason": (
                                f"Blocked by git-safety hook: {icloud}. If Isaiah explicitly approves "
                                "this exact command in chat, re-run it prefixed with ALLOW_ICLOUD_GIT=1."
                            ),
                        }}))
                        return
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
