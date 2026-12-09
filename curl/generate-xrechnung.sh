#!/usr/bin/env bash
set -euo pipefail

: "${EUINVOICE_API_KEY:?Set EUINVOICE_API_KEY before running this example.}"

base_url="${EUINVOICE_API_BASE_URL:-https://euinvoiceapi.com}"
base_url="${base_url%/}"

curl --fail-with-body --silent --show-error \
  --request POST \
  "${base_url}/v1/markets/de/invoices/generate/xrechnung?syntax=ubl" \
  --header "X-API-Key: ${EUINVOICE_API_KEY}" \
  --header 'Content-Type: application/json' \
  --data-binary @invoice.json \
  --output invoice.xml

printf 'Generated invoice.xml\n'
