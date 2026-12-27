# Plan: milestone 1, a thin working version without AI

**Status**: approved when the developer merges the PR that brings it to `main` (D-010)
**Spec**: [spec.md](spec.md) | **Date**: 2026-12-27 | **Drawings**: [thin-version.md](../../docs/architecture/thin-version.md)

## In short
One small shop service, one way to break it, one alert, and one action that puts it right. The agent saves each step in a
database, so it can stop at any moment and carry on.

The failure: the shop has a new checkout behind a switch called `new_checkout`. Turned on, most orders fail. The action:
turn it off. This is how teams often recover from a bad release.

## Design
| Requirement | How it is met |
|---|---|
| FR-001 | The database allows one open incident per alert fingerprint. A repeat adds a timeline line |
| FR-002 | Alertmanager sends a secret in the `Authorization` header. The receiver compares it in constant time |
| FR-003 | One list in code: the alert `OrdersFailing` belongs to `set_feature_flag(new_checkout, off)`. Any other alert goes to "needs a person" |
| FR-004 | The action's row, with its undo, is committed before the switch is touched |
| FR-005 | A job due after the watch time asks Prometheus for the share of failed orders. It must be under 5%, with orders coming in |
| FR-006 | Otherwise the worker applies the saved undo and sets the state `needs_human` |
| FR-007 | Jobs live in Postgres. A job whose worker died is free again after 60 seconds. One action per incident |
| FR-008 | A `timeline_events` table, and a command that prints one incident |
| FR-009 | The agent's container gets the switch file's folder and nothing else. It has no access to Docker |
| FR-010 | One `compose.yaml`, and CI jobs for tests, style and types |

### Folders
```text
shop/         the orders service, the test customers, the break command
agent/        receiver, worker, database scripts, story command
monitoring/   Prometheus and Alertmanager settings
compose.yaml  starts everything
```

## Tests
| Story | Kind of test |
|---|---|
| 1b, 1c, 1d | The receiver with a real, empty database |
| 2a, 2b | The worker with a real database and a stand-in for Prometheus |
| 3a | The worker is stopped after each saved step, then started again |
| 4a | The story command on a prepared incident |
| Alert rule | Prometheus's own rule tester (`promtool test rules`) |
| 1a, SC-001, SC-002 | The whole system in Docker, by one script. Run by hand before review, because it takes minutes |

## Decisions
D-009 (no AI first), D-010 (merging approves a plan), D-011 (the switch as first action), D-012 (tools and versions).

## Issues
| # | Issue | Serves | Depends on |
|---|---|---|---|
| 1 | Record milestone 1's spec and plan | - | - |
| 2 | Orders service that can be broken, with test customers and CI checks | FR-010 | 1 |
| 3 | An alert when orders fail | SC-001 | 2 |
| 4 | Receive an alert and open one incident | FR-001, FR-002 | 2 |
| 5 | Worker: apply the one safe action, once | FR-003, FR-004, FR-007, FR-009 | 4 |
| 6 | Check the result, and undo what did not help | FR-005, FR-006 | 5 |
| 7 | One command to start it, one to tell an incident's story, and the full trial | FR-008, FR-010, SC-001 to SC-003 | 3, 6 |

Issues 3 and 4 can run at the same time. Issues 2 to 7 are created on GitHub after this plan is merged.

### 1. Record milestone 1's spec and plan
- **What and why**: later sessions start from `main`, so the spec, plan, drawings and decisions must be there.
- **Acceptance**: every requirement has an issue; every relative link works; the plan must not contradict an Accepted
  decision.
- **After merging, check**: the drawings show correctly on GitHub.
- **Labels**: `type:docs`, `area:sdlc`

### 2. Orders service that can be broken, with test customers and CI checks
- **What and why**: something real to watch and to break, and automatic checks from the first line of product code.
- **Acceptance**: with the switch off, orders succeed; with it on, at least half fail; a change of the switch works without
  a restart; a missing or damaged switch file means "off" and must not stop the service; the numbers page counts orders
  by result; CI runs tests, style and types.
- **After merging, check**: start it, break it, and watch orders fail.
- **Labels**: `type:feature`, `area:shop`

### 3. An alert when orders fail
- **What and why**: the system must hear about a failure without a person.
- **Acceptance**: more than 5% failed orders for 1 minute raises `OrdersFailing`; a short burst must not; the alert carries
  the secret, which is not in the repository; the alert is repeated while the failure lasts.
- **After merging, check**: break the shop, and see the alert on Prometheus's page within 2 minutes.
- **Labels**: `type:feature`, `area:monitoring`

### 4. Receive an alert and open one incident
- **What and why**: the start of every incident, safe against repeats and strangers.
- **Acceptance**: a valid alert saves an incident and a job together; a repeat adds a timeline line only; a wrong or missing
  secret is refused and must not save anything; with the database down, the answer is an error, so that Alertmanager
  sends it again; a "resolved" message must not open an incident.
- **After merging, check**: send a prepared alert twice, and see one incident.
- **Labels**: `type:feature`, `area:agent`

### 5. Worker: apply the one safe action, once
- **What and why**: the shop recovers without a person.
- **Acceptance**: the undo is saved before the switch changes; an unknown alert changes nothing and ends in `needs_human`;
  stopped after any step, it finishes with one action; two workers must not run the same job.
- **After merging, check**: break the shop, send the alert, and see the switch turn off.
- **Labels**: `type:feature`, `area:agent`

### 6. Check the result, and undo what did not help
- **What and why**: an action is only good if the shop really recovered.
- **Acceptance**: under 5% failures with orders coming in gives `mitigated`; more failures, no orders or no answer from
  Prometheus gives the undo and `needs_human`, and must not say `mitigated`; a failed undo is recorded with what to do by
  hand.
- **After merging, check**: break the shop in a way the action cannot help, and see the undo.
- **Labels**: `type:feature`, `area:agent`

### 7. One command to start it, one to tell an incident's story, and the full trial
- **What and why**: anyone can try it, and the milestone is shown to work.
- **Acceptance**: one command starts everything on a clean computer with Docker; the story command lists every step in
  order; the trial script passes 5 times in a row and prints the times; no secret may appear in the story.
- **After merging, check**: the seven "done when" points of the spec.
- **Labels**: `type:feature`, `area:infra`

## Risks
- **The laptop is short of memory.** Only what this milestone needs is started; log search and dashboards wait.
- **Files shared between containers behave differently on Windows.** The switch file lives in a Docker volume, not in a
  Windows folder.
- **The slow full trial is skipped.** Its result is part of issue 7's PR.
