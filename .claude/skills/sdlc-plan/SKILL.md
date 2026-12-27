---
name: sdlc-plan
description: Turns a milestone's spec into a design, decisions, a drawing and issue texts for the developer to approve, then creates the issues. Use when a spec is ready or the developer asks for a plan.
---

# Plan a milestone

Read `.claude/sdlc.md` and `.claude/constitution.md` first; they win over this file.

1. Read the spec, the decisions and the code the design builds on.
2. Write `specs/<NNN-name>/plan.md` from `.claude/templates/plan.md`: the smallest design that meets the spec.
3. Add each real choice to `.claude/decisions.md` as Proposed, with what was rejected. Check prices, limits and library
   behaviour in current official docs and note the date.
4. Draw it in `docs/architecture/` with Mermaid.
5. Write every issue's full text: what, why, testable criteria with at least one "must not", what to check after merging,
   and labels. Two issues that can run together must not change the same files.
6. Check that every requirement has an issue.
7. **Stop.** Explain the plan in plain words and ask one question: do they approve it? A paid service or a new account is
   a separate question.
8. After the yes, set `**Status**: approved by the developer, <date>`, mark its decisions Accepted, and commit.
9. Create the milestone, its issues in Todo, and write their numbers into the plan. No GitHub repository yet: say so, and
   keep the issue texts in the plan.
