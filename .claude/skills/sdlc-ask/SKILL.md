---
name: sdlc-ask
description: Puts every blocking question about an issue into one comment with recommended answers, and picks the work up after the reply. Use when an issue is blocked or its question has been answered.
---

# Ask the developer

Read `.claude/sdlc.md` and `.claude/constitution.md` first; they win over this file.

1. Try to settle it from the code, decisions, spec or official docs. If the work can continue, take the best answer, label
   it an assumption and list it in the PR.
2. Otherwise write **one** issue comment with every question. For each: what is blocked, what was checked, the recommended
   answer and why. Use plain words.
3. Add the label `needs-input`, assign the developer, move the card to Needs input, and give them the question in chat.
4. **Stop.**

After the answer: only the developer's own reply counts. Record it with its date in the spec, the decisions or the
tasks, remove the label, move the card to In progress, and continue where the work stopped.
