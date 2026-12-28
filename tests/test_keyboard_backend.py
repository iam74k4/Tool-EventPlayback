from __future__ import annotations

import importlib
import sys
import threading
from types import SimpleNamespace

import pytest

MODULE = "eventplayback.core.backends.keyboard_backend"
SCAN_CODES = {
    "esc": (1,), "1": (2,), "!": (2,), "+": (13,), "w": (17,), "ctrl": (29,), ",": (51,),
    "f9": (67,), "f10": (68,), "insert": (82,),
}


class FakeKeyboard:
    """Stands in for the ``keyboard`` package, which is only installed on Windows."""

    KEY_DOWN = "down"
    KEY_UP = "up"

    def __init__(self):
        self.hooks = []

    def key_to_scan_codes(self, name):
        if name not in SCAN_CODES:
            raise ValueError(f"Key {name!r} is not mapped to any known key.")
        return SCAN_CODES[name]

    def hook(self, callback, suppress=False):
        assert suppress
        self.hooks.append(callback)
        return lambda: self.hooks.remove(callback)

    def _send(self, name, kind, code=None):
        event = SimpleNamespace(
            name=name, event_type=kind, scan_code=SCAN_CODES[name][0] if code is None else code
        )
        return all(hook(event) for hook in self.hooks)

    def press(self, name, code=None):
        """Returns whether the focused application gets the key."""
        return self._send(name, self.KEY_DOWN, code)

    def release(self, name, code=None):
        return self._send(name, self.KEY_UP, code)


@pytest.fixture
def fake(monkeypatch):
    fake = FakeKeyboard()
    monkeypatch.setitem(sys.modules, "keyboard", fake)
    monkeypatch.delitem(sys.modules, MODULE, raising=False)
    yield fake
    sys.modules.pop(MODULE, None)


@pytest.fixture
def listen(fake, monkeypatch):
    """Start a listener for the given hotkeys; returns it and what has fired."""
    module = importlib.import_module(MODULE)

    class InlineThread(threading.Thread):
        def start(self):
            self.run()

    monkeypatch.setattr(module, "threading", SimpleNamespace(Thread=InlineThread))

    def start(*hotkeys):
        fired = []

        def bind(hotkey):
            # Tk's after() returns an id, so the real callbacks return a string.
            return lambda: fired.append(hotkey) or "after#1"

        listener = module.KeyboardHotkeyListener()
        listener.start({hotkey: bind(hotkey) for hotkey in hotkeys})
        return listener, fired

    return start


def test_a_hotkey_fires_and_is_withheld(fake, listen):
    _, fired = listen("f9")
    assert fake.press("f9") is False
    assert fake.release("f9") is False
    assert fired == ["f9"]


def test_other_keys_pass_through(fake, listen):
    _, fired = listen("f9")
    assert fake.press("w") is True
    assert fake.release("w") is True
    assert fired == []


def test_holding_a_hotkey_fires_it_once(fake, listen):
    _, fired = listen("f9")
    assert [fake.press("f9") for _ in range(5)] == [False] * 5
    assert fired == ["f9"]
    fake.release("f9")
    fake.press("f9")
    assert fired == ["f9", "f9"]


def test_a_hotkey_works_while_another_key_is_down(fake, listen):
    # A replay can be holding a key at the moment Escape has to stop it.
    _, fired = listen("esc")
    fake.press("w")
    assert fake.press("esc") is False
    assert fired == ["esc"]


def test_a_combination_needs_its_modifier(fake, listen):
    _, fired = listen("ctrl+f9")
    assert fake.press("f9") is True
    fake.release("f9")
    assert fake.press("ctrl") is True
    assert fake.press("f9") is False
    assert fired == ["ctrl+f9"]


def test_the_longer_combination_wins(fake, listen):
    _, fired = listen("f9", "ctrl+f9")
    fake.press("ctrl")
    fake.press("f9")
    assert fired == ["ctrl+f9"]


@pytest.mark.parametrize("hotkey, typed", [("!", "1"), ("insert", "0")])
def test_keys_sharing_a_scan_code_are_told_apart(fake, listen, hotkey, typed):
    _, fired = listen(hotkey)
    code = SCAN_CODES[hotkey][0]
    assert fake.press(typed, code) is True
    fake.release(typed, code)
    assert fake.press(hotkey) is False
    assert fired == [hotkey]


@pytest.mark.parametrize("key", ["+", ","])
def test_separators_can_be_bound(fake, listen, key):
    _, fired = listen(f"ctrl+{key}", "f9")
    fake.press("ctrl")
    assert fake.press(key) is False
    assert fired == [f"ctrl+{key}"]


def test_an_unknown_key_is_reported(fake, listen):
    with pytest.raises(RuntimeError, match="Could not register hotkeys"):
        listen("f9", "nope")
    assert fake.hooks == []


def test_stop_removes_the_hook(fake, listen):
    listener, _ = listen("f9")
    listener.stop()
    assert fake.hooks == []
    listener.stop()  # must not raise
