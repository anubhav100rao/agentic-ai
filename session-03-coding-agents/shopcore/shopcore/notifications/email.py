"""Order confirmation emails.

Called by checkout right after an order is paid, so the customer gets their receipt
immediately.
"""
from __future__ import annotations

import smtplib
from email.message import EmailMessage

from shopcore.log import get_logger

log = get_logger(__name__)

SMTP_HOST = "localhost"
SMTP_PORT = 2525


def send_order_email(to: str, order_id: str, total_display: str) -> None:
    msg = EmailMessage()
    msg["From"] = "orders@example.com"
    msg["To"] = to
    msg["Subject"] = f"Your order {order_id}"
    msg.set_content(f"Thanks for your order {order_id}. Total charged: {total_display}.")
    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=5) as smtp:
            smtp.send_message(msg)
    except OSError as exc:
        log.error("could not send email for %s: %s", order_id, exc)
