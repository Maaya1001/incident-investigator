# Way of working

The method follows the one used by [OpsAgent](https://github.com/OFF-rtk/OpsAgent), rewritten for this project. Agents
do everything up to an open PR. The developer reviews and merges each one, the plan's PR included (D-010).

```
milestone -> spec -> plan -> PR -> [developer reviews, merges] -> issues
issue -> branch -> failing tests -> code -> PR -> [developer tries it, approves, merges] -> check -> close
```

## Steps
| # | Step | Result | Skill |
|---|---|---|---|
| 1 | Milestone | A goal of about one week and a "done when" list that can be watched | `sdlc-milestone` |
| 2 | Spec | `specs/<NNN-name>/spec.md`: what and why, no technology. Self-checked with at most 12 questions | `sdlc-milestone` |
| 3 | Plan | `plan.md`: design, drawing, decisions, issue texts. Opened as a PR with the spec. **Merging it is the green light** (D-010) | `sdlc-plan` |
| 4 | Issues | One reviewable change each, with testable criteria | `sdlc-plan` |
| 5 | Start | One new session takes one issue | `sdlc-start` |
| 6 | Build | Tests first, then code, then a draft PR | `sdlc-run` |
| 7 | Review | The developer tries it, comments, approves and merges | `sdlc-fix` |
| 8 | Check after merging | The developer confirms it works and closes the issue | `sdlc-verify` |

`sdlc-ask` puts blocking questions on the issue. `sdlc-sync` reports what waits on whom.

## Board
One GitHub Project holds every issue.

| Status | Meaning | Who acts next |
|---|---|---|
| Todo | Written, not started | agent |
| In progress | A session is working on it | agent |
| Needs input | A question waits on the issue (label `needs-input`) | developer |
| Testing | Draft PR open, checks running | agent |
| QA | PR ready for review | developer |
| Production verification | Merged, not yet confirmed | developer |
| Done | Confirmed, issue closed | - |

An answer or "changes requested" sends the card back to In progress.

## Rules for issues and PRs
- One issue, one branch (`<number>-<short-name>`), one PR, one session. At most 2 issue sessions at once.
- Product code must be reviewable in about 30 minutes, or the issue is split. Setup and docs may stay whole.
- A PR says `Part of #<id>`. It never uses close, fix or resolve right before an issue number, in the PR or in a commit:
  GitHub would close the issue before the developer has checked it.
- Labels: `type:feature|fix|chore|docs|eval` and `area:<part>`.

## Who does what on GitHub
- **Agents**: push feature branches, open PRs, write issues and comments, move cards.
- **Developer**: approves, merges, changes settings, checks after merging, closes issues.
- GitHub does not let a PR's author approve it, so agents push and write on GitHub as the project's App (D-008):
  `python -I .claude/tools/as_agent.py <git or gh command>`, from Git Bash. If it fails, stop. Never use the developer's
  sign-in instead.

## Not built yet
The board, its automation and the protection of `main` do not exist yet. Until they do, the
board steps are skipped, and each session says so.
