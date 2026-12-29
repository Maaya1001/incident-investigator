---
name: sdlc-start
description: Takes one issue from Todo to In progress in a new session. Use when a fresh session is given an issue number to work on.
---

# Take one issue

Read `.claude/sdlc.md` and `.claude/constitution.md` first; they win over this file.

**Stop and say why, before changing anything, if:**
- the milestone's plan is not on `main` (merging it is the approval, D-010);
- an issue it depends on is not merged;
- the card is not in Todo, or a branch or PR for it already exists;
- `python -I .claude/tools/as_agent.py --check` does not show the App signed in (D-008).

Then:
1. Read the issue with all its comments, the spec and the plan.
2. `git fetch origin main`, then create the branch `<number>-<short-name>` from `origin/main`.
3. Assign the issue and move its card to In progress.
4. Continue with `sdlc-run` in the same turn.
