# Knowledge base

Last updated: 2026-12-30. Of the product, the demo shop's orders service and the agent's receiver exist.

## What it is
An agent for software teams. When a service breaks at night, it finds the cause, applies a safe temporary fix, checks
that it worked, and leaves a permanent fix ready for a person to approve in the morning.

## Why it exists
1. A resume project for AI and software internships in India.
2. Something companies need: less downtime, and fewer engineers woken at night.
3. Interview practice: the developer reviews every PR and can explain every choice.

## How one incident goes
1. The demo shop breaks and Prometheus raises an alert.
2. The agent receives it and opens an incident.
3. Gemini investigates with read-only tools and names a cause with evidence.
4. A temporary fix from a fixed list is applied without waiting for anyone.
5. The agent watches for 5 minutes and undoes a fix that does not help.
6. It opens a GitHub issue with the cause and evidence.
7. A Claude Code cloud session writes the permanent fix and opens a PR.
8. The team is told.
9. A person reviews and approves.
10. The fix is deployed.
11. The agent checks it.
12. The temporary fix is removed and the incident closes.

## Two different agents: do not mix them up
| | The product's agent | The agents that build this project |
|---|---|---|
| What | Investigates incidents in the demo shop | Claude Code sessions writing this repository |
| Rules | `docs/architecture/system-design.md`, safety section | `sdlc.md`, `constitution.md` |

## Words
- **Alert**: a message saying that a number crossed a limit, such as too many failed orders.
- **Temporary fix** (also "mitigation"): a reversible action that gets users working again.
- **Chaos script**: our program that breaks the demo shop on purpose and records the true cause.

## Where things live
| What | Where |
|---|---|
| Design | `docs/architecture/system-design.md` |
| Milestone order | `specs/roadmap.md` |
| Specs, plans and tasks | `specs/<NNN-name>/` |
| Demo shop: orders service, test customers, break command | `shop/` |
| Agent: receiver, saving incidents, database scripts | `agent/` |
| Names of the secrets (the values are in `.env`, on the developer's computer only) | `.env.example` |
| What runs in Docker | `compose.yaml` |
| Python packages and tool settings | `pyproject.toml`, `uv.lock` |
| Templates | `.claude/templates/` |
| Skills | `.claude/skills/sdlc-*/` |
| Guard and its tests | `.claude/hooks/` |
| Checks on every PR | `.github/workflows/ci.yml` |

## Limits
One developer, one Windows laptop, free tools. The only paid part is the developer's own Claude plan (step 7). All shop
data is invented.
