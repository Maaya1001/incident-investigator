from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from shop.customers import QUANTITIES
from shop.orders import create_app
from shop.switch import set_new_checkout


@pytest.fixture
def switch_file(tmp_path: Path) -> Path:
    return tmp_path / "switches.json"


@pytest.fixture
def shop(switch_file: Path) -> TestClient:
    return TestClient(create_app(switch_file))


def order_once_each(shop: TestClient) -> list[int]:
    """One round of what the test customers order. Returns the answers' status codes."""
    return [shop.post("/orders", json={"quantity": quantity}).status_code for quantity in QUANTITIES]


def test_orders_succeed_with_the_switch_off(shop: TestClient, switch_file: Path):
    set_new_checkout(switch_file, False)
    assert order_once_each(shop) == [201, 201, 201, 201]


def test_an_order_says_what_it_costs(shop: TestClient):
    answer = shop.post("/orders", json={"quantity": 3}).json()
    assert answer["total_rupees"] == 360


def test_at_least_half_of_the_orders_fail_with_the_switch_on(shop: TestClient, switch_file: Path):
    set_new_checkout(switch_file, True)
    answers = order_once_each(shop)
    assert set(answers) <= {201, 500}
    assert answers.count(500) >= len(answers) / 2


def test_a_change_of_the_switch_works_without_a_restart(shop: TestClient, switch_file: Path):
    assert 500 not in order_once_each(shop)
    set_new_checkout(switch_file, True)
    assert 500 in order_once_each(shop)
    set_new_checkout(switch_file, False)
    assert 500 not in order_once_each(shop)


def test_a_missing_switch_file_means_off(shop: TestClient, switch_file: Path):
    assert not switch_file.exists()
    assert order_once_each(shop) == [201, 201, 201, 201]


@pytest.mark.parametrize(
    "damaged",
    [
        b"",
        b'{"new_checkout": tr',
        b"\xff\xfe\x00",
        b"[true]",
        b'{"new_checkout": "off"}',
        b'{"another_switch": true}',
    ],
)
def test_a_damaged_switch_file_means_off(shop: TestClient, switch_file: Path, damaged: bytes):
    switch_file.write_bytes(damaged)
    assert order_once_each(shop) == [201, 201, 201, 201]


def test_a_switch_file_that_cannot_be_opened_means_off(shop: TestClient, switch_file: Path):
    switch_file.mkdir()  # a folder in its place cannot be read as a file
    assert order_once_each(shop) == [201, 201, 201, 201]


def test_the_numbers_page_starts_at_zero(shop: TestClient):
    # Without these lines Prometheus could not tell "no failures yet" from "no numbers".
    page = shop.get("/metrics").text
    assert 'shop_orders_total{result="succeeded"} 0.0' in page
    assert 'shop_orders_total{result="failed"} 0.0' in page


def test_the_numbers_page_counts_orders_by_result(shop: TestClient, switch_file: Path):
    answers = order_once_each(shop)
    set_new_checkout(switch_file, True)
    answers += order_once_each(shop)
    page = shop.get("/metrics").text
    assert f'shop_orders_total{{result="succeeded"}} {float(answers.count(201))}' in page
    assert f'shop_orders_total{{result="failed"}} {float(answers.count(500))}' in page


def test_a_wrong_request_is_refused_and_is_not_a_failed_order(shop: TestClient):
    assert shop.post("/orders", json={"quantity": 0}).status_code == 422
    page = shop.get("/metrics").text
    assert 'shop_orders_total{result="failed"} 0.0' in page
