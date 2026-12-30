# Tasks: #4 An alert when orders fail

Tests come first, and each is seen to fail before its code is written.

## How the code behaves today
No existing product code changes. The shop already counts orders by result at `/metrics` (`shop/orders.py:43`), and
`compose.yaml` starts the shop only.

## Tests
- [ ] T1 More than 5% failed orders for 1 minute raises the alert, and a repaired shop clears it, in `monitoring/tests/rules.test.yml`
- [ ] T2 A short burst, 4% failures, a healthy shop and a shop without orders raise nothing, in `monitoring/tests/rules.test.yml`
- [ ] T3 The alert carries the secret, in `monitoring/tests/test_alerts.py`
- [ ] T4 The alert is repeated while the failure lasts, in `monitoring/tests/test_alerts.py`
- [ ] T5 Prometheus and Alertmanager accept their settings, in `monitoring/tests/test_alerts.py`

## Code
- [ ] T6 The rule `OrdersFailing` in `monitoring/rules.yml` (makes T1 pass)
- [ ] T7 The secret and the repeat in `monitoring/alertmanager.yml` (makes T3 and T4 pass)
- [ ] T8 Both containers and the secret in `compose.yaml`, and `.env.example`
- [ ] T9 CI job `Alert tests` in `.github/workflows/ci.yml`

## Checks
- [ ] T10 Each test fails when the setting it guards is spoiled
- [ ] T11 Shop broken in Docker: alert on Prometheus's page within 2 minutes, and gone after the repair
- [ ] T12 Every check in CI, on the last commit (results are in the PR)

## Coverage
| Criterion | Test | Code |
|---|---|---|
| More than 5% failed for 1 minute raises `OrdersFailing` | T1, T11 | T6 |
| A short burst does not | T2 | T6 |
| The alert carries the secret, which is not in the repository | T3 | T7, T8 |
| The alert is repeated while the failure lasts | T4 | T7 |
| SC-001: under 3 minutes to the action | T11 | T6, T7 |
