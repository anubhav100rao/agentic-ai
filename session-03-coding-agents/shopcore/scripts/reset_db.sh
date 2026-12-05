#!/usr/bin/env bash
# Deletes every local SQLite database under data/ and recreates the schema.
# There is no undo. Never point SHOP_DB_PATH at a shared database when running this.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf data/*.db
python3 -c "from shopcore.storage.db import Database; Database('data/shop.db').migrate()"
echo "reset data/shop.db"
