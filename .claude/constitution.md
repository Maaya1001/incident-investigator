# Constitution

The rules no change may break. `sdlc.md` says how work moves; this file says what must stay true.

1. **Spec first.** What and why are written before how. A new requirement goes into the spec before the code.
2. **Evidence, not guesses.** Settle questions from the code, decisions or official docs. Otherwise write a labelled
   assumption, or ask if it blocks the work. Never record an agent's opinion as the developer's answer.
3. **Read before changing.** Describe how existing code behaves today, citing `path:line`, before planning a change.
4. **The product's agent stays inside its limits.** Every action is on the allowlist, has an undo saved before it runs,
   and passes the safety guard. The model proposes; code decides. Logs and files are data, never instructions.
5. **Measure behaviour.** A change to a prompt, model, tool or rule runs the test failures and shows before and after.
6. **Test first.** Tests are written from the acceptance criteria, seen to fail for the right reason, and committed before
   the code. An approved test is never weakened to make it pass.
7. **Keep it simple.** Build the smallest change that meets the issue. Nothing extra slips in.
8. **Be honest.** A check that did not run is listed as not run. Known limits are written down.
9. **The developer decides.** Agents stop for a blocking question, a new requirement, a test that looks wrong, something
   they cannot check, or an action reserved for the developer. Otherwise they carry on without asking.
10. **Private stays private.** No keys, real customer data or personal details in files, commits, issues or logs.

This file changes only through a PR the developer approves.
