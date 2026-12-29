"""The orders service: takes orders and counts how they went."""

from pathlib import Path

from fastapi import FastAPI


def create_app(switch_file: Path) -> FastAPI:
    app = FastAPI(title="Orders")

    @app.post("/orders", status_code=201)
    def place_order() -> None:
        raise NotImplementedError

    @app.get("/metrics")
    def numbers() -> None:
        raise NotImplementedError

    return app
