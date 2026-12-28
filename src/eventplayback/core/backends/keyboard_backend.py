"""Hotkeys backed by the ``keyboard`` library, for suppression on Windows.

pynput observes hotkeys but cannot stop them reaching the focused application,
so pressing F9 to stop a recording also sends F9 to whatever is in front. The
``keyboard`` library installs a low-level Windows hook that can swallow the
key. That is its only advantage here, and it costs an optional dependency plus
elevated privileges on Linux, so it is used only when suppression is asked for.

Importing this module requires the ``keyboard`` package; callers are expected
to handle :class:`ImportError`.
"""

from __future__ import annotations

import logging
import re
import threading
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import keyboard

from .base import HotkeyListener

logger = logging.getLogger(__name__)

__all__ = ["KeyboardHotkeyListener"]

#: The ``+`` between two keys, as opposed to the ``+`` key in ``"ctrl++"``.
_SEPARATOR = re.compile(r"(?<=[^+])\+")


@dataclass(frozen=True)
class _Binding:
    #: Scan codes for each modifier; one of each has to be down.
    modifiers: tuple[frozenset[int], ...]
    key: str
    key_codes: frozenset[int]
    callback: Callable[[], None]

    def matches(self, event: Any, down: set[int]) -> bool:
        if event.scan_code not in self.key_codes:
            return False
        # One scan code can carry several keys: "1" and "!", or Insert and the
        # keypad's 0. The character tells them apart.
        name = event.name or ""
        if len(name) == 1 and name.lower() != self.key:
            return False
        return all(codes & down for codes in self.modifiers)


def _parse(hotkey: str, callback: Callable[[], None]) -> _Binding:
    names = [part.strip().lower() for part in _SEPARATOR.split(hotkey)]
    codes = [frozenset(keyboard.key_to_scan_codes(name)) for name in names]
    return _Binding(tuple(codes[:-1]), names[-1], codes[-1], callback)


class KeyboardHotkeyListener(HotkeyListener):
    """Global hotkeys that can be withheld from other applications.

    ``keyboard.add_hotkey`` is not used, because it differs from the pynput
    listener in ways that matter here. It lets the key through whenever the
    callback returns something true, fires again on every auto-repeat, and
    wants no other key to be down, so Escape could not stop a replay that is
    holding one.
    """

    def __init__(self, *, suppress: bool = True) -> None:
        self._suppress = suppress
        self._bindings: list[_Binding] = []
        self._down: set[int] = set()
        self._withheld: set[int] = set()
        self._unhook: Callable[[], None] | None = None

    def start(self, bindings: dict[str, Callable[[], None]]) -> None:
        self.stop()
        if not bindings:
            return
        try:
            parsed = [_parse(hotkey, callback) for hotkey, callback in bindings.items()]
            # Longest first, so ctrl+f9 is not taken for f9.
            self._bindings = sorted(parsed, key=lambda b: len(b.modifiers), reverse=True)
            self._unhook = keyboard.hook(self._on_event, suppress=self._suppress)
        except Exception as exc:
            self.stop()
            raise RuntimeError(f"Could not register hotkeys: {exc}") from exc

    def stop(self) -> None:
        # Remove only the hook this listener installed; the process may have
        # others, and ``unhook_all`` would take them down too.
        if self._unhook is not None:
            try:
                self._unhook()
            except Exception:
                logger.debug("Could not remove the keyboard hook", exc_info=True)
        self._unhook = None
        self._bindings = []
        self._down.clear()
        self._withheld.clear()

    def _on_event(self, event: Any) -> bool:
        """Handle one key event. Returns ``False`` to withhold it."""
        code = event.scan_code
        if event.event_type == keyboard.KEY_UP:
            self._down.discard(code)
            if code in self._withheld:
                self._withheld.discard(code)
                return False
            return True

        if code in self._withheld:  # auto-repeat
            return False
        self._down.add(code)
        for binding in self._bindings:
            if binding.matches(event, self._down):
                self._withheld.add(code)
                # Windows lets the key through, and in the end drops the hook,
                # when this takes too long, so do not wait for the window.
                threading.Thread(target=binding.callback, daemon=True).start()
                return False
        return True
