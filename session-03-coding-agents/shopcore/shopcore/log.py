"""Logging for shopcore. Use get_logger(__name__); never print() outside cli.py."""
from __future__ import annotations

import logging

_ROOT = "shopcore"
_configured = False


def get_logger(name: str) -> logging.Logger:
    global _configured
    if not _configured:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
        root = logging.getLogger(_ROOT)
        root.addHandler(handler)
        root.setLevel(logging.WARNING)
        _configured = True
    if not name.startswith(_ROOT):
        name = f"{_ROOT}.{name}"
    return logging.getLogger(name)


def set_level(level: int) -> None:
    logging.getLogger(_ROOT).setLevel(level)
