<div align="center">

<img src="assets/icon.svg" alt="LxveFlasher" width="120" />

# LxveFlasher

LxveFlasher writes firmware to ESP32 boards, Flipper Zero and ADB devices. It also makes
bootable USB drives for Kali, Tails and Arch.

[![Release](https://img.shields.io/github/v/release/LxveAce/universal-flasher?style=for-the-badge)](https://github.com/LxveAce/universal-flasher/releases)
[![Platforms](https://img.shields.io/badge/platforms-Windows%20%7C%20macOS%20%7C%20Linux-2ea44f?style=for-the-badge)](https://github.com/LxveAce/universal-flasher/releases)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue?style=for-the-badge)](https://www.python.org/)
[![License](https://img.shields.io/github/license/LxveAce/universal-flasher?style=for-the-badge)](LICENSE)
[![Stars](https://img.shields.io/github/stars/LxveAce/universal-flasher?style=for-the-badge)](https://github.com/LxveAce/universal-flasher/stargazers)

**[Download](https://github.com/LxveAce/universal-flasher/releases)** · **[Field Guide](GUIDE.md)** · **[Changelog](CHANGELOG.md)** · **[Security](SECURITY.md)** · **[Discord](https://discord.gg/lxvelabs)**

</div>

---

> ⚠️ **Authorized, lawful use only.** This is a security-research tool. Use it only on devices you own or have explicit permission to test. Provided as-is, no warranty, you assume all risk. See [DISCLAIMER.md](DISCLAIMER.md).

One cyberdeck can mean the Arduino IDE for one board, esptool for another, Raspberry Pi
Imager for SD cards, qFlipper for the Flipper and ADB commands for a hotspot. LxveFlasher puts the device and firmware
choices on one screen. Since v1.4.0 it can also write verified OS images to USB.

You can run LxveFlasher on its own. I kept the serial console and AP and station tables
from Headless Marauder GUI so you can check a board after a flash. For live control,
capture logging, lawful wardriving and an access gate, see
[Cyber Controller](https://github.com/LxveAce/cyber-controller).

<!-- STATUS-ROADMAP:START -->
## Release status

**Latest release:** v1.4.0 (see the badge above; it tracks the real tag). Beta, actively shipping. The four front-ends run on Python 3.9+, and both CI pipelines (test + build-release) are green.

### What shipped in v1.4.0

- **Software-OS flashing.** Write full, bootable operating systems to USB: Kali, Tails, and Arch. Each image is integrity-checked (SHA-256 + OpenPGP signature) before a single byte is written, reusing the same removable-only writer the SD-card path uses. Available from the Qt front end as a tab and on the CLI: `universal-flasher-qt --list-os` / `--flash-os`.
- **OS catalog.** The app checks official release feeds when connected. If you go offline, it can still use the cached catalog and images you already downloaded. A weekly CI job refreshes the bundled versions and checksums.

### Open work

ESP32 flashing has passed on source and `pip install` builds. Since v1.3.1 the standalone
builds can dispatch esptool themselves and include its data files. I haven't tested
those binaries on an ESP32 yet.

I plan to share the flash engine with Cyber Controller so one JSON file can add firmware
to both apps. As new sources arrive, I'll keep checking the web UI and download paths.
[Security](#security) covers the existing host list, redirect checks, path checks and
WebSocket tokens.
<!-- STATUS-ROADMAP:END -->

---

## What you can write

| Side | What it writes | How |
|------|----------------|-----|
| **Firmware** | ESP32 / Pi / Flipper / ADB security firmware | Profile-driven: pick a device, pick a build, flash |
| **Software (OS)** | Kali, Tails, Arch to a USB stick | Verified whole-disk image writer, removable drives only |

## Supported firmware

Each profile lists the boards it supports, the flash offsets and where to find the latest GitHub release.
Some releases combine everything in one image. Others split the bootloader, partition table and app into separate files.

### ESP32 (esptool)

| Firmware | Repo | Image type |
|----------|------|------------|
| **ESP32 Marauder** | justcallmekoko/ESP32Marauder | Multi-file |
| **GhostESP** | GhostESP-Revival/GhostESP | Merged |
| **Bruce** | pr3y/Bruce | Merged |
| **HaleHound-CYD** | JesseCHale/HaleHound-CYD | Merged |
| **Meshtastic** | meshtastic/firmware | Merged (factory) |
| **ESP32-DIV** | cifertech/ESP32-DIV | Multi-file |
| **Flock-You** | colonelpanichacks/flock-you | Merged |
| **OUI-Spy Unified Blue** | colonelpanichacks/oui-spy-unified-blue | Merged |
| **Sky-Spy (Drone RemoteID)** | colonelpanichacks/Sky-Spy | Merged |
| **ESP32 AirTag Scanner** | MatthewKuKanich/ESP32-AirTag-Scanner | Merged |
| **Chasing Your Tail NG** | ArgeliusLabs/Chasing-Your-Tail-NG | Merged |
| **MinigotchiV3** | dj1ch/minigotchi-V3 | Merged |
| **Custom / local .bin** | — | Local file |

Chip detection is automatic across the ESP32 family (ESP32, S2, S3, C3, C5, C6, H2), and each profile picks the right release asset for the chip it finds.

### Raspberry Pi (SD image writer): planned, not yet wired

The Raspberry Pi profiles exist in `uf_core/sd_backend.py`. I still need to connect them to
the user interfaces. For now, the image writer supports the verified Kali, Tails and Arch
USB images listed below.

| Firmware | Repo | Board |
|----------|------|-------|
| **Pwnagotchi** | jayofelony/pwnagotchi | Pi Zero 2W |
| **RaspyJack** | 7h30th3r0n3/Raspyjack | Pi Zero 2W |
| **Kali Linux ARM64** | kali.org | Pi 5, Pi Zero 2W |

### ADB

| Firmware | Repo | Device |
|----------|------|--------|
| **RayHunter** (IMSI-catcher detector) | EFForg/rayhunter | Orbic RC400L |

### Flipper Zero (qFlipper)

| Firmware | Repo |
|----------|------|
| **Momentum** | Next-Flip/Momentum-Firmware |
| **Unleashed** | DarkFlippers/unleashed-firmware |

LxveFlasher downloads the firmware. qFlipper installs it.

### Bring your own (plugins)

Add a firmware profile without changing the source. Save a `.json` file in
`~/.universal-flasher/plugins/` or, on Windows, `%LOCALAPPDATA%\universal-flasher\plugins\`.
The loader checks each profile against its schema and reports malformed files.

```json
{
  "id": "my-firmware",
  "label": "My Custom Firmware",
  "repo": "owner/repo",
  "flash_method": "esptool",
  "image_model": "merged",
  "supported_chips": ["esp32", "esp32s3"],
  "release_asset_pattern": ".*\\.bin$"
}
```

Each profile needs `id`, `label`, `repo`, `flash_method` and `supported_chips`. Set
`image_model` to `merged` or `multi`. The only supported `flash_method` is `esptool`.
The loader reports an error for `qflipper`, `dfu` or `uf2` because there's no plugin
support for those methods yet.

## Supported OS images

| OS | Source | Verified before write |
|----|--------|-----------------------|
| **Kali Linux** | cdimage.kali.org | SHA-256 + OpenPGP (`SHA256SUMS.gpg`) |
| **Tails** | tails.net installer feed | SHA-256 + detached OpenPGP `.sig` |
| **Arch Linux** | archlinux.org releng feed | SHA-256 + detached OpenPGP `.sig` |

The app checks the official source for the latest release. The bundled catalog works
offline. You must confirm the write, and the drive must be removable and under the
size limit.

## Choose an interface

| UI | Launch | Best for |
|----|--------|----------|
| **PyQt5** (desktop) | `python gui_qt/app.py` | Full GUI: flasher, Software-OS tab, serial console, AP/station tables |
| **Tkinter** (desktop) | `python gui/app.py` | Lightweight GUI, runs on Kali with no extra deps |
| **Textual** (terminal) | `python tui/app.py` | SSH sessions, headless Kali, no X11 |
| **Flask** (browser) | `python web/app.py` | Local access at `http://localhost:5000` |

All four interfaces use `uf_core` and share the firmware profiles. Only Qt has the Software-OS
tab and the `universal-flasher-qt --list-os` and `--flash-os` commands for Kali, Tails and Arch.

After a `pip install`, start the interface you installed with `universal-flasher-qt`,
`universal-flasher-tk`, `universal-flasher-tui` or `universal-flasher-web`.

## Flash backends

| Backend | Devices | How |
|---------|---------|-----|
| **esptool** | Every ESP32 variant | Writes firmware bins at chip-appropriate offsets, with chip auto-detection |
| **SD image writer** | OS images (Kali / Tails / Arch → USB) | Downloads the image, decompresses if needed, block-writes it to a removable drive. (Pi image profiles are scaffolded but not yet UI-wired; see above.) |
| **ADB** | RayHunter (Orbic RC400L) | ADB push + shell install, port forward, status check |
| **qFlipper** | Flipper Zero | Launches qFlipper with the downloaded firmware package |

## Before and after a flash

- Identify devices by USB VID/PID, probe serial versions at one or more baud rates and
  see what's on each port. Export the connected devices as a JSON manifest.
- Set up a blank board with a full flash or update just the app.
- Back up the entire flash with esptool `read_flash`. Each backup records the chip, port,
  time and SHA-256. You can restore it later and verify the result.
- Check the serial output for a normal boot signature or signs of failure such as
  guru-meditation errors, assertions, panics and backtraces.
- Flash boards one at a time or in parallel. A built-in cyberdeck plan assigns firmware
  to each board. Each result includes the duration and whether the flash passed.
- Cache the latest release for each profile in `~/.universal-flasher/cache/<profile>/<tag>/<asset>`
  before going offline.
- Check the persistent history for the time, version and result of each flash, or see
  what you last wrote to a port. The app prunes old entries automatically.
- Check all profiles for new releases at once. The updater caches results and limits
  requests to GitHub.
- **Suicide-build support**: flash pre-provisioned, SHA256-verified anti-forensic Marauder bundles, with a TOCTOU defense that stages verified files to a private tempdir before esptool runs. See [`suicide/docs/SAFETY.md`](suicide/docs/SAFETY.md).

Both desktop apps include the Headless Marauder GUI serial console and live AP and station
tables. For the full controller, logger and wardriving tools, see
[Cyber Controller](https://github.com/LxveAce/cyber-controller).

## Security

Downloads use HTTPS. The app accepts only known hosts, including GitHub,
`kali.download` and the OS sources above. It checks the destination before following
each redirect and caps the number of redirects.

The downloader accepts only plain filenames. Bundle extraction rejects paths outside
the destination directory. The app hashes backups and checks the SHA-256 of OS images
and suicide bundles before flashing. It stages verified firmware in a private
temporary directory before passing the files to esptool.

SD card writes require explicit confirmation. The drive must be removable and below
the size limit.

The web interface listens only on loopback. It restricts CORS to `127.0.0.1:5000`
and creates a WebSocket authentication token at startup.

Report security bugs privately through [SECURITY.md](SECURITY.md). Don't open a public issue.

## Install

```bash
git clone https://github.com/LxveAce/universal-flasher.git
cd universal-flasher
pip install -e ".[all]"
```

Or install just the UI you want:

```bash
pip install -e ".[qt]"    # PyQt5 desktop GUI
pip install -e ".[tui]"   # Textual terminal UI
pip install -e ".[web]"   # Flask browser UI
```

### System requirements

- **Python 3.9+**
- **Tkinter** (ships with Python; on Debian/Kali: `sudo apt install python3-tk`)
- **ADB** for RayHunter: `sudo apt install android-tools-adb`
- **qFlipper** for Flipper Zero: [flipperzero.one/update](https://flipperzero.one/update)

### Prebuilt binaries

You can run the builds on the [Releases](https://github.com/LxveAce/universal-flasher/releases) page without installing Python. Choose Windows x64, macOS arm64 (Apple Silicon), Linux x64 or Linux arm64. They're unsigned, so Windows SmartScreen and macOS Gatekeeper will warn on first run. That's expected for an unsigned build; allow it through if you trust the source.

To build one locally:

```bash
pip install pyinstaller
python build.py              # onedir build
python build.py --onefile    # single executable
```

## Quick start

```bash
# Full desktop GUI
python gui_qt/app.py

# Flash from the terminal (no GUI)
python tui/app.py

# Flash via browser
python web/app.py     # then open http://localhost:5000

# List / flash an OS image to USB
universal-flasher-qt --list-os
universal-flasher-qt --flash-os
```

Use the `.sh` or `.bat` launchers for `run-qt`, `run-gui`, `run-tui` or `run-web`. Pass `--mock` to try any interface without hardware.

## Learn more

| Task | Reference |
|-----------------|-------|
| Read the full walkthrough | [GUIDE.md](GUIDE.md) |
| See what changed | [CHANGELOG.md](CHANGELOG.md) |
| Report a security bug | [SECURITY.md](SECURITY.md) |
| Read the terms of use | [DISCLAIMER.md](DISCLAIMER.md) |
| Add firmware or fix a bug | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Ask a question | [Discord](https://discord.gg/lxvelabs) |

## Related projects

| Project | What it is |
|---------|------------|
| **[cyber-controller](https://github.com/LxveAce/cyber-controller)** | The full cyberdeck controller includes live device control, capture logging, lawful wardriving and an access gate. LxveFlasher runs the flashing part on its own. |
| **[headless-marauder-gui](https://github.com/LxveAce/headless-marauder-gui)** | The original controller and flasher supports Marauder only. I adapted the flasher for other devices in LxveFlasher. |

## Architecture

```
universal-flasher/
├── uf_core/                # Core library
│   ├── flasher.py          # FirmwareProfile classes + esptool/qFlipper plumbing
│   ├── sd_backend.py       # SD-card imaging for Pi devices
│   ├── adb_backend.py      # ADB install for RayHunter
│   ├── os_catalog.py       # Software-OS catalog (Kali/Tails/Arch) + verify
│   ├── device_detect.py    # USB VID/PID identification, version probe
│   ├── batch.py            # Batch flash (sequential/parallel) + deck plan
│   ├── backup.py           # Firmware backup/restore (esptool read_flash)
│   ├── health.py           # Post-flash boot verification
│   ├── cache.py            # Offline firmware cache
│   ├── history.py          # Persistent flash log
│   ├── update_checker.py   # Cross-profile update checker
│   ├── plugins.py          # Community firmware plugin system
│   ├── controller.py       # Marauder serial controller (console)
│   ├── controllers.py      # HaleHound / Meshtastic / GhostESP / Bruce consoles
│   ├── commands.py         # Serial command catalog
│   ├── parsing.py          # AP/station table parser
│   └── capture.py          # Serial capture logger
├── gui_qt/                 # PyQt5 desktop GUI (+ Software-OS tab)
├── gui/                    # Tkinter desktop GUI
├── tui/                    # Textual terminal UI
├── web/                    # Flask browser UI
├── suicide/                # Suicide-Marauder provisioner + firmware sources
├── build.py                # PyInstaller build script
└── pyproject.toml          # Package metadata + dependencies
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) to file an issue or send a pull request.
Branch from `main` and use `--mock` to work without hardware. If you change `uf_core/`,
test all four interfaces.

CI runs the hardware-free suite in `tests/` on each push to `main`. It covers flash offsets,
security checks, the SD, ADB and OS backends, and imports on headless systems.
To run it locally, use these commands.

```bash
pip install -e ".[test]"
pytest
```

## Credits

All firmware is downloaded straight from its upstream repositories (linked in the tables above) and written unmodified. Nothing is vendored or rebuilt here.

Thanks to Fredrik Ahlberg, Angus Gratton and Espressif Systems for
[esptool](https://github.com/espressif/esptool) (GPL-2.0-or-later).
On Flipper Zero, [qFlipper](https://flipperzero.one/update) from Flipper Devices
(GPL-3.0) handles the installation.

I started with [Headless Marauder GUI](https://github.com/LxveAce/headless-marauder-gui)
(MIT). The pinned Suicide-Marauder bundle comes from my earlier
[Suicide Marauder](https://github.com/LxveAce/Suicide-Marauder) project.
Its README lists MIT. The repository has no separate LICENSE file.
LxveFlasher checks its SHA-256 before flashing. Thanks to Just Call Me Koko
for ESP32Marauder and to me-no-dev for ESPAsyncWebServer (LGPL-3.0).
The [bundled licensing notes](suicide/docs/LICENSING.md) cover the firmware libraries.

### Firmware authors

Thanks to the authors who maintain the releases listed in the profile tables.
Each project sets its own terms. These are the licenses listed by the upstream
projects, separate from LxveFlasher's license.

| Project | Author or project team | License |
|---|---|---|
| ESP32Marauder | justcallmekoko | MIT |
| GhostESP | GhostESP-Revival | GPL-3.0 |
| Bruce | BruceDevices, formerly listed as pr3y/Bruce | AGPL-3.0 |
| HaleHound-CYD | Jesse C. Hale | [HaleHound-CYD proprietary license](https://github.com/JesseCHale/HaleHound-CYD/blob/main/LICENSE) |
| Meshtastic firmware | Meshtastic | GPL-3.0 |
| ESP32-DIV | cifertech | MIT |
| Flock-You, OUI-Spy Unified Blue and Sky-Spy | colonelpanichacks | MIT |
| ESP32 AirTag Scanner | MatthewKuKanich | No license found in the repository root |
| Chasing Your Tail NG | ArgeliusLabs | MIT |
| MinigotchiV3 | dj1ch, as listed in the profile | Could not verify the upstream license |
| Pwnagotchi | jayofelony | GPL-3.0 |
| RaspyJack | 7h30th3r0n3 | MIT |
| RayHunter | Electronic Frontier Foundation | GPL-3.0 |
| Momentum | Next-Flip | GPL-3.0 |
| Unleashed | DarkFlippers | GPL-3.0 |

The OS catalog uses releases from the Kali Linux, Tails and Arch Linux projects.
Their images contain packages with individual licenses.

### App and packaging libraries

| Project | Author or project team | License |
|---|---|---|
| pySerial | Chris Liechti | BSD |
| Requests | Kenneth Reitz and contributors | Apache-2.0 |
| psutil | Giampaolo Rodola | BSD-3-Clause |
| PyQt5 | Riverbank Computing | GPL-3.0 |
| Textual | Will McGugan and contributors | MIT |
| Flask | Pallets | BSD-3-Clause |
| Flask-SocketIO | Miguel Grinberg | MIT |
| Socket.IO browser client | Guillermo Rauch and Socket.IO contributors | MIT |
| NVS partition generator | Espressif Systems | Apache-2.0 |
| pytest | Holger Krekel and contributors | MIT |
| setuptools | Python Packaging Authority | MIT |
| PyInstaller | PyInstaller contributors | GPL-2.0-or-later with the PyInstaller exception |

## Legal

LxveFlasher writes official, unmodified firmware and OS images to hardware. It doesn't add, enable, or modify any offensive capability, and it doesn't verify firmware *signatures*, so always check what you're flashing. You're solely responsible for complying with the laws that apply to you and to the firmware you install. See [DISCLAIMER.md](DISCLAIMER.md) and, for anti-forensic suicide builds, [`suicide/docs/SAFETY.md`](suicide/docs/SAFETY.md).

**For authorized security testing, research, and education only.**

## License

MIT. See [LICENSE](LICENSE).

## Connect

**Discord:** [discord.gg/lxvelabs](https://discord.gg/lxvelabs) · **GitHub:** [@LxveAce](https://github.com/LxveAce) · **Email:** LxveLabs@proton.me (business) · lxveace@proton.me (direct) · **Sites:** [lxvelabs.com](https://lxvelabs.com) · [esp32marauder.com](https://esp32marauder.com)

---

Built by LxveAce · a LxveLabs project
