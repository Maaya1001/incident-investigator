"""Checks the alert rule and its delivery with the real Prometheus and Alertmanager. Needs Docker."""

import json
import os
import secrets
import subprocess
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

COMPOSE_FILE = Path(__file__).with_name("compose.yaml")
SECRET = secrets.token_hex()


def compose(*args: str) -> str:
    done = subprocess.run(
        ["docker", "compose", "--file", str(COMPOSE_FILE), *args],
        check=False,
        env=os.environ | {"ALERT_SECRET": SECRET},
        capture_output=True,
        encoding="utf-8",
    )
    assert done.returncode == 0, done.stdout + done.stderr
    return done.stdout


def run_tool(service: str, tool: str, *args: str) -> None:
    compose("run", "--rm", "--no-deps", "--entrypoint", tool, service, *args)


def wait_for_messages(count: int, seconds: float) -> list[dict[str, Any]]:
    """What the stand-in receiver got: returns once there are enough messages, or when the time is up."""
    deadline = time.monotonic() + seconds
    while True:
        lines = compose("logs", "--no-log-prefix", "receiver").splitlines()
        if len(lines) >= count or time.monotonic() > deadline:
            return [json.loads(line) for line in lines]
        time.sleep(1)


@pytest.fixture(scope="module")
def failing_alert() -> Iterator[None]:
    """An alert that starts and does not end."""
    try:
        compose("up", "--detach", "--wait", "alertmanager", "receiver")
        compose(
            "exec", "alertmanager", "amtool", "--alertmanager.url=http://localhost:9093",
            "alert", "add", "alertname=OrdersFailing", "--end=2099-01-01T00:00:00Z",
        )  # fmt: skip
        yield
    finally:
        compose("down", "--volumes")


def test_prometheus_accepts_its_settings() -> None:
    run_tool("prometheus", "promtool", "check", "config", "/etc/prometheus/prometheus.yml")


def test_the_rule_passes_prometheus_own_rule_tester() -> None:
    run_tool("prometheus", "promtool", "test", "rules", "/etc/prometheus/rules.test.yml")


def test_alertmanager_accepts_its_settings() -> None:
    run_tool("alertmanager", "amtool", "check-config", "/etc/alertmanager/alertmanager.yml")


def test_the_alert_carries_the_secret(failing_alert: None) -> None:
    messages = wait_for_messages(1, seconds=20)
    assert messages, "no alert arrived"
    assert messages[0]["path"] == "/webhooks/alertmanager"
    assert messages[0]["alerts"] == ["OrdersFailing"]
    assert messages[0]["authorization"] == f"Bearer {SECRET}"


def test_the_alert_is_repeated_while_the_failure_lasts(failing_alert: None) -> None:
    messages = wait_for_messages(2, seconds=90)
    assert [message["status"] for message in messages] == ["firing", "firing"]
