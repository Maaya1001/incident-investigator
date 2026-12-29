import json
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

import pytest

from shop.customers import place_order


class StandInShop(BaseHTTPRequestHandler):
    """Accepts an order for 1 and fails every other order."""

    def do_POST(self) -> None:
        order = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(201 if order == {"quantity": 1} else 500)
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:
        pass


@pytest.fixture
def url() -> Iterator[str]:
    with HTTPServer(("127.0.0.1", 0), StandInShop) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        yield f"http://127.0.0.1:{server.server_port}/orders"
        server.shutdown()


def test_a_customer_knows_whether_the_order_went_through(url: str):
    assert place_order(url, 1)
    assert not place_order(url, 2)


def test_a_customer_survives_a_shop_that_does_not_answer():
    assert not place_order("http://127.0.0.1:1/orders", 1)
