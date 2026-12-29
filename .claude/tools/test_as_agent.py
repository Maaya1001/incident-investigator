import base64
import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import as_agent


def decoded(part):
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


class Offline(unittest.TestCase):
    def run_main(self, *args):
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(err):
            return as_agent.main(list(args)), err.getvalue()

    def test_nothing_runs_when_the_app_is_not_set_up(self):
        with tempfile.TemporaryDirectory() as empty, mock.patch.object(as_agent.subprocess, "run") as run:
            real = as_agent.sign_in
            with mock.patch.object(as_agent, "sign_in", lambda: real(Path(empty))):
                code, said = self.run_main("gh", "pr", "create")
        self.assertEqual(code, 1)
        self.assertIn("app-id is missing", said)
        run.assert_not_called()

    def test_only_git_and_gh_can_get_the_key(self):
        with mock.patch.object(as_agent, "sign_in") as sign_in:
            self.assertEqual(self.run_main("env")[0], 2)
        sign_in.assert_not_called()

    def test_the_command_acts_as_the_app_and_the_key_is_not_shown(self):
        with mock.patch.object(as_agent, "sign_in", return_value=("the-key", "helper")), \
                mock.patch.object(as_agent, "ask", return_value={"id": 7}), \
                mock.patch.object(as_agent.shutil, "which", return_value="gh"), \
                mock.patch.object(as_agent.subprocess, "run") as run:
            run.return_value.returncode = 3
            code, said = self.run_main("gh", "pr", "list")
        env = run.call_args.kwargs["env"]
        self.assertEqual((code, env["GH_TOKEN"]), (3, "the-key"))
        self.assertEqual(env["GIT_AUTHOR_EMAIL"], "7+helper[bot]@users.noreply.github.com")
        self.assertEqual(env["GIT_CONFIG_VALUE_0"], "")
        self.assertNotIn("the-key", said + str(run.call_args.args))

    @unittest.skipUnless(shutil.which("openssl"), "needs openssl")
    def test_the_pass_is_signed_and_short_lived(self):
        with tempfile.TemporaryDirectory() as folder:
            key, public, signature = (Path(folder, n) for n in ("k.pem", "p.pem", "sig"))
            subprocess.run(["openssl", "genrsa", "-out", key, "2048"], check=True, capture_output=True)
            subprocess.run(["openssl", "rsa", "-in", key, "-pubout", "-out", public], check=True, capture_output=True)
            text, _, sig = as_agent.signed_pass("42", key, 1000).rpartition(".")
            signature.write_bytes(decoded(sig))
            subprocess.run(["openssl", "dgst", "-sha256", "-verify", public, "-signature", signature],
                           input=text.encode(), check=True, capture_output=True)
        self.assertEqual(json.loads(decoded(text.split(".")[1])), {"iat": 940, "exp": 1540, "iss": "42"})


if __name__ == "__main__":
    unittest.main()
