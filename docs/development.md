# Development

## Architecture

```
src/eventplayback/
├── core/                    Recording and playback. No GUI, no OS input library.
│   ├── events.py            Event / EventType
│   ├── macro.py             Macro, validation and the file format
│   ├── recorder.py          Input capture
│   ├── player.py            PlaybackEngine (synchronous) + Player (threaded)
│   └── backends/
│       ├── base.py          InputSource / InputSynthesizer / HotkeyListener / Clock
│       ├── pynput_backend.py  The only module that imports pynput
│       ├── keyboard_backend.py  Optional, Windows: suppressible hotkeys
│       └── fake.py          In-memory backends and a virtual clock, for tests
├── services/                Settings, macro files, hotkey registration
├── ui/
│   ├── theme.py             Design tokens, as (light, dark) colour pairs
│   ├── state.py             State -> appearance, as a pure function
│   ├── keycapture.py        Tk key event -> hotkey string
│   ├── tooltip.py           Hover labels for the toolbar
│   ├── banner.py            The message row
│   ├── settings_dialog.py   The settings window
│   └── app.py               The customtkinter window
└── platform_support.py      Everything that has to know which OS this is
```

The input library and the clock are injected rather than constructed in place.
That is what allows the whole of `core` to be tested head-lessly on any
platform, and what keeps pynput confined to a single module.

## Tests and lint

```bash
pip install -r requirements-dev.txt
pytest        # unit tests; no display server required
ruff check .  # lint
```

The test suite exercises `core`, `services`, `ui.state`, `ui.theme` and
`ui.keycapture`, none of which import pynput or customtkinter. That is the
reason the colour palette, the state-to-appearance rules and the key
translation live outside the widget code: they are the parts worth testing,
and they can be tested without a display.

## Build

### Local Build

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --paths src --name EventPlayback main.py
```

### Automatic Build (GitHub Actions)

Every pull request runs lint and tests and builds the exe. Merging `develop`
into `main` with a merge commit tags the version, builds the exe, and publishes
it to GitHub Releases. The `version` check on that pull request shows the tag.

- The version is `X.Y.Z` and changes only for a release. It lives in
  `pyproject.toml` and `src/eventplayback/__init__.py`, which must agree.
- The tag is `v` plus that version, in sequence, pushed once and never moved.
  A fix merged into `main` from another branch is not tagged automatically:
  run `scripts/version.sh check`, then `scripts/version.sh tag`.
  The workflow stops if it is not on `main`, skips a number, or does not match.
- After a release, move the version to the next one.

For an exe without a release, run the *Build and Release* workflow from the
Actions tab and take the artifact.

`scripts/version.sh` is the same file in every repository; what differs is in
`scripts/version.conf`.
