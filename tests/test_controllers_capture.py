"""A disconnected controller emits an echo and an error without a serial port.
Those lines must still reach subscribers when the 500-line buffer is full."""

from __future__ import annotations

from uf_core.controllers import GenericSerialController


def test_capture_returns_emitted_lines_on_fresh_controller():
    c = GenericSerialController(port=None)
    out = c.send_and_capture("status", wait_ms=0)
    assert ">> status" in out
    assert any("not connected" in line for line in out)


def test_capture_survives_full_ring_buffer():
    """A full ring buffer can hide new output if capture only checks its length."""
    c = GenericSerialController(port=None)
    for i in range(500):  # saturate the ring buffer to its cap
        c._emit(f"boot line {i}")
    assert len(c._buffer) == 500
    out = c.send_and_capture("status", wait_ms=0)
    assert ">> status" in out
    assert any("not connected" in line for line in out)


def test_capture_only_sees_its_own_window():
    """Exclude lines received before the call."""
    c = GenericSerialController(port=None)
    c._emit("earlier noise")
    out = c.send_and_capture("version", wait_ms=0)
    assert "earlier noise" not in out
    assert ">> version" in out


def test_unsubscribe_removes_temporary_collector():
    """A completed capture must release its subscriber."""
    c = GenericSerialController(port=None)
    before = len(c._subs)
    c.send_and_capture("status", wait_ms=0)
    assert len(c._subs) == before
