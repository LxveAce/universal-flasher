"""WebSocket clients must authenticate before reaching a command handler.
A missing or incorrect token must leave the socket disconnected."""

import pytest

webapp = pytest.importorskip("web.app")
pytest.importorskip("flask_socketio")


def _client(auth=None, **kw):
    return webapp.socketio.test_client(webapp.app, auth=auth, **kw)


def test_correct_token_connects_and_is_tracked():
    c = _client(auth={"token": webapp._AUTH_TOKEN})
    try:
        assert c.is_connected()
    finally:
        c.disconnect()


def test_wrong_token_is_refused():
    c = _client(auth={"token": "not-the-real-token"})
    assert not c.is_connected()


def test_missing_token_is_refused():
    assert not _client(auth=None).is_connected()      # no auth payload at all
    assert not _client(auth={}).is_connected()         # auth payload with no token
    assert not _client(auth={"token": ""}).is_connected()  # empty token


def test_token_via_query_string_also_connects():
    # The gate falls back to the `token` query arg when the connect auth payload has none.
    c = _client(query_string=f"token={webapp._AUTH_TOKEN}")
    try:
        assert c.is_connected()
    finally:
        c.disconnect()


def test_unauthenticated_client_cannot_reach_a_privileged_handler():
    # A rejected client has no transport to a command handler.
    c = _client(auth={"token": "wrong"})
    assert not c.is_connected()
    with pytest.raises(RuntimeError, match="not connected"):
        c.emit("flash_run", {"port": "COM1", "profile": "marauder"})
