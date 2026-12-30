"""The receiver: takes alerts from Alertmanager and saves them."""

import hmac
import logging
from pathlib import Path
from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, Header, HTTPException
from psycopg.conninfo import make_conninfo
from pydantic import BaseModel

from agent.incidents import Alert, save_alerts

log = logging.getLogger(__name__)

SECRETS = Path("/run/secrets")  # where Docker Compose puts them


class Message(BaseModel):
    """What Alertmanager sends: one message can hold several alerts."""

    alerts: list[Alert]


def create_app(alert_secret: str, database: str) -> FastAPI:
    app = FastAPI(title="Receiver")
    expected = f"Bearer {alert_secret}".encode()

    def check_secret(authorization: Annotated[str, Header()] = "") -> None:
        # An ordinary == stops at the first wrong letter, so its timing would tell a stranger how much was right.
        if not hmac.compare_digest(authorization.encode(), expected):
            raise HTTPException(401, "Wrong or missing secret")

    @app.post("/webhooks/alertmanager", status_code=202, dependencies=[Depends(check_secret)])
    def receive(message: Message) -> None:
        try:
            with psycopg.connect(database) as connection:  # commits at the end, or takes everything back on an error
                save_alerts(connection, message.alerts)
        except psycopg.Error:
            log.exception("The alerts could not be saved")
            # Alertmanager sends a message again when the answer is 500 or higher.
            raise HTTPException(503, "The alerts could not be saved") from None

    return app


def read_secret(file: Path) -> str:
    secret = file.read_text(encoding="utf-8").strip()
    if not secret:  # otherwise a stranger with an empty secret would be let in
        raise ValueError(f"The secret {file.name} is empty")
    return secret


def app() -> FastAPI:
    """What the web server starts. The rest of the database's address is in the settings PGHOST, PGUSER, PGDATABASE."""
    database = make_conninfo(password=read_secret(SECRETS / "database_password"), connect_timeout=3)
    return create_app(read_secret(SECRETS / "alert_secret"), database)
