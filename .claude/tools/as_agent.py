"""Runs one git or gh command as the project's GitHub App, so agents' work does not carry the developer's name (D-008).

    python -I .claude/tools/as_agent.py gh pr create ...
    python -I .claude/tools/as_agent.py git push origin HEAD:refs/heads/3-orders-service
    python -I .claude/tools/as_agent.py --check

The App's private key stays outside the repository, in ~/.incident-investigator/: `app-id` and `app.pem`. From it this
asks GitHub for a key that lasts one hour and reaches this repository only. That key is handed to the command and never
printed. If anything fails, the command does not run: it must never fall back to the developer's account.
"""
import base64
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

OWNER, REPO = "Maaya1001", "incident-investigator"
API = "https://api.github.com"
HOME = Path.home() / ".incident-investigator"


class SetupError(Exception):
    pass


def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def signed_pass(app_id, key_file, now):
    """The short note, signed with the private key, that proves to GitHub we are the App."""
    openssl = shutil.which("openssl")
    if not openssl:
        raise SetupError("openssl was not found. Run this from Git Bash, which includes it.")
    # A minute in the past, because this computer's clock may be slightly ahead of GitHub's.
    claims = {"iat": now - 60, "exp": now + 540, "iss": app_id}
    text = ".".join(b64(json.dumps(part).encode()) for part in ({"alg": "RS256", "typ": "JWT"}, claims))
    done = subprocess.run([openssl, "dgst", "-sha256", "-sign", str(key_file)], input=text.encode(), capture_output=True)
    if done.returncode:
        raise SetupError(f"{key_file} is not a usable private key.")
    return f"{text}.{b64(done.stdout)}"


def ask(path, key, body=None):
    request = urllib.request.Request(
        API + path,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Accept": "application/vnd.github+json", "User-Agent": "as-agent"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as reply:
            return json.load(reply)
    except urllib.error.HTTPError as error:
        raise SetupError(f"GitHub answered {error.code} to {path}. Is the App installed on {OWNER}/{REPO}?") from None
    except urllib.error.URLError as error:
        raise SetupError(f"GitHub could not be reached ({error.reason}).") from None


def sign_in(home=HOME, now=None):
    """Returns the one-hour key and the App's name."""
    id_file, key_file = home / "app-id", home / "app.pem"
    for file in (id_file, key_file):
        if not file.is_file():
            raise SetupError(f"{file} is missing. The developer sets up the App (decision D-008).")
    proof = signed_pass(id_file.read_text(encoding="utf-8-sig").strip(), key_file, int(now or time.time()))
    slug = ask("/app", proof)["slug"]
    installation = ask(f"/repos/{OWNER}/{REPO}/installation", proof)["id"]
    reply = ask(f"/app/installations/{installation}/access_tokens", proof, {"repositories": [REPO]})
    return reply["token"], slug


def environment(token, slug, user_id, base):
    """What the command needs to act as the App: its key for gh and for pushes, and its name on commits."""
    name, email = f"{slug}[bot]", f"{user_id}+{slug}[bot]@users.noreply.github.com"
    return {
        **base,
        "GH_TOKEN": token,
        "GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": email,
        "GIT_COMMITTER_NAME": name, "GIT_COMMITTER_EMAIL": email,
        # The empty helper removes the developer's saved sign-in for this command.
        "GIT_CONFIG_COUNT": "2",
        "GIT_CONFIG_KEY_0": "credential.helper", "GIT_CONFIG_VALUE_0": "",
        "GIT_CONFIG_KEY_1": "credential.helper", "GIT_CONFIG_VALUE_1": "!gh auth git-credential",
        "GIT_TERMINAL_PROMPT": "0",
    }


def main(args):
    if not args or (args[0] not in ("git", "gh") and args != ["--check"]):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        token, slug = sign_in()
        user_id = ask(f"/users/{slug}%5Bbot%5D", token)["id"]
    except SetupError as error:
        print(f"Not run: {error}", file=sys.stderr)
        return 1
    if args == ["--check"]:
        print(f"Signed in as {slug}[bot], for {OWNER}/{REPO} only.")
        return 0
    program = shutil.which(args[0])
    if not program:
        print(f"Not run: {args[0]} was not found.", file=sys.stderr)
        return 1
    return subprocess.run([program, *args[1:]], env=environment(token, slug, user_id, os.environ)).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
