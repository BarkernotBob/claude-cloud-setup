# HANDOFF — claude-cloud-setup

## Status
A hand-updated snapshot of Isaiah's skills and global rules for cloud
sessions (claude.ai/code, the phone app, Routines). A cloud environment's
setup script (`cloud/setup-stub.sh`) clones this repo and runs
`cloud/apply.sh`, which links everything into `~/.claude`.

The source of truth is `~/Projects/claude-setup`. The last snapshot was
taken 2026-12-24.

## Just changed
Refreshed 2026-12-24: context-size limits removed, current global rules, iCloud
git guard, manual-test-checklist skill.

## Next step
To refresh, run `cloud/publish.sh` in claude-setup, review the diff, commit.
No refresh is scheduled.

## Gotchas
- Never edit rules here first. Change claude-setup, then copy them over.
