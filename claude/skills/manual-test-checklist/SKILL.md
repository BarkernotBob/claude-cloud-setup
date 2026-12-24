---
name: "manual-test-checklist"
description: "Use when the user asks for manual tests, a test checklist, or what to test next after a build or merged change."
---

# Manual test checklist

Fill this shell; do not redesign it. Only include changes that shipped and have not been manually tested yet.

## Gather (cheaply)
1. List merged PRs / closed issues since the last recorded test pass (check handoff notes or prior checklist).
2. For each, read only the issue/PR summary and acceptance criteria, not full diffs.
3. Skip anything already covered by automated tests unless it needs eyes on real UI/data.

## Output format
Write to `tests/next-manual-tests.md` (project shared folder if present, else repo), replacing the previous one:

```markdown
# Next manual tests — <date>
Build/version: <commit or release>
Setup: <one line: what to open, reinstall/reload steps, test data needed>

## <Change name> (#<issue>)
- [ ] <Action in plain words>. **Expect:** <observable result>
- [ ] <Edge case>. **Expect:** <result>

## Regression spot-checks
- [ ] <Core flow most likely to break>. **Expect:** <result>

## If something fails
Reply with the step number, what you saw, and a screenshot.
```

## Rules
- 2 to 5 steps per change; each step one action and one expected result.
- Order steps so setup is done once and steps flow without backtracking.
- Use the user's vocabulary, no file paths or code in steps.
- After the user reports results, record pass/fail in the project's handoff notes so the next checklist starts from there.
