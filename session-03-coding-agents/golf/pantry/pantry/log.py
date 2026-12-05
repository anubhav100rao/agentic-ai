"""Project logger. Every module logs through get_logger(__name__)."""
from __future__ import annotations

import logging

_configured = False


def get_logger(name: str) -> logging.Logger:
    global _configured
    if not _configured:
        logging.basicConfig(format="%(levelname)s %(name)s: %(message)s", level=logging.WARNING)
        _configured = True
    return logging.getLogger(name)
