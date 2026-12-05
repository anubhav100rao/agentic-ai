"""SQLite persistence for the CLI. The only module allowed to import sqlite3."""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from shopcore.orders import Order

MIGRATIONS = Path(__file__).resolve().parent / "migrations"


@dataclass(frozen=True)
class OrderRow:
    id: str
    customer_id: str
    status: str
    total_cents: int
    created_at: str


class Database:
    def __init__(self, path: str | Path) -> None:
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row

    def migrate(self) -> list[str]:
        """Apply migrations/*.sql in name order, once each. Returns names applied now."""
        self.conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY)")
        done = {r["name"] for r in self.conn.execute("SELECT name FROM schema_migrations")}
        applied = []
        for script in sorted(MIGRATIONS.glob("*.sql")):
            if script.name in done:
                continue
            self.conn.executescript(script.read_text(encoding="utf-8"))
            self.conn.execute("INSERT INTO schema_migrations (name) VALUES (?)", (script.name,))
            applied.append(script.name)
        self.conn.commit()
        return applied

    def close(self) -> None:
        self.conn.close()


class OrderLog:
    def __init__(self, db: Database) -> None:
        self.db = db

    def record(self, order: Order) -> None:
        total_cents = order.breakdown.total.cents if order.breakdown else 0
        self.db.conn.execute(
            "INSERT OR REPLACE INTO orders (id, customer_id, status, total_cents, created_at) VALUES (?, ?, ?, ?, ?)",
            (order.id, order.customer_id, order.status.value, total_cents, order.created_at.isoformat()),
        )
        self.db.conn.commit()

    def list(self) -> list[OrderRow]:
        rows = self.db.conn.execute("SELECT * FROM orders ORDER BY created_at, id").fetchall()
        return [OrderRow(r["id"], r["customer_id"], r["status"], r["total_cents"], r["created_at"]) for r in rows]
