"""Customers and loyalty tiers."""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Tier(StrEnum):
    STANDARD = "standard"
    SILVER = "silver"
    GOLD = "gold"


@dataclass(frozen=True)
class Customer:
    id: str
    email: str
    name: str
    region: str
    tier: Tier = Tier.STANDARD
