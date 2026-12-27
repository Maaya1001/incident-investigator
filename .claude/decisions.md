# Decisions

**Accepted** means the developer decided it. **Proposed** is an agent's recommendation that still waits for them.
A decision is never edited to say the opposite: add a new one that replaces it.

## D-001: An AI incident investigator
- **Status**: Accepted, December 2026.
- **Why**: it is useful to any software company, technical, and less common among student projects.
- **Rejected**: tax reconciliation, a customer-support bot, review analysis.

## D-002: Temporary fix at once, permanent fix after approval
- **Status**: Accepted, December 2026.
- **Decision**: the agent applies a reversible fix from a fixed list without waiting. Permanent code needs a person's
  approval. The temporary fix is removed once the permanent one works.
- **Rejected**: letting the model write emergency code, which nobody has checked.

## D-003: A Claude Code cloud session writes the permanent fix
- **Status**: Accepted, 2026-12-27.
- **Decision**: the agent opens an issue, then starts a Claude Code cloud session that opens the PR. It uses the
  developer's own paid plan.
- **Rejected**: GitHub Copilot, whose free student sign-ups were uncertain; a GitHub Actions workflow.
- **Backup**: Aider with the Gemini key.

## D-004: Gemini's free plan investigates
- **Status**: Accepted, 2026-12-27.
- **Decision**: all model calls go through one Python module, so the model can be changed later.
- **Rejected for now**: a paid model; a model running on the laptop.

## D-005: OpsAgent's way of working
- **Status**: Accepted, 2026-12-27.
- **Decision**: the same flow, rewritten in our own files. OpsAgent has no licence, so nothing is copied from it.
- **Different here**: plain project skills instead of a plugin, because one repository uses them; commands for the
  developer in PowerShell; no attribution lines.

## D-006: Agents may use git in this project
- **Status**: Accepted, 2026-12-27.
- **Decision**: agents run git here, and only here. The method still keeps merging, approving and `main` for the
  developer.

## D-007: A public GitHub repository with a protected `main`
- **Status**: Proposed.
- **Why**: it is a portfolio piece, and GitHub's free plan protects branches only in public repositories.
- **Needs**: the developer's yes, the repository's name, and which GitHub account owns it.

## D-008: A separate GitHub account for the agents
- **Status**: Proposed.
- **Why**: GitHub does not let someone approve their own PR. With a second account opening PRs, the developer's approval
  can be required.
- **Needs**: the developer creates the account and signs it in; agents never handle its password.
- **Rejected**: agents using the developer's account, which makes a required approval impossible.

## D-009: A thin working version before the AI
- **Status**: Proposed. Changes the build order in the design.
- **Decision**: milestone 1 takes one alert through every basic part with one fixed action and no model.
- **Why**: it proves the path works before a model makes failures harder to understand.
- **Rejected**: building the whole demo shop first, which shows nothing about the agent for a week.
