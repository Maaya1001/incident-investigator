from pathlib import Path

import pytest

from shop.switch import main, new_checkout_is_on


@pytest.fixture
def switch_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    file = tmp_path / "switches.json"
    monkeypatch.setenv("SWITCH_FILE", str(file))
    return file


def test_the_command_turns_the_switch_on_and_off(switch_file: Path):
    assert main(["on"]) == 0
    assert new_checkout_is_on(switch_file)
    assert main(["off"]) == 0
    assert not new_checkout_is_on(switch_file)


def test_a_wrong_word_changes_nothing(switch_file: Path):
    main(["on"])
    assert main(["of"]) == 2
    assert new_checkout_is_on(switch_file)


def test_the_change_leaves_no_other_file_behind(switch_file: Path):
    main(["on"])
    assert list(switch_file.parent.iterdir()) == [switch_file]
