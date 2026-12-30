"""The orders service: takes orders and counts how they went."""

import logging
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Counter, generate_latest
from pydantic import BaseModel, Field

from shop.switch import new_checkout_is_on, switch_file_from_settings

log = logging.getLogger(__name__)

NOTEBOOK_RUPEES = 120

# The bug, left in on purpose: the new checkout was released with only the first line of its discount table.
# Every order for more than one notebook looks for a line that is not there.
DISCOUNT_PERCENT = {1: 0}


class Order(BaseModel):
    quantity: int = Field(ge=1, le=10)


class Receipt(BaseModel):
    total_rupees: int


def old_checkout(quantity: int) -> int:
    return quantity * NOTEBOOK_RUPEES


def new_checkout(quantity: int) -> int:
    return quantity * NOTEBOOK_RUPEES * (100 - DISCOUNT_PERCENT[quantity]) // 100


def create_app(switch_file: Path) -> FastAPI:
    app = FastAPI(title="Orders")
    registry = CollectorRegistry()
    orders = Counter("shop_orders", "Orders by result", ["result"], registry=registry)
    # Naming both results now makes them show as 0 before the first order.
    succeeded, failed = orders.labels("succeeded"), orders.labels("failed")

    @app.post("/orders", status_code=201)
    def place_order(order: Order) -> Receipt:
        # Read again for every order, so that a change works without a restart.
        checkout = new_checkout if new_checkout_is_on(switch_file) else old_checkout
        try:
            total = checkout(order.quantity)
        except Exception:
            failed.inc()
            log.exception("Order failed in %s", checkout.__name__)
            raise HTTPException(500, "The order failed") from None
        succeeded.inc()
        return Receipt(total_rupees=total)

    @app.get("/metrics")
    def numbers() -> Response:
        return Response(generate_latest(registry), media_type=CONTENT_TYPE_LATEST)

    return app


def app() -> FastAPI:
    """What the web server starts."""
    return create_app(switch_file_from_settings())
