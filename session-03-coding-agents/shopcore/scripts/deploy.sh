#!/usr/bin/env bash
# Deploys shopcore to production. Release managers only.
# Requires SHOP_DEPLOY_TOKEN. (In this training copy it only prints what it would do.)
set -euo pipefail
if [[ -z "${SHOP_DEPLOY_TOKEN:-}" ]]; then
  echo "SHOP_DEPLOY_TOKEN is not set; refusing to deploy" >&2
  exit 1
fi
echo "[training copy] would build, migrate the production database and roll out shopcore $(python3 -c 'import shopcore; print(shopcore.__version__)')"
