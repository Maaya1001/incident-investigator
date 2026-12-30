"""Test customers that keep ordering, so that there is always something to watch."""

import itertools
import json
import os
import time
from http.client import HTTPException
from urllib.request import Request, urlopen

QUANTITIES = (1, 2, 3, 4)
SECONDS_BETWEEN_ORDERS = 0.5
ORDERS_PER_REPORT = 10


def place_order(url: str, quantity: int) -> bool:
    """True when the order went through. A shop that is down is a failed order, not a reason to stop."""
    body = json.dumps({"quantity": quantity}).encode()
    try:
        with urlopen(Request(url, body, {"Content-Type": "application/json"}), timeout=5):
            return True
    except (OSError, HTTPException):  # an answer such as 500 is an OSError here too
        return False


def main() -> None:
    url = os.environ["ORDERS_URL"]
    quantities = itertools.cycle(QUANTITIES)
    while True:
        succeeded = 0
        for quantity in itertools.islice(quantities, ORDERS_PER_REPORT):
            succeeded += place_order(url, quantity)
            time.sleep(SECONDS_BETWEEN_ORDERS)
        print(
            f"Last {ORDERS_PER_REPORT} orders: {succeeded} succeeded, {ORDERS_PER_REPORT - succeeded} failed",
            flush=True,
        )


if __name__ == "__main__":
    main()
