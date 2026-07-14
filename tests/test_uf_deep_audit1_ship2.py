"""Check signed hashes, serial ownership and parsing with offline fakes.

For Kali, the expected hash must come from the signed SHA256SUMS file.
A serial connection would take the port away from esptool. Only echoed commands
change the list type. Strip a Beacon count only at the end of a row because
an SSID can contain the same text.
A stream without newlines must still have a bounded buffer.
"""
import hashlib
import os

import pytest


def test_list_kind_not_flipped_by_data_row_named_list_c():
    from uf_core.parsing import MarauderParser

    p = MarauderParser()
    p.feed(">> list -a")                      # echoed command -> route rows to APs
    assert p._list_kind == "ap"
    # a malicious AP whose NAME contains "list -c" arrives as an indexed DATA ROW; it must NOT flip
    # routing to stations (the bug misrouted this row + every subsequent row in the dump).
    kind, _rec = p.feed("[0][CH:6] list -c cafe -55")
    assert p._list_kind == "ap"               # routing unchanged
    assert kind == "ap"                       # the row itself stored as an AP, not a station


def test_list_kind_still_set_from_echoed_command():
    from uf_core.parsing import MarauderParser

    p = MarauderParser()
    p.feed("> #list -c")                      # the device's echoed command line
    assert p._list_kind == "sta"


def test_scanap_ssid_with_embedded_beacon_is_not_truncated():
    from uf_core.parsing import MarauderParser

    p = MarauderParser()
    kind, ap = p.feed("RSSI: -57 Ch: 3 BSSID: 50:ff:20:84:d6:0f ESSID: xfinity Beacon: 5 area")
    assert kind == "ap"
    assert ap.ssid == "xfinity Beacon: 5 area"   # embedded "Beacon: 5" is NOT a trailing stat


def test_scanap_trailing_beacon_stat_is_stripped():
    from uf_core.parsing import MarauderParser

    p = MarauderParser()
    kind, ap = p.feed("RSSI: -60 Ch: 1 BSSID: aa:bb:cc:dd:ee:ff ESSID: HomeNet Beacon: 42")
    assert ap.ssid == "HomeNet"               # a genuine trailing "Beacon: <n>" stat IS stripped


def test_generic_read_loop_caps_unterminated_buffer():
    from uf_core import controllers

    c = controllers.GenericSerialController(port="X")
    emitted: list = []
    c.subscribe(emitted.append)

    class FakeSer:
        def __init__(self):
            self.n = 0

        def read(self, size):
            self.n += 1
            if self.n == 1:
                return b"A" * (controllers._MAX_LINE_BYTES + 10)  # newline-less flood
            c._running = False                # end the loop on the 2nd read
            return b""

    c.ser = FakeSer()
    c._running = True
    c._read_loop()
    # the oversized partial line must have been flushed (not silently accumulated forever)
    assert any(len(line) >= controllers._MAX_LINE_BYTES for line in emitted)


def test_connect_serial_refused_while_flash_busy(monkeypatch):
    app_mod = pytest.importorskip("web.app")
    events: list = []
    monkeypatch.setattr(app_mod, "emit", lambda *a, **k: events.append(a))
    monkeypatch.setattr(app_mod, "ctrl", None)
    made = {"ctrl": False}

    class Boom:
        def __init__(self, *a, **k):
            made["ctrl"] = True

    monkeypatch.setattr(app_mod, "MarauderController", Boom)
    app_mod._flash_busy = True
    try:
        app_mod.on_connect_serial({"port": "COM7"})
    finally:
        app_mod._flash_busy = False

    assert made["ctrl"] is False              # must NOT open a session while a flash owns the port
    assert events and events[-1][0] == "status" and events[-1][1].get("connected") is False


def test_checksums_sig_enforces_gpg_signed_hash_not_resolve_time(monkeypatch, tmp_path):
    from uf_core import os_catalog as oc

    image = tmp_path / "kali.iso"
    image.write_bytes(b"the real kali image bytes")
    real_sha = hashlib.sha256(image.read_bytes()).hexdigest()

    captured: dict = {}
    monkeypatch.setattr(oc, "verify_gpg_detached", lambda *a, **k: True)  # signature VALID

    def fake_verify_sha256(p, expected, on_line, on_progress=None):
        captured["expected"] = expected
        return False                          # force an early refuse -> no device write happens

    monkeypatch.setattr(oc, "verify_sha256", fake_verify_sha256)

    sums = tmp_path / "SHA256SUMS"
    sums.write_text(f"{real_sha}  {os.path.basename(str(image))}\n")  # signed file lists the REAL hash
    r = oc.Resolved(image_id="kali", version="2026.2", image_url="https://x", image_type="iso",
                    verify_model="checksums_sig", sha256="b" * 64)  # resolve-time (attacker) value
    with pytest.raises(ValueError, match="SHA-256"):
        oc.flash_os_image(oc.get_image("kali"), r, str(image), r"\\.\PhysicalDrive9", lambda s: None,
                          checksums_path=str(sums), checksums_sig_path=str(sums) + ".gpg",
                          confirmed=True)

    assert captured["expected"] == real_sha   # bound to the SIGNED hash, not resolved.sha256 ("b"*64)
