# User guide

![The EventPlayback window](images/window-dark.png)

## Controls

| Button | Function |
|--------|----------|
| ● Record | Start recording after the countdown |
| ■ Stop | Stop recording/playback, or cancel the countdown |
| ▶ Play | Start playback after the countdown |
| ×[number] | Loop count (0 = until stopped, shown as ∞) |
| Open / ▾ / Save | Load a macro, pick a recent one, or save |
| ⚙ | Settings |

| Shortcut | Function |
|----------|----------|
| Ctrl+O | Open a macro |
| Ctrl+S | Save the macro |
| Ctrl+, | Open settings |
| Enter | Play, while the loop field has focus |

These are ordinary shortcuts and only work while the window has focus. The
hotkeys below are global.

## Interface

The window is one screen: what is happening, the controls, and the totals.
Rows appear only when they have something to say, and the window resizes to
suit, so nothing is a permanent empty space.

```
┌──────────────────────────────────────────────────┐
│ ● Idle                       login-sequence •  ⚙ │  state · macro · settings
│ ● Record   ■ Stop   ▶ Play   ×[1]  Open ▾  Save  │  controls
│ ▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │  progress, while running
│ 40 events · 9.8s · loop 2/5                      │  totals
│ ! Accessibility permission is required.        ✕ │  messages, when there are any
└──────────────────────────────────────────────────┘
```

### States

A coloured dot carries the state, pulsing gently rather than flashing the
whole window. Recording counts events as they arrive; playback fills the bar
across each repetition; the countdown empties it as the wait runs out.

![Recording, playing and counting down](images/states.png)

| Dot | State |
|-----|-------|
| Grey | Idle |
| Amber | Counting down before recording or playback |
| Red | Recording |
| Green | Replaying |

### Messages

Messages have their own row, so they never cover up what the application is
doing. Confirmations fade after a few seconds; something you need to act on,
such as a missing permission, waits until you dismiss it.

![An error message below the controls](images/banner.png)

### Settings

![The General tab](images/settings-general.png)
![The Hotkeys tab](images/settings-hotkeys.png)

### Light and dark

`appearance_mode` can follow the system or be pinned. Colours are defined once
in `ui/theme.py` as light/dark pairs, so both modes stay in step.

![The window in the light theme](images/window-light.png)

## Hotkeys

| Key | Function |
|-----|----------|
| F9 | Start/Stop recording |
| F10 | Start/Stop playback |
| Escape | Stop |

Hotkeys are global and work while other applications have focus. Whichever keys
are bound are automatically excluded from recordings, so pressing F9 to stop
does not end up in the macro. Combinations such as `ctrl+shift+f9` are accepted.

To change one, open the settings window (⚙ or Ctrl+,), go to the Hotkeys tab,
click the binding and press the keys you want. Global hotkeys are released
while that window is open, so pressing F9 rebinds it instead of starting a
recording.

### Suppression

By default a hotkey is observed but still reaches the focused application, so
F9 also arrives wherever you were working. *Withhold hotkeys from other
applications* on the Hotkeys tab (`suppress_hotkeys` in the settings file)
swallows the key instead. The modifiers of a combination still arrive.

This requires Windows and the `keyboard` library, which is in
`EventPlayback.exe` and in `requirements.txt`. On macOS and Linux the setting is
ignored and the application says so on startup, because the library needs root
privileges there.

## Settings

Everything here can be changed in the settings window (⚙ or Ctrl+,) and takes
effect immediately; the file is written when the window closes. Editing it by
hand still works.

| Platform | Location |
|----------|----------|
| Windows | `%APPDATA%\EventPlayback\settings.json` |
| macOS | `~/Library/Application Support/EventPlayback/settings.json` |
| Linux | `$XDG_CONFIG_HOME/EventPlayback/settings.json` (default `~/.config`) |

```json
{
  "loop_count": 1,
  "loop_delay": 0.0,
  "countdown_seconds": 3,
  "always_on_top": true,
  "appearance_mode": "dark",
  "last_directory": "",
  "recent_files": [],
  "hotkeys": { "record": "f9", "play": "f10", "stop": "esc" },
  "suppress_hotkeys": false
}
```

`loop_delay` is the pause inserted between repetitions, in seconds.
`appearance_mode` is `dark`, `light` or `system`. `recent_files` is the
recently-opened list behind the ▾ button; entries that no longer exist are
dropped at startup.

Unreadable or out-of-range values fall back to the defaults, so a damaged
settings file never prevents the application from starting. Hotkeys accept
combinations such as `ctrl+shift+f9`.

## File Format

Macros are saved in JSON format. The structure is as follows:

```json
{
  "version": 1,
  "name": "Macro Name",
  "created_at": "2024-01-01T00:00:00",
  "events": [
    {
      "type": "mouse_move",
      "timestamp": 0.0,
      "x": 100,
      "y": 200
    }
  ]
}
```

`type` is one of `mouse_move`, `mouse_click`, `mouse_scroll`, `key_press` or
`key_release`, and `timestamp` is seconds since the start of the recording.
Files written by earlier versions have no `version` field and are still
accepted.

## Troubleshooting

### Hotkeys Not Working

- **macOS**: grant Accessibility and Input Monitoring permission in System
  Settings > Privacy & Security, then restart the application
- **Linux**: confirm the session is X11 (`echo $XDG_SESSION_TYPE`); Wayland is
  not supported
- Check if other applications are using the same hotkeys
- Rebind the conflicting hotkey in the settings window (⚙ > Hotkeys)

### Hotkeys Also Reach the Application Underneath

That is the default. See [Suppression](#suppression).

### Playback Timing Is Uneven

Playback asks Windows for a 1 ms timer tick while it runs, because the default
~15.6 ms tick would round a 20 ms gap up to 31 ms. If the request is refused,
the application compensates by busy-waiting through the last tick, which is
accurate but uses more CPU for the duration of the replay. Both cases are
logged at startup of the run.

### Recording Not Working Properly

- Check if mouse and keyboard inputs are being detected correctly
- Confirm the input permissions listed under [Requirements](../README.md#動作要件)
- Restart the application

### Playback Not Working Properly

- Check if the recorded macro file is in the correct format
- Check if other applications are interfering during playback
- If an error message is displayed, check the message shown in the GUI

### Coordinates Are Off on a Scaled Display

Recording and playback must run at the same display scaling. On Windows the
application declares per-monitor DPI awareness at startup to keep coordinates
consistent.
