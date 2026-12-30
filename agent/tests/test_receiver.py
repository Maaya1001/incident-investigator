import hmac
import json
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient

from agent.incidents import Alert, save_alerts
from agent.receiver import create_app, read_secret

SECRET = "made-up-for-the-tests"
PREPARED = json.loads((Path(__file__).parent / "alert.json").read_text(encoding="utf-8"))

type Send = Callable[..., int]


def alert(fingerprint: str = "a1", status: str = "firing", name: str = "OrdersFailing") -> dict[str, Any]:
    return PREPARED["alerts"][0] | {"fingerprint": fingerprint, "status": status, "labels": {"alertname": name}}


def sender(database: str) -> Send:
    receiver = TestClient(create_app(SECRET, database))

    def send(*alerts: dict[str, Any], header: str | None = f"Bearer {SECRET}") -> int:
        """Sends one message, as Alertmanager would. Returns the answer's status code."""
        headers = {} if header is None else {"Authorization": header}
        message = PREPARED | {"alerts": list(alerts)}
        return receiver.post("/webhooks/alertmanager", json=message, headers=headers).status_code

    return send


@pytest.fixture
def send(database: str) -> Send:
    return sender(database)


def counts(database: str) -> dict[str, int]:
    with psycopg.connect(database) as connection:
        return {
            "incidents": len(connection.execute("SELECT id FROM incidents").fetchall()),
            "jobs": len(connection.execute("SELECT id FROM jobs").fetchall()),
            "timeline": len(connection.execute("SELECT id FROM timeline_events").fetchall()),
        }


NOTHING = {"incidents": 0, "jobs": 0, "timeline": 0}


def wait_until_blocked(database: str) -> None:
    """Returns once another connection waits for a lock."""
    with psycopg.connect(database, autocommit=True) as connection:
        for _ in range(100):
            if connection.execute(
                "SELECT 1 FROM pg_stat_activity WHERE datname = current_database() AND wait_event_type = 'Lock'"
            ).fetchone():
                return
            time.sleep(0.05)
    raise AssertionError("Nothing waited")


# A valid alert


def test_an_alert_saves_an_incident_a_job_and_a_timeline_line(send: Send, database: str):
    assert send(alert("a1")) == 202
    with psycopg.connect(database) as connection:
        incidents = connection.execute("SELECT id, fingerprint, alert_name, state FROM incidents").fetchall()
        jobs = connection.execute("SELECT incident_id, step FROM jobs").fetchall()
        timeline = connection.execute("SELECT incident_id, kind, payload FROM timeline_events").fetchall()
    number = incidents[0][0]
    assert incidents == [(number, "a1", "OrdersFailing", "investigating")]
    assert jobs == [(number, "investigate")]
    assert timeline == [(number, "alert", {"alertname": "OrdersFailing"})]


@pytest.mark.parametrize("table", ["jobs", "timeline_events"])
def test_an_incident_is_never_saved_alone(send: Send, database: str, table: str):
    with psycopg.connect(database) as connection:
        connection.execute(f"ALTER TABLE {table} RENAME TO not_there".encode())  # so saving there fails
    assert send(alert()) >= 500
    with psycopg.connect(database) as connection:
        assert connection.execute("SELECT id FROM incidents").fetchall() == []


# Repeats


def test_a_repeat_adds_a_timeline_line_only(send: Send, database: str):
    assert [send(alert()), send(alert()), send(alert())] == [202, 202, 202]
    assert counts(database) == {"incidents": 1, "jobs": 1, "timeline": 3}


def test_two_copies_at_the_same_moment_open_one_incident(send: Send, database: str):
    with ThreadPoolExecutor() as threads, psycopg.connect(database) as first:
        save_alerts(first, [Alert(**alert())])  # the first copy is written but not yet committed
        second = threads.submit(send, alert())
        wait_until_blocked(database)
        first.commit()
        assert second.result() == 202
    assert counts(database) == {"incidents": 1, "jobs": 1, "timeline": 2}


def test_a_failure_after_the_incident_is_resolved_opens_a_new_one(send: Send, database: str):
    send(alert())
    with psycopg.connect(database) as connection:
        connection.execute("UPDATE incidents SET state = 'resolved'")
    assert send(alert()) == 202
    assert counts(database) == {"incidents": 2, "jobs": 2, "timeline": 2}


# Several alerts in one message


def test_each_alert_in_a_message_gets_its_own_incident(send: Send, database: str):
    assert send(alert("a1"), alert("b2", name="Another"), alert("c3", status="resolved")) == 202
    with psycopg.connect(database) as connection:
        incidents = connection.execute("SELECT fingerprint, alert_name FROM incidents ORDER BY fingerprint").fetchall()
    assert incidents == [("a1", "OrdersFailing"), ("b2", "Another")]
    assert counts(database) == {"incidents": 2, "jobs": 2, "timeline": 2}


def test_messages_with_the_same_alerts_in_another_order_do_not_block_each_other(send: Send, database: str):
    with ThreadPoolExecutor() as threads, psycopg.connect(database) as first:
        save_alerts(first, [Alert(**alert("a1"))])
        second = threads.submit(send, alert("b2"), alert("a1"))
        wait_until_blocked(database)
        save_alerts(first, [Alert(**alert("b2"))])
        first.commit()
        assert second.result() == 202
    assert counts(database) == {"incidents": 2, "jobs": 2, "timeline": 4}


# Resolved


def test_a_resolved_message_does_not_open_an_incident(send: Send, database: str):
    assert send(alert(status="resolved")) == 202
    assert counts(database) == NOTHING


# Strangers


@pytest.mark.parametrize(
    "header", [None, "", "Bearer", "Bearer ", "Bearer wrong", SECRET, f"Basic {SECRET}", f"Bearer {SECRET}x"]
)
def test_a_wrong_or_missing_secret_is_refused_and_saves_nothing(send: Send, database: str, header: str | None):
    assert send(alert(), header=header) == 401
    assert counts(database) == NOTHING


def test_the_secret_is_compared_in_constant_time(send: Send, database: str, monkeypatch: pytest.MonkeyPatch):
    # Time is too noisy to measure here. This shows that Python's constant-time comparison is what decides.
    monkeypatch.setattr(hmac, "compare_digest", lambda given, expected: False)
    assert send(alert()) == 401
    assert counts(database) == NOTHING


def test_the_secret_is_read_from_its_file(tmp_path: Path):
    file = tmp_path / "alert_secret"
    file.write_text(f"{SECRET}\n", encoding="utf-8")
    assert read_secret(file) == SECRET


@pytest.mark.parametrize("empty", ["", " \n"])
def test_the_receiver_does_not_start_with_an_empty_secret(tmp_path: Path, empty: str):
    file = tmp_path / "alert_secret"
    file.write_text(empty, encoding="utf-8")
    with pytest.raises(ValueError, match="alert_secret is empty"):
        read_secret(file)


# The database is down


def test_with_the_database_down_the_answer_is_an_error():
    # Alertmanager sends a message again when the answer is 500 or higher, and gives up on 400 to 499.
    assert sender("host=127.0.0.1 port=1 connect_timeout=2")(alert()) == 503
