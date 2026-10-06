---
name: next
description: Look at the current repo and recommend the single next step in Isaiah's workflow (grill → spec → tickets → build → test → handoff). Use when he types /next, asks "what's next", "what should I do", "where was I", or seems unsure how to proceed.
---

# /next — one recommended next step

Isaiah is a non-coder running a Matt Pocock-style pipeline. He wants one clear
next move, not a menu. Gather the state, then answer in the format at the bottom.

## 1. Gather (read-only, fast)

Run what applies; skip what doesn't exist:

- Where am I? `pwd`. If not inside `~/Projects/<repo>`, the answer is "reopen this
  session in the repo folder" unless he's clearly doing non-repo work.
- `git status --short | wc -l`, `git log --oneline -3`, and ahead/behind
  (`git rev-list --left-right --count @{u}...HEAD`).
- `HANDOFF.md`: read its Next step section and count lines.
- `issues/00-index.md` and the `Status:` line of each `issues/NN-*.md`. Sort into
  not started / in progress / built awaiting manual test / done / parked.
- `docs/specs/`, `GLOSSARY.md`, `.github/workflows/`, and whether test files exist.
- GitHub backlog: `gh issue list --state open --limit 20 --json number,title,labels`.
- Context size: if this session is already past ~100k tokens, that trumps everything.

## 2. Decide: first match wins

1. Session past ~100k tokens → `/handoff`, then a fresh session.
2. Uncommitted or unpushed work → commit and push it (offer to do it now).
3. A ticket is `in-progress` → finish that ticket.
4. Tickets awaiting his manual test with no `Why you:` line (they predate the
   verify-first rule) → re-verify them yourself per Verification in
   ~/.claude/CLAUDE.md: verified ones go to `done`, the rest get `Why you:`.
   Offer to do it now; with 5+, use one subagent so this session stays small.
5. 3+ tickets awaiting his manual test, all with `Why you:` → test those first.
   List the first ticket's `## Manual test` steps inline so he can start right now.
6. HANDOFF.md over 80 lines, or tests with no CI → fix that hygiene first (offer to do it).
7. Ready tickets (not started, blockers done): one → build it in this session;
   two or more → `/implement-spec` (or one per fresh session).
8. A spec with no tickets → `/to-tickets`.
9. A backlog item or idea with no spec, bigger than a one-sitting fix → `/grill-with-docs`.
10. Open GitHub backlog issues that are small → `/backlog-work`.
11. Nothing open → ask what he wants to build next, with one suggestion drawn
    from HANDOFF or the backlog.

## 3. Answer

```
**Next:** <one imperative sentence>
Why: <one line: the fact from step 1 that decided it>
Then: <the step after, one line>
```

Offer to do it now if it's something you can do (commit, trim HANDOFF, add CI,
start the ticket). Don't list the rules you didn't pick.
