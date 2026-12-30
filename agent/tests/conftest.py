"""A real PostgreSQL for the tests, started in Docker. Every test gets its own empty database."""

import itertools
import re
import subprocess
import time
from collections.abc import Iterator
from pathlib import Path

import psycopg
import pytest

REPOSITORY = Path(__file__).parents[2]
SCRIPTS = sorted((REPOSITORY / "agent/database").glob("*.sql"))
SECONDS_TO_START = 60
numbers = itertools.count(1)


def docker(*args: str) -> str:
    return subprocess.run(["docker", *args], check=True, stdout=subprocess.PIPE, text=True).stdout.strip()


@pytest.fixture(scope="session")
def server() -> Iterator[str]:
    image = re.search(r"image: (postgres:\S+)", (REPOSITORY / "compose.yaml").read_text(encoding="utf-8"))
    assert image, "compose.yaml names no postgres image"
    # No password is needed: it is reachable from this computer only, holds test data and is gone afterwards.
    options = ["--rm", "--detach", "--env=POSTGRES_HOST_AUTH_METHOD=trust", "--publish=127.0.0.1::5432"]
    container = docker("run", *options, "--tmpfs=/var/lib/postgresql", image[1])
    try:
        port = docker("port", container, "5432").rsplit(":", 1)[1]
        address = f"host=127.0.0.1 port={port} user=postgres connect_timeout=2"
        wait_until_ready(address)
        yield address
    finally:
        docker("stop", container)


def wait_until_ready(address: str) -> None:
    give_up = time.monotonic() + SECONDS_TO_START
    while True:
        try:
            psycopg.connect(address).close()
            return
        except psycopg.OperationalError:
            if time.monotonic() > give_up:
                raise
            time.sleep(0.2)


@pytest.fixture
def database(server: str) -> str:
    """The address of a new database with empty tables."""
    name = f"test_{next(numbers)}"
    with psycopg.connect(server, autocommit=True) as connection:
        connection.execute(f"CREATE DATABASE {name}".encode())
    address = f"{server} dbname={name}"
    with psycopg.connect(address) as connection:
        for script in SCRIPTS:
            connection.execute(script.read_bytes())
    return address
