"""Run from the repository root: python -m unittest discover -s .claude/hooks"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

from guard import check

BLOCKED = [
    "git push",
    "git push origin",
    "git push origin main",
    "git push -u origin master",
    "git push origin HEAD",
    "git push origin HEAD:main",
    "git push origin 3-shop:refs/heads/main",
    "git push origin $branch",
    "git push --force origin 3-shop",
    "git push --force-with-lease origin 3-shop",
    "git push -uf origin 3-shop",
    "git push origin +3-shop",
    "git push --all origin",
    "git push origin --delete 3-shop",
    "git push origin :3-shop",
    "git -C D:/incident-investigator push origin main",
    'git -c user.name="A B" push origin main',
    "cd backend && git push origin main",
    "git status; git push origin main",
    "git status\ngit push origin main",
    "git push \\\n  origin main",
    "git push `\n  origin main",
    '"C:\\Program Files\\Git\\bin\\git.exe" push origin main',
    'bash -c "git push origin main"',
    "GH_TOKEN=x gh pr merge 4",
    "python -I .claude/tools/as_agent.py gh pr merge 4",
    "python -I .claude/tools/as_agent.py git push origin main",
    "gh pr merge 4 --squash",
    "gh pr review 4 --approve",
    "gh pr review 4 -a",
    "gh api -X PUT repos/o/r/pulls/4/merge",
    "gh api repos/o/r/pulls/4/reviews -f event=APPROVE",
    "gh api --method PUT repos/o/r/branches/main/protection --input x.json",
    "gh secret set KEY",
    "gh repo create incident-investigator --public",
    "gh repo edit --visibility public",
]

ALLOWED = [
    "git status",
    "git commit -m 'Explain why git push origin main is blocked'",
    'git commit -m "Stop gh pr merge"',
    "git push origin 3-shop",
    "git push -u origin HEAD:refs/heads/3-main-page",
    "git push origin 3-shop && gh pr create --draft",
    "git fetch origin main",
    "git merge origin/main",
    "gh pr view 4",
    "gh pr review 4 --comment --body ok",
    "gh pr ready 4",
    "gh issue create --title x --body y",
    "gh api repos/o/r/pulls/4/reviews",
    "gh api repos/o/r/branches/main/protection",
    "gh secret list",
    "echo git",
    "python -m unittest",
]


class Guard(unittest.TestCase):
    def test_blocked(self):
        for command in BLOCKED:
            with self.subTest(command):
                self.assertIsNotNone(check(command))

    def test_allowed(self):
        for command in ALLOWED:
            with self.subTest(command):
                self.assertIsNone(check(command))

    def run_hook(self, text):
        guard = Path(__file__).with_name("guard.py")
        return subprocess.run([sys.executable, "-I", str(guard)], input=text, capture_output=True, text=True)

    def test_exit_codes(self):
        for command, code in (("git status", 0), ("git push origin main", 2)):
            done = self.run_hook(json.dumps({"tool_input": {"command": command}}))
            self.assertEqual(done.returncode, code, done.stderr)

    def test_unreadable_input_is_blocked(self):
        self.assertEqual(self.run_hook("not json").returncode, 2)


if __name__ == "__main__":
    unittest.main()
