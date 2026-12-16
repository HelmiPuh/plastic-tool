# Plastic Tool

Control your Android phone from your PC.

## What is it

A simple program that mirrors your Android phone screen on your PC and lets you control the phone with keyboard and mouse.

**It runs on the PC, NOT on the phone. There is no app to install on the phone.**

## Features

- Live screen mirror over USB (ADB)
- Up to 1920 px, 60 fps, H.264 video
- Control with keyboard and mouse
- Your own binds: taps, sticks, camera, left and right mouse buttons
- Binds are saved automatically
- Phone panel: screen on/off, volume, mute, hold power, reboot, shutdown

## Requirements

| | |
|---|---|
| **PC** | Windows 10 or 11 |
| **Phone** | Android with USB debugging |
| **Cable** | USB data cable |
| **Internet** | Needed on the first launch |

**Not supported:**
- Running the program on Android
- macOS / Linux (`run.bat` is Windows-only)

## How to run

1. On the phone enable USB debugging: **Settings > About phone**, tap **Build number** 7 times, then **Settings > Developer options > USB debugging**. (Menus differ between phones.)
2. Plug the phone into the PC and tap **Allow** on the phone.
3. Double-click `run.bat`.
   The first start downloads Python, adb, scrcpy-server and packages by itself. It can take a few minutes.
4. Click the **Stream** button. The dot next to it turns green when the picture is live.

## Controls (binds)

Buttons on the right panel:

| Bind | What it does |
|---|---|
| **Tap** | Press a key = touch the spot |
| **Stick** | 4 keys move a virtual stick (default W A S D) |
| **Stick 2** | Second stick, you pick 4 keys |
| **Cam** | Mouse-look. Default key F1 grabs / releases the mouse |
| **LMB / RMB** | Mouse buttons as touches |

**Add a bind:**

1. Click its button on the right.
2. Click the spot on the video.
3. Press the key(s) you want.

Right-click cancels placing.

**Delete a bind:** select it in the BINDS list, then press the **Delete** button.

Everything is saved to `b.json` automatically.

## Phone panel

Click the small arrow on the right edge to open it:

- Display On / Display Off
- Vol + / Vol -
- Mute
- Hold Power
- Reboot / Shutdown (both ask for confirmation)

## Troubleshooting

| Message | What to do |
|---|---|
| `no device` | Check the cable, turn USB debugging on, replug the phone. |
| `unauthorized` | Tap **Allow** on the phone screen. |
| `server exited` / `no connection` | Replug the cable and press **Stream** again. |
| Still broken? | Delete the `venv` folder and run `run.bat` again. |

Logs are in `log.txt` and `srv.log`. They may contain your device serial number, so do not post them publicly.

## Files

| File | Purpose |
|---|---|
| `mirror.py` | The program |
| `run.bat` | Installer + launcher |
| `b.json` | Your binds (created automatically) |
| `log.txt` | Debug log (created automatically) |

## Credits

- Streaming: [scrcpy](https://github.com/Genymobile/scrcpy) by Genymobile (Apache License 2.0)
- Built with PySide6, PyAV and NumPy

## License

&copy; 2026 Helmi (HelmiPuh). All rights reserved.

No use, copying, modification or distribution without written permission from the author.

(This was posted just for fun to tease one person :3)
