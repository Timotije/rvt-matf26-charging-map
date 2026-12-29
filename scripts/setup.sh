#!/usr/bin/env bash
# Postavlja i pokreće celu aplikaciju jednim potezom (macOS / Linux):
# MiniStack -> npm install -> deploy -> prva sinhronizacija -> upload stranice.
# Prvo napravite .env sa svojim OCM ključem: cp .env.example .env
set -euo pipefail

cd "$(dirname "$0")/.."

if ! docker compose version >/dev/null 2>&1; then
  echo "Docker sa Compose v2 nije dostupan. Pokrenite Docker i pokušajte ponovo." >&2
  exit 1
fi

if [ ! -f .env ]; then
  echo "Nema .env fajla. Napravite ga: cp .env.example .env  (pa upišite svoj OCM_API_KEY)" >&2
  exit 1
fi
if grep -q "your-key-here" .env; then
  echo ".env još sadrži your-key-here. Upišite pravi OCM API ključ (vidite README)." >&2
  exit 1
fi

echo "==> MiniStack + StackDeck (docker compose up -d)"
docker compose up -d

echo "==> npm install"
./bin/npm install

echo "==> deploy (tabela, Lambde, API, bucket)"
./bin/npm run deploy

echo "==> prva sinhronizacija sa Open Charge Map-om (kasnije je radi schedule na 5 min)"
./bin/npm run invoke -- syncChargers

echo "==> upload stranice u S3 bucket"
./bin/npm run upload

API="$(./bin/npm run url | awk '/^GET / { print $2; exit }' | sed 's#/chargers$##')"
echo
echo "Gotovo. Stranicu otvorite u Chrome-u ili Firefox-u:"
echo "http://rvt-matf26-charging-map-web-local.s3-website.localhost:4566/index.html?api=${API}"
echo "StackDeck (konzola): http://localhost:4577"
