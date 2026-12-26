#!/usr/bin/env bash
set -euo pipefail

type="${1:-380}"
if [[ $# -gt 1 || ( "$type" != 380 && "$type" != 381 ) ]]; then
  printf 'Usage: bash curl/peppol-bis.sh [380|381]\n' >&2
  exit 2
fi
: "${EUINVOICE_API_KEY:?Set EUINVOICE_API_KEY before running this example.}"
base_url="${EUINVOICE_API_BASE_URL:-https://euinvoiceapi.com}"

curl --fail --silent --show-error --max-time 30 \
  --request POST "${base_url%/}/v1/markets/be/invoices/generate/peppol-bis/xml" \
  --header "X-API-Key: ${EUINVOICE_API_KEY}" \
  --header 'Content-Type: application/json' \
  --data-binary "@invoice-peppol-${type}.json" \
  --output "peppol-${type}.xml"

printf 'Generated peppol-%s.xml\n' "$type"
