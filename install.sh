#!/usr/bin/env bash
#
# The updater needs this checkout to stay in place after installation.
#
set -euo pipefail

APP="headless-marauder"
NAME="Headless Marauder"
HERE="$(cd "$(dirname "$0")" && pwd)"

echo "[*] Installing $NAME from: $HERE"

if command -v apt-get >/dev/null 2>&1; then
  echo "[*] apt: python3-venv python3-tk python3-pyqt5 (sudo)"
  sudo apt-get update -y || true
  sudo apt-get install -y python3-venv python3-tk python3-pyqt5 || true
fi

# Expose Tk and PyQt5 from the system package manager to the virtual environment.
if [ ! -d "$HERE/.venv" ]; then
  echo "[*] creating venv"
  python3 -m venv --system-site-packages "$HERE/.venv"
fi
"$HERE/.venv/bin/pip" install -q --upgrade pip || true
"$HERE/.venv/bin/pip" install -q -r "$HERE/requirements.txt"

if ! "$HERE/.venv/bin/python" -c "import PyQt5" 2>/dev/null; then
  echo "[*] PyQt5 not present — pip installing into venv"
  "$HERE/.venv/bin/pip" install -q PyQt5 || \
    echo "[!] PyQt5 install failed — the Qt GUI won't run, but the TUI/Tkinter apps still will."
fi

mkdir -p "$HOME/.local/bin"
cat > "$HOME/.local/bin/$APP" <<EOF
#!/usr/bin/env bash
cd "$HERE"
exec "$HERE/.venv/bin/python" "$HERE/gui_qt/app.py" "\$@"
EOF
cat > "$HOME/.local/bin/${APP}-tui" <<EOF
#!/usr/bin/env bash
cd "$HERE"
exec "$HERE/.venv/bin/python" "$HERE/tui/app.py" "\$@"
EOF
cat > "$HOME/.local/bin/${APP}-web" <<EOF
#!/usr/bin/env bash
cd "$HERE"
exec "$HERE/.venv/bin/python" "$HERE/web/app.py" "\$@"
EOF
chmod +x "$HOME/.local/bin/$APP" "$HOME/.local/bin/${APP}-tui" "$HOME/.local/bin/${APP}-web"

mkdir -p "$HOME/.local/share/icons" "$HOME/.local/share/applications"
cp "$HERE/assets/icon.svg" "$HOME/.local/share/icons/$APP.svg" 2>/dev/null || true
cat > "$HOME/.local/share/applications/$APP.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=$NAME
Comment=Control and flash a headless ESP32 Marauder
Exec=$HOME/.local/bin/$APP
Icon=$HOME/.local/share/icons/$APP.svg
Terminal=false
Categories=Network;Security;Utility;
Keywords=marauder;esp32;wifi;bluetooth;security;
EOF
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true

echo
echo "[✓] Installed $NAME"
echo "    • App menu:  search for \"$NAME\""
echo "    • Terminal:  $APP        (Qt GUI)"
echo "                 ${APP}-tui  (terminal UI)"
echo "                 ${APP}-web  (browser UI at localhost:5000)"
echo "    • Update:    in-app  Help → Check for Updates"
if ! printf '%s' "$PATH" | grep -q "$HOME/.local/bin"; then
  echo
  echo "[!] ~/.local/bin isn't in your PATH. Add to ~/.bashrc then re-open the terminal:"
  echo '    export PATH="$HOME/.local/bin:$PATH"'
fi
