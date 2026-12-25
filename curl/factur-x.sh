#!/usr/bin/env bash
set -euo pipefail

: "${EUINVOICE_API_KEY:?Set EUINVOICE_API_KEY before running this example.}"
command -v jq >/dev/null || { printf 'Install jq to check the validation report.\n' >&2; exit 2; }

base_url="${EUINVOICE_API_BASE_URL:-https://euinvoiceapi.com}"
invoice_url="${base_url%/}/v1/markets/fr/invoices"
fixture="$(dirname -- "${BASH_SOURCE[0]}")/../invoice-factur-x.json"
output="${1:-factur-x-output}"
mkdir -p "$output"

post() {
  curl --fail --silent --show-error --max-time 30 --request POST "${invoice_url}${1}" \
    --header "X-API-Key: ${EUINVOICE_API_KEY}" --header "Content-Type: ${2}" \
    --data-binary "@${3}" --output "$4"
}

post '/generate/factur-x/xml?profile=EN16931' 'application/json' "$fixture" "$output/factur-x.xml"
post '/generate/factur-x/pdf' 'application/json' "$fixture" "$output/factur-x.pdf"
post '/validate' 'application/xml' "$output/factur-x.xml" "$output/validation.json"

if ! jq -e '.valid == true' "$output/validation.json" >/dev/null; then
  printf 'No passing technical validation result; see %s/validation.json.\n' "$output" >&2
  exit 1
fi

post '/parse' 'application/pdf' "$output/factur-x.pdf" "$output/parsed.json"
printf 'Wrote Factur-X XML, PDF, validation report, and parsed fields to %s.\n' "$output"
