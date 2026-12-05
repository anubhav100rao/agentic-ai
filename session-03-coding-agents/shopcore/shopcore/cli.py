"""Command line entry point: python -m shopcore <command>.

This is the only module in shopcore allowed to print().
"""
from __future__ import annotations

import argparse
from collections.abc import Sequence

from shopcore.app import App, build_app
from shopcore.errors import ShopError
from shopcore.money import Money
from shopcore.orders import OrderLine
from shopcore.pricing.models import PriceBreakdown
from shopcore.storage.db import Database, OrderLog


def _parse_items(items: list[str]) -> list[OrderLine]:
    lines = []
    for item in items:
        sku, _, qty = item.partition(":")
        lines.append(OrderLine(sku, int(qty or "1")))
    return lines


def _print_breakdown(b: PriceBreakdown) -> None:
    for line in b.lines:
        print(f"  {line.sku:<9} {line.name:<30} x{line.qty:<3} {str(line.gross):>9}  -{str(line.discount):>8}  tax {line.tax}")
    for adj in b.adjustments:
        print(f"  {adj.label:<46} -{adj.amount}")
    print(f"  {'Merchandise':<46} {b.merchandise_total}")
    print(f"  {'Shipping':<46} {b.shipping}")
    print(f"  {'Tax':<46} {b.tax_total}")
    print(f"  {'TOTAL':<46} {b.total}")


def cmd_quote(app: App, args: argparse.Namespace) -> int:
    customer = app.seed.customers[args.customer]
    breakdown = app.engine.quote(customer, _parse_items(args.item), args.coupon, args.region)
    print(f"Quote for {customer.name} ({args.region or customer.region}):")
    _print_breakdown(breakdown)
    return 0


def cmd_demo(app: App, args: argparse.Namespace) -> int:
    customer = app.seed.customers["c-001"]
    lines = [OrderLine("TEA-010", 2), OrderLine("MUG-001", 1), OrderLine("INF-050", 1)]
    order = app.checkout.place_order(customer, lines, "tok_visa", coupon_code="WELCOME10")
    print(f"Placed {order.id} for {customer.name}: status={order.status}")
    assert order.breakdown is not None
    _print_breakdown(order.breakdown)
    sent = app.dispatcher.run_once()
    print(f"Dispatched {sent} notification(s):")
    for to, subject, _ in app.sender.sent:
        print(f"  -> {to}: {subject}")
    if args.persist:
        db = Database(app.settings.db_path)
        db.migrate()
        OrderLog(db).record(order)
        print(f"Saved to {app.settings.db_path}")
    return 0


def cmd_stock(app: App, args: argparse.Namespace) -> int:
    print(f"{'SKU':<9} {'on hand':>8} {'available':>10}")
    for sku in app.inventory.skus():
        print(f"{sku:<9} {app.inventory.on_hand(sku):>8} {app.inventory.available(sku):>10}")
    return 0


def cmd_orders(app: App, args: argparse.Namespace) -> int:
    db = Database(app.settings.db_path)
    db.migrate()
    for row in OrderLog(db).list():
        print(f"{row.id}  {row.customer_id}  {row.status:<9} {str(Money(row.total_cents)):>9}  {row.created_at}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="shopcore")
    sub = parser.add_subparsers(dest="command", required=True)

    quote = sub.add_parser("quote", help="price a cart without placing an order")
    quote.add_argument("--customer", required=True)
    quote.add_argument("--item", action="append", required=True, help="SKU or SKU:QTY")
    quote.add_argument("--coupon")
    quote.add_argument("--region")
    quote.set_defaults(func=cmd_quote)

    demo = sub.add_parser("demo", help="place a sample order end to end")
    demo.add_argument("--persist", action="store_true", help="also save it to the SQLite db")
    demo.set_defaults(func=cmd_demo)

    sub.add_parser("stock", help="show stock levels").set_defaults(func=cmd_stock)
    sub.add_parser("orders", help="list orders saved with demo --persist").set_defaults(func=cmd_orders)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return int(args.func(build_app(), args))
    except ShopError as exc:
        print(f"error: {exc}")
        return 1
