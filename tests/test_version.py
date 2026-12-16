"""Frozen apps lack package metadata. Their displayed version comes from
uf_core.__version__, which must match pyproject.toml."""

from __future__ import annotations

import os

import pytest

import uf_core

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_version_matches_pyproject():
    tomllib = pytest.importorskip("tomllib")  # stdlib on Python 3.11+
    with open(os.path.join(_ROOT, "pyproject.toml"), "rb") as f:
        pyproject_version = tomllib.load(f)["project"]["version"]
    assert uf_core.__version__ == pyproject_version
