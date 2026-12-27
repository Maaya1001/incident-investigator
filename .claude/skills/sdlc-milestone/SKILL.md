---
name: sdlc-milestone
description: Proposes the next milestone and, after the developer approves it, writes and checks its spec. Use when the developer asks what comes next or wants a new milestone.
---

# Propose a milestone, then write its spec

Read `.claude/sdlc.md` and `.claude/constitution.md` first; they win over this file.

1. Read `specs/roadmap.md`, `docs/architecture/system-design.md`, the decisions, and what earlier PRs left open.
2. Propose one milestone in plain words: its goal, a "done when" list the developer can watch happen, what it leaves out,
   and why it comes next. About one week of work.
3. **Stop.** Ask for approval in chat. Change it until they say yes.
4. Write `specs/<NNN-name>/spec.md` from `.claude/templates/spec.md`. Name no technology. Include what must never happen.
5. Settle open questions from evidence. Ask the developer only what blocks the plan, all at once, each with a
   recommended answer.
6. Check the spec with `.claude/templates/checklist.md` and correct what fails.
7. Commit, then continue with `sdlc-plan`.
