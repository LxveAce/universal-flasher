"""A guessed flash size can truncate a backup. A device that never stops
sending data can keep a serial probe open indefinitely."""

import time

import uf_core.backup as backup
import uf_core.device_detect as dd


def test_backup_aborts_when_flash_id_fails(tmp_path, monkeypatch):
    """A failed size check must leave no partial backup."""
    calls = []

    def fake_run_stream(argv, on_line):
        calls.append(argv)
        return 1  # flash_id failed

    monkeypatch.setattr(backup, "_run_stream", fake_run_stream)
    lines = []
    out = backup.backup_flash("COM9", lines.append, chip="esp32", output_dir=str(tmp_path))
    assert out is None
    assert len(calls) == 1  # never reached the read_flash call
    assert any("refusing to guess" in l for l in lines)


def test_backup_aborts_when_no_size_line(tmp_path, monkeypatch):
    """A successful command can still omit the flash size."""
    def fake_run_stream(argv, on_line):
        on_line("Chip is ESP32-D0WD (revision v1.0)")  # no "Detected flash size:" line
        return 0

    monkeypatch.setattr(backup, "_run_stream", fake_run_stream)
    lines = []
    out = backup.backup_flash("COM9", lines.append, chip="esp32", output_dir=str(tmp_path))
    assert out is None
    assert any("could not read the flash size" in l for l in lines)


def test_backup_aborts_on_unrecognized_size(tmp_path, monkeypatch):
    """An unknown size must never select a smaller default."""
    def fake_run_stream(argv, on_line):
        on_line("Detected flash size: 64MB")  # not in size_map
        return 0

    monkeypatch.setattr(backup, "_run_stream", fake_run_stream)
    lines = []
    out = backup.backup_flash("COM9", lines.append, chip="esp32", output_dir=str(tmp_path))
    assert out is None
    assert any("unrecognized flash size" in l for l in lines)


def test_backup_uses_detected_size_not_default(tmp_path, monkeypatch):
    """The image and metadata must agree on the detected 16 MB size."""
    state = {"n": 0}

    def fake_run_stream(argv, on_line):
        state["n"] += 1
        if state["n"] == 1:
            on_line("Detected flash size: 16MB")
            return 0
        dest = argv[-1]  # read_flash writes to the last argv element
        with open(dest, "wb") as f:
            f.write(b"\x00" * 32)
        return 0

    monkeypatch.setattr(backup, "_run_stream", fake_run_stream)
    lines = []
    out = backup.backup_flash("COM9", lines.append, chip="esp32", output_dir=str(tmp_path))
    assert out is not None
    meta = open(out + ".meta", encoding="utf-8").read()
    assert "flash_size=0x1000000" in meta  # 16MB, the detected size — not 0x400000


def test_backup_removes_partial_dump_on_read_failure(tmp_path, monkeypatch):
    """read_flash fails AFTER esptool already wrote a partial file → the truncated .bin must be removed,
    never left to resurface in list_backups as a restorable (short) backup (which would flash a stub)."""
    state = {"n": 0}

    def fake_run_stream(argv, on_line):
        state["n"] += 1
        if state["n"] == 1:
            on_line("Detected flash size: 4MB")
            return 0
        dest = argv[-1]                       # read_flash writes a partial dump...
        with open(dest, "wb") as f:
            f.write(b"\x00" * 1024)
        return 1                              # ...then fails

    monkeypatch.setattr(backup, "_run_stream", fake_run_stream)
    lines = []
    out = backup.backup_flash("COM9", lines.append, chip="esp32", output_dir=str(tmp_path))
    assert out is None
    assert list(tmp_path.glob("*.bin")) == []   # the partial dump was cleaned up, not left behind


class _ChattyPort:
    """A fake serial port that ALWAYS has bytes waiting — simulates a device streaming continuously."""

    @property
    def in_waiting(self):
        return 4

    def read(self, n):
        return b"log "


def test_read_until_idle_has_hard_ceiling():
    """A never-idle device must not push the deadline forever — the max_total cap bounds total read time."""
    ser = _ChattyPort()
    start = time.monotonic()
    out = ser and dd._read_until_idle(ser, timeout=1.0, max_total=0.3)
    elapsed = time.monotonic() - start
    assert elapsed < 1.0          # returned near max_total (0.3s), not after the 1.0s idle window or forever
    assert isinstance(out, str)
