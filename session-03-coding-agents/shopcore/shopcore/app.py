"""Wires the services together. Tests and the CLI both build an App from seed data."""
from __future__ import annotations

from dataclasses import dataclass

from shopcore.config import Settings, load_settings
from shopcore.checkout import CheckoutService
from shopcore.events import Outbox
from shopcore.inventory import Inventory
from shopcore.notifications.dispatcher import Dispatcher, RecordingSender
from shopcore.orders import InMemoryOrderRepository
from shopcore.payments.gateway import FakeGateway
from shopcore.payments.service import PaymentService
from shopcore.pricing.coupons import CouponBook
from shopcore.pricing.engine import PriceEngine
from shopcore.seed import Seed, load_seed


@dataclass
class App:
    seed: Seed
    settings: Settings
    inventory: Inventory
    engine: PriceEngine
    gateway: FakeGateway
    payments: PaymentService
    outbox: Outbox
    orders: InMemoryOrderRepository
    checkout: CheckoutService
    sender: RecordingSender
    dispatcher: Dispatcher


def build_app(seed: Seed | None = None, settings: Settings | None = None) -> App:
    seed = seed or load_seed()
    settings = settings or load_settings()
    inventory = Inventory(seed.stock, settings.hold_ttl_minutes)
    engine = PriceEngine(seed.catalog, seed.promotions, CouponBook(seed.coupons), settings)
    gateway = FakeGateway()
    payments = PaymentService(gateway)
    outbox = Outbox()
    orders = InMemoryOrderRepository()
    checkout = CheckoutService(seed.catalog, inventory, engine, payments, outbox, orders, settings)
    sender = RecordingSender()
    dispatcher = Dispatcher(outbox, sender, seed.customers)
    return App(seed, settings, inventory, engine, gateway, payments, outbox, orders, checkout, sender, dispatcher)
