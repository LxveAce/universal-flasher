# Contributing

You can report a bug, request a feature or submit a pull request.

## Setup

1. Fork the repository and clone your fork.
2. Create a virtual environment and install the dependencies.
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # Linux/macOS
   # .venv\Scripts\activate         # Windows
   pip install -r requirements.txt
   pip install PyQt5
   ```
3. Use `--mock` to work without hardware.
   ```bash
   python gui_qt/app.py --mock
   python tui/app.py --mock
   python web/app.py --mock
   ```

## Reporting bugs

Open a [GitHub issue](https://github.com/LxveAce/universal-flasher/issues).
Tell me what you did, which OS and Python version you used, and what happened.
Include the traceback if you have one. For hardware issues, name the board
(such as a classic ESP32 or S3).

## Pull requests

Branch from `main`. Keep each commit focused and explain the change in your pull request.
If you touch `uf_core/`, test Qt, Tk, the terminal and the web UI. Update `GUIDE.md`
when you add or change commands.

## Code style

Support Python 3.9 and later. Follow the surrounding code and use the standard library
when it covers what you need.

## Adding commands

New Marauder commands go in `uf_core/commands.py`. Add a `Command(...)` to the right category in `build()`. All four UIs pick it up automatically from there.

## Project layout

```
uf_core/           Shared library (controller, parser, commands, flasher, capture, updater)
gui_qt/            PyQt5 desktop GUI
gui/               Tkinter GUI
tui/               Textual terminal UI
web/               Flask + SocketIO browser UI
```

Put shared features in `uf_core` so all four interfaces can use them. Keep code for a single interface in its own folder.

## Security issues

Don't open a public issue for security bugs. See [SECURITY.md](SECURITY.md).

## License

Contributions are licensed under [MIT](LICENSE).
