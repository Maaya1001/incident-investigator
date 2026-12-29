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
- **Status**: Accepted, 2026-12-27. Protecting `main` is still to be done by the developer.
- **Why**: it is a portfolio piece, and GitHub's free plan protects branches only in public repositories.
- **Where**: https://github.com/Maaya1001/incident-investigator

## D-008: Agents work on GitHub as a GitHub App
- **Status**: Accepted by the developer on 2026-12-29.
- **Decision**: a private GitHub App, installed on this repository only, pushes branches and opens PRs for the agents.
  They go through `.claude/tools/as_agent.py`, which runs one `git` or `gh` command as the App.
- **Why**: GitHub does not let someone approve their own PR. With PRs opened by the App, the developer's approval counts
  and can be required. The App has no password, its working keys last one hour, and it reaches no other repository.
- **Needs**: the developer creates the App and keeps its private key in `~/.incident-investigator/`, outside the
  repository. Agents never open or print that file. The App gets no right to change repository settings.
- **Rejected**: a second personal account, which means another email, password and sign-in to look after.
- **Known limit**: an App cannot use a project board owned by a personal account. Moving cards needs another way, to be
  decided with the board.

## D-009: A thin working version before the AI
- **Status**: Accepted when milestone 1's plan is merged. Changes the build order in the design.
- **Decision**: milestone 1 takes one alert through every basic part with one fixed action and no model.
- **Why**: it proves the path works before a model makes failures harder to understand.
- **Rejected**: building the whole demo shop first, which shows nothing about the agent for a week.

## D-010: Agents work up to the PR; merging is the approval
- **Status**: Accepted, 2026-12-27.
- **Decision**: agents do everything up to an open PR without asking in between. The developer reviews and approves. A
  milestone's spec and plan also arrive as a PR, and merging it is the green light for that milestone's issues.
- **Rejected**: asking for approval in chat before each step, which stops the work and leaves no record on GitHub.

## D-011: The first safe action is turning a switch off
- **Status**: Accepted when milestone 1's plan is merged.
- **Decision**: the shop's new checkout sits behind a switch in a small file. The agent may change that switch and nothing
  else.
- **Why**: it is easy to undo, harmless when done twice, and gives the agent no power over the computer.
- **Rejected for now**: going back to an older version, and restarting a service. Both need control of Docker, which is
  close to control of the whole computer. Milestone 4 has to solve that safely.

## D-012: Tools and versions for milestone 1
- **Status**: Accepted when milestone 1's plan is merged.
- **Decision**: Python 3.13 with uv, FastAPI, PostgreSQL 18, Prometheus 3 and Alertmanager 0.35, all in Docker Compose.
  pytest for tests, Ruff for style, Pyright for types. Exact versions are locked when each one is added.
- **Why**: free, common in companies, and already part of the design. uv installs its own Python, so the older one on the
  developer's computer does not matter.
- **Rejected**: a separate queue such as Redis. Jobs in the database are saved together with the incident.
