"""Delivers outbox events to customers. Run by `python -m shopcore dispatch` (a cron job in prod)."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Protocol

from shopcore.customers import Customer
from shopcore.events import Outbox
from shopcore.log import get_logger
from shopcore.notifications.templates import TEMPLATES

log = get_logger(__name__)


class Sender(Protocol):
    def send(self, to: str, subject: str, body: str) -> None: ...


@dataclass
class RecordingSender:
    """Keeps messages in memory. Used in tests and by the CLI."""

    sent: list[tuple[str, str, str]] = field(default_factory=list)

    def send(self, to: str, subject: str, body: str) -> None:
        self.sent.append((to, subject, body))


class Dispatcher:
    def __init__(self, outbox: Outbox, sender: Sender, customers: dict[str, Customer]) -> None:
        self.outbox = outbox
        self.sender = sender
        self.customers = customers

    def run_once(self) -> int:
        """Send every pending event that has a template. Returns messages sent."""
        sent = 0
        for entry in self.outbox.pending():
            template = TEMPLATES.get(entry.event.name)
            if template is not None:
                fields = asdict(entry.event)
                customer = self.customers.get(str(fields.get("customer_id", "")))
                if customer is None:
                    log.warning("event %s has no known customer; skipping", entry.id)
                    continue
                subject, body = template
                self.sender.send(
                    customer.email,
                    subject.format(**fields, name=customer.name),
                    body.format(**fields, name=customer.name),
                )
                sent += 1
            self.outbox.mark_dispatched(entry.id)
        return sent
