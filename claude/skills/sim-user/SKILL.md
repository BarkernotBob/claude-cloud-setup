---
name: sim-user
description: Run simulated first-time-user walkthroughs of an app with distinct personas. Use before sharing an app, before a demo, when the UI is complete, or when an app is declared ready.
---

# Simulated-user walkthrough

Run the finished app past first-time strangers before Isaiah shares it.

## Protocol

1. Identify the built artifact to test (HTML file, dev-server URL, deployed URL). The subagent gets ONLY this — no design docs, no rationale.
2. Pick **at least 2** personas from this directory (all 3 for anything being shared publicly):
   - `persona-doc-churner.md`
   - `persona-nontechnical.md`
   - `persona-skeptic.md`
3. For each persona, launch the `sim-user` subagent. The prompt = the full text of the persona file + the artifact path/URL + "follow your system-prompt protocol."
4. Run personas as parallel subagents; they must not see each other's reports.
5. Synthesize for Isaiah: blockers every persona hit, per-persona confusions, garbage-input failures, and each "Would I return" verdict. An app is not "ready to share" if any persona answered no because of a fixable defect.
