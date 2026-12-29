# Tasks: #3 Orders service that can be broken, with test customers and CI checks

Tests come first, and each is seen to fail before its code is written.

## How the code behaves today
No existing product code changes. CI has two jobs, for the working method and for committed keys.

## Tests
- [x] T1 Orders succeed with the switch off, and at least half fail with it on, in `shop/tests/test_orders.py`
- [x] T2 A change of the switch works without a restart, in `shop/tests/test_orders.py`
- [x] T3 A missing or damaged switch file means "off", in `shop/tests/test_orders.py`
- [x] T4 The numbers page counts orders by result, in `shop/tests/test_orders.py`
- [x] T5 The command turns the switch on and off, in `shop/tests/test_switch.py`
- [x] T6 A customer survives a shop that fails or does not answer, in `shop/tests/test_customers.py`

## Code
- [x] T7 The switch and its command in `shop/switch.py` (makes T5 pass)
- [x] T8 The orders service in `shop/orders.py` (makes T1 to T4 pass)
- [x] T9 The test customers in `shop/customers.py` (makes T6 pass)
- [x] T10 `shop/Dockerfile` and the start of `compose.yaml`
- [x] T11 CI jobs for tests, style and types in `.github/workflows/ci.yml`

## Checks
- [x] T12 Each new CI check fails on a planted mistake
- [x] T13 Started in Docker, broken and repaired without a restart
- [ ] T14 Every check in CI, on the last commit (results are in the PR)

## Coverage
| Criterion | Test | Code |
|---|---|---|
| Switch off: orders succeed | T1, T13 | T8 |
| Switch on: at least half fail | T1, T13 | T8 |
| A change works without a restart | T2, T13 | T7, T8 |
| Missing or damaged file means "off" | T3, T13 | T7 |
| Numbers page counts by result | T4, T13 | T8 |
| CI runs tests, style and types | T12, T14 | T11 |
