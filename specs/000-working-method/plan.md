# Plan: milestone 0, the working method

**Status**: draft
**Date**: 2026-12-27

## In short
Every later change follows the same path, and the developer approves each one.

## Done when
1. The rules, skills, guard and templates are in the repository.
2. The guard stops a push to `main` in a real session.
3. `main` on GitHub accepts only PRs that the developer approved and that pass the checks.
4. One small issue goes from Todo to Done.

## Issues
| # | Issue | Depends on | State |
|---|---|---|---|
| 1 | Rules, skills, guard, templates and design in the repository | - | written, committed locally |
| 2 | GitHub repository, protected `main`, agents' account, board | 1, D-007, D-008 | waits for the developer |
| 3 | Board automation: an answer, a request for changes or a merge moves the card | 2 | not started |
| 4 | Trial run with one small issue | 3 | not started |

## Only the developer can do
- Say yes to a public repository, choose its name and its owner account.
- Create the agents' GitHub account and sign it in.
- Protect `main` and make the checks required.
