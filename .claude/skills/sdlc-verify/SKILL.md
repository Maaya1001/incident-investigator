---
name: sdlc-verify
description: Gives the developer exact steps to check merged work and says what to do if it fails. Use after a PR is merged.
---

# Check after merging

Read `.claude/sdlc.md` and `.claude/constitution.md` first; they win over this file.

1. Confirm that the PR is merged, the issue is still open, and the card is in Production verification.
2. Give at most 10 steps in PowerShell, starting with updating `main`. For each: what to do and what they should see.
   Include one thing that must **not** happen.
3. Ask one question: did it pass?
   - **Yes**: ask them to close the issue.
   - **No**: find the cause, write it on the issue, and recommend a new issue or undoing the merge.

Never close the issue yourself, and never call something verified that only you ran.
