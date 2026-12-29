# AI incident investigator: agent guide

Read these before any work, in order:
1. [knowledge-base.md](knowledge-base.md): what the project is and where things live.
2. [sdlc.md](sdlc.md): how work moves from a milestone to done.
3. [constitution.md](constitution.md): the rules no change may break.
4. [decisions.md](decisions.md): what was decided and why. Never reverse an Accepted decision without the developer.

## Hard rules
- **Git is allowed in this repository only.** Agents may branch, commit and push feature branches here. The developer's
  other repositories stay read-only.
- **Never merge, approve, push to `main`, force-push, or change repository settings, secrets or visibility.** The
  developer does these. A guard blocks the common mistakes; do not work around it.
- **Creating the GitHub repository, making anything public, creating accounts or adding collaborators** needs the
  developer's yes in chat first.
- **No attribution lines**: no `Co-Authored-By` in commits, and no "Generated with" line anywhere.
- **Never guess.** Ask, or write the assumption down with its reason.
- **Use plain words.** The developer is learning and must be able to explain every change in an interview.
- **Secrets**: never commit `.env`, keys or tokens, and never print their values. Never open the App's private key.
- **Commands for the developer** are written for PowerShell on Windows.

When code and these files disagree, the code is right: correct the file in the same PR.
