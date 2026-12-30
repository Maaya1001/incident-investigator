"""The receiver: takes alerts from Alertmanager and saves them."""

from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel

from agent.incidents import Alert


class Message(BaseModel):
    """What Alertmanager sends: one message can hold several alerts."""

    alerts: list[Alert]


def create_app(alert_secret: str, database: str) -> FastAPI:
    app = FastAPI(title="Receiver")

    @app.post("/webhooks/alertmanager", status_code=202)
    def receive(message: Message) -> None:
        raise NotImplementedError

    return app


def read_secret(file: Path) -> str:
    raise NotImplementedError
