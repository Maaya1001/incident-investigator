"""Stops an agent's shell command when it would do something only the developer may do (.claude/CLAUDE.md).

Claude Code sends each command as JSON on stdin before running it. Exit code 2 blocks it, 0 lets it through.

Limit: this reads command text, so a script file or a deliberate disguise gets past it. It catches mistakes. The real
protection is GitHub's own rule on `main`.
"""
import json
import re
import shlex
import sys

GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
PUSH_OPTIONS_WITH_VALUE = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}
PROTECTED = {"main", "master"}
NAME_THE_BRANCH = "Name the feature branch: git push origin HEAD:refs/heads/<issue>-<short-name>"


def commands(text):
    """Splits shell text into commands, each a list of words. Quoted text stays one word."""
    text = re.sub(r"[\\`]\r?\n", " ", text)
    for line in re.split(r"[\r\n]+", text):
        reader = shlex.shlex(line, posix=True, punctuation_chars=";|&()")
        reader.whitespace_split = True
        reader.escape = ""  # a backslash is part of a Windows path
        words = []
        try:
            for word in reader:
                if word and set(word) <= set(";|&()"):
                    yield words
                    words = []
                else:
                    words.append(word)
        except ValueError:  # an open quote, for example in a message over several lines
            words = line.split()
        yield words


def program(word):
    return re.split(r"[\\/]", word)[-1].lower().removesuffix(".exe")


def check_push(args):
    flags, places, skip = [], [], False
    for arg in args:
        if skip:
            skip = False
        elif arg.startswith("-"):
            flags.append(arg)
            skip = arg in PUSH_OPTIONS_WITH_VALUE
        else:
            places.append(arg)
    if any(f.startswith("--force") or re.fullmatch(r"-[a-zA-Z]*f[a-zA-Z]*", f) for f in flags):
        return "Pushed history is never rewritten. Add a new commit and push normally."
    if any(f in ("--all", "--mirror", "--branches") for f in flags):
        return f"This could also push `main`. {NAME_THE_BRANCH}"
    if any(f in ("--delete", "-d", "--prune") for f in flags):
        return "Agents do not delete pushed branches. Give the developer the command."
    branches = places[1:]
    if not branches:
        return f"A push must say where it goes. {NAME_THE_BRANCH}"
    for branch in branches:
        if branch.startswith("+"):
            return "Pushed history is never rewritten. Add a new commit and push normally."
        if branch.startswith(":"):
            return "Agents do not delete pushed branches. Give the developer the command."
        target = branch.split(":")[-1].removeprefix("refs/heads/")
        if "$" in target or "*" in target or target in ("HEAD", "@"):
            return f"The guard cannot tell which branch this reaches. {NAME_THE_BRANCH}"
        if target in PROTECTED:
            return f"Only the developer's merge reaches `main`. {NAME_THE_BRANCH}"
    return None


def check_git(args):
    i = 0
    while i < len(args) and args[i].startswith("-"):
        i += 2 if args[i] in GIT_OPTIONS_WITH_VALUE else 1
    return check_push(args[i + 1:]) if args[i:i + 1] == ["push"] else None


def check_gh(args):
    area, action = (args + ["", ""])[:2]
    if (area, action) == ("pr", "merge"):
        return "Only the developer merges. Mark the PR ready and ask for a review."
    if (area, action) == ("pr", "review") and any(a == "--approve" or re.fullmatch(r"-[a-z]*a[a-z]*", a) for a in args):
        return "Only the developer approves a PR."
    if area in ("secret", "variable", "ruleset") and action not in ("list", "get", "view", "check"):
        return "Only the developer changes secrets, variables and rules."
    if area == "repo" and action in ("create", "delete", "edit", "rename", "archive", "unarchive"):
        return "Creating or changing a repository needs the developer."
    if area == "api":
        text = " ".join(args)
        writes = re.search(r"(?:-X|--method)[ =]?(?:PUT|POST|PATCH|DELETE)|(?:^| )(?:-[fF]|--field|--raw-field|--input)", text, re.I)
        if re.search(r"mergePullRequest|enablePullRequestAutoMerge|addPullRequestReview", text):
            return "Only the developer merges and approves."
        if writes and re.search(r"/merges?\b|/reviews\b|/protection|/rulesets|/collaborators|/secrets|/git/refs", text):
            return "Merging, approving and repository settings are for the developer."
    return None


def check(text):
    """The reason to block this text, or None."""
    for words in commands(text):
        for i, word in enumerate(words):
            name = program(word)
            if name in ("bash", "sh", "pwsh", "powershell", "cmd"):
                for inner in words[i + 1:]:
                    if " " in inner and (reason := check(inner)):
                        return reason
            if name in ("git", "gh"):
                reason = (check_git if name == "git" else check_gh)(words[i + 1:])
                if reason:
                    return reason
                break  # what follows are this command's own words, such as a commit message
    return None


def main():
    try:
        text = json.load(sys.stdin)["tool_input"]["command"]
        reason = check(text)
    except Exception as error:  # a guard that breaks must not open the gate
        reason = f"The guard could not read this command ({type(error).__name__})."
    if reason:
        print(f"Blocked by the project's guard: {reason}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
