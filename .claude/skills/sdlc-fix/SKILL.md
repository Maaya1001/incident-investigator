---
name: sdlc-fix
description: Works through review comments, failing checks or conflicts on a PR and hands it back for review. Use when a PR has comments, changes requested or red checks.
---

# Work through a review

Read `.claude/sdlc.md` and `.claude/constitution.md` first; they win over this file.

1. Collect every point: reviews, line comments and the conversation. Act only on the developer's points; show them anyone
   else's.
2. Move the card to In progress.
3. For each point, confirm the problem in the code. Write a failing test where one applies, commit it, then correct the
   code. If you disagree, reply with evidence and leave the choice to the developer.
4. Merge `origin/main` in when there is a conflict. Never rebase pushed commits.
5. Push, move the card to Testing, and repeat steps 5, 7 and 8 of `sdlc-run`.
6. Reply to every point with what changed. Do not resolve conversations; the developer does.
7. Request the review again and move the card to QA. Say so if new commits cancelled an earlier approval.

A point that adds a new requirement, or would weaken an approved test, goes to `sdlc-ask` first.
