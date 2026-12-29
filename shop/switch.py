"""Reads and changes the `new_checkout` switch. Run it to break the shop (`on`) or repair it (`off`)."""

from pathlib import Path


def new_checkout_is_on(file: Path) -> bool:
    raise NotImplementedError


def set_new_checkout(file: Path, on: bool) -> None:
    raise NotImplementedError


def main(args: list[str]) -> int:
    raise NotImplementedError
