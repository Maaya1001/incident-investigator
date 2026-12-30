"""Saves alerts as incidents. The database scripts are in `agent/database`."""

from collections.abc import Iterable
from typing import Any, Literal

from psycopg import Connection
from psycopg.types.json import Jsonb
from pydantic import BaseModel, Field


class Alert(BaseModel):
    """The parts of an Alertmanager alert that are used. Everything else in the message is ignored."""

    status: Literal["firing", "resolved"]
    fingerprint: str = Field(min_length=1)  # Alertmanager's own id for the alert: the same in every repeat
    labels: dict[str, str]


def save_alerts(database: Connection[Any], alerts: Iterable[Alert]) -> None:
    """Opens an incident for each new alert and notes each repeat. The caller commits, so all is saved or nothing."""
    firing = [alert for alert in alerts if alert.status == "firing"]
    # Always in the same order: two messages that each hold what the other waits for would block each other.
    for alert in sorted(firing, key=lambda alert: alert.fingerprint):
        save_alert(database, alert)


def save_alert(database: Connection[Any], alert: Alert) -> None:
    # If another copy is being saved at this moment, this waits for it, then does nothing and returns no row.
    opened = database.execute(
        """
        INSERT INTO incidents (fingerprint, alert_name, state) VALUES (%s, %s, 'investigating')
        ON CONFLICT (fingerprint) WHERE state <> 'resolved' DO NOTHING
        RETURNING id
        """,
        [alert.fingerprint, alert.labels.get("alertname", "")],
    ).fetchone()
    if opened:
        database.execute("INSERT INTO jobs (incident_id, step) VALUES (%s, 'investigate')", opened)
    database.execute(
        """
        INSERT INTO timeline_events (incident_id, kind, payload)
        SELECT id, 'alert', %s FROM incidents WHERE fingerprint = %s AND state <> 'resolved'
        """,
        [Jsonb(alert.labels), alert.fingerprint],
    )
