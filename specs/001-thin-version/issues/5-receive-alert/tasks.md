# Tasks: #5 Receive an alert and open one incident

Tests come first, and each is seen to fail before its code is written.

## How the code behaves today
No existing product code changes. `compose.yaml` starts only the shop, and the tests and type check cover only `shop/`.

## Tests
All in `agent/tests/test_receiver.py`, against a real PostgreSQL that `agent/tests/conftest.py` starts in Docker.
- [x] T1 An alert saves an incident, a job and a timeline line, and never only a part of them
- [x] T2 A repeat adds a timeline line only, also when two copies arrive at the same moment
- [x] T3 One message with several alerts opens one incident for each
- [x] T4 A "resolved" message does not open an incident
- [x] T5 A wrong or missing secret is refused and saves nothing; the comparison takes constant time; no empty secret
- [x] T6 With the database down the answer is an error

## Code
- [ ] T7 The tables in `agent/database/001_incidents.sql` (makes T1 to T4 pass)
- [ ] T8 Saving alerts in `agent/incidents.py` (makes T1 to T4 pass)
- [ ] T9 The receiver in `agent/receiver.py` (makes T5 and T6 pass)
- [ ] T10 `agent/Dockerfile`, and the receiver and database in `compose.yaml`
- [x] T11 Test, style and type checks cover `agent/`

## Checks
- [ ] T12 In Docker: a prepared alert sent twice gives one incident; with the database stopped the answer is an error
- [ ] T13 Every check in CI, on the last commit (results are in the PR)

## Coverage
| Criterion | Test | Code |
|---|---|---|
| A valid alert saves an incident and a job together | T1, T12 | T7, T8 |
| A repeat adds a timeline line only | T2, T12 | T7, T8 |
| Several alerts in one message | T3 | T8 |
| Wrong or missing secret: refused, nothing saved | T5, T12 | T9 |
| Database down: an error | T6, T12 | T9 |
| "Resolved" opens nothing | T4 | T8 |
