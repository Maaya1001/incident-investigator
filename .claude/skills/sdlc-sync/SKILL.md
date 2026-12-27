---
name: sdlc-sync
description: Reads the board, issues, PRs and checks, reports what waits on the developer, and starts the next work. Use when the developer says sync or asks where things stand.
---

# Where things stand

Read `.claude/sdlc.md` and `.claude/constitution.md` first; they win over this file.

1. Read GitHub as it is now: the board, open issues, open PRs with their comments and checks, and the milestone's plan.
2. Correct cards that do not match the facts, and say which.
3. Report briefly, with links:
   - **Waits on you**: reviews, questions, checks after merging. Oldest first.
   - **Agents next**.
   - **Looks odd**.
4. Then act: pick up answered questions, then reviews and red checks, then the next Todo issue whose plan is approved and
   whose dependencies are merged. At most 2 issue sessions at once.
5. End with the one thing the developer should do first.

No GitHub repository yet: report from the local files and say so.
