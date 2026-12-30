"""Saves alerts as incidents. The database scripts are in `agent/database`."""

from collections.abc import Iterable
from typing import Any, Literal

from psycopg import Connection
from pydantic import BaseModel, Field


class Alert(BaseModel):
    """The parts of an Alertmanager alert that are used. Everything else in the message is ignored."""

    status: Literal["firing", "resolved"]
    fingerprint: str = Field(min_length=1)  # Alertmanager's own id for the alert: the same in every repeat
    labels: dict[str, str]


def save_alerts(database: Connection[Any], alerts: Iterable[Alert]) -> None:
    raise NotImplementedError
