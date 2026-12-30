"""Reads and changes the `new_checkout` switch.

Run it to break the shop or to repair it:

    python -m shop.switch on
    python -m shop.switch off
"""

import json
import logging
import os
import sys
from pathlib import Path

log = logging.getLogger(__name__)


def switch_file_from_settings() -> Path:
    return Path(os.environ["SWITCH_FILE"])


def new_checkout_is_on(file: Path) -> bool:
    """Anything but a clear "on" means off: a bad file must never stop orders or start the new checkout."""
    try:
        switches = json.loads(file.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return False  # normal: nobody has used the switch yet
    except (OSError, ValueError, RecursionError) as error:
        log.warning("The switch file cannot be read, so new_checkout is off (%s)", type(error).__name__)
        return False
    return isinstance(switches, dict) and switches.get("new_checkout") is True


def set_new_checkout(file: Path, on: bool) -> None:
    # Written beside the real file and then swapped in, so that the shop never reads a half-written file.
    new_file = file.with_suffix(".new")
    new_file.write_text(json.dumps({"new_checkout": on}), encoding="utf-8")
    new_file.replace(file)


def main(args: list[str]) -> int:
    if args not in (["on"], ["off"]):
        print("Say on or off: python -m shop.switch on", file=sys.stderr)
        return 2
    set_new_checkout(switch_file_from_settings(), args == ["on"])
    print(f"new_checkout is {args[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
