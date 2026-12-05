"""python -m pantry <command>. The only module allowed to print()."""
from __future__ import annotations

import argparse
from collections.abc import Sequence

from pantry.report import format_item, stock_value
from pantry.store import UnknownItem, find, load_items


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pantry")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="list every item")
    show = sub.add_parser("show", help="show one item")
    show.add_argument("sku")
    sub.add_parser("value", help="total value of stock on hand")
    args = parser.parse_args(argv)

    items = load_items()
    if args.command == "list":
        for item in items:
            print(format_item(item))
    elif args.command == "show":
        try:
            print(format_item(find(items, args.sku)))
        except UnknownItem:
            print(f"unknown sku {args.sku}")
            return 1
    elif args.command == "value":
        print(f"{stock_value(items):.2f}")
    return 0
