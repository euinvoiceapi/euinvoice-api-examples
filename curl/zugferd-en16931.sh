#!/usr/bin/env bash
set -euo pipefail

: "${EUINVOICE_API_KEY:?Set EUINVOICE_API_KEY before running this example.}"

base_url="${EUINVOICE_API_BASE_URL:-https://euinvoiceapi.com}"
base_url="${base_url%/}"
invoice_url="${base_url}/v1/markets/de/invoices"
ruleset="${EUINVOICE_ZUGFERD_RULESET:-zugferd-2.6}"
case "$ruleset" in
  zugferd-2.5.2|zugferd-2.6) ;;
  *) printf 'Unsupported ruleset: %s\n' "$ruleset" >&2; exit 1 ;;
esac

output="${1:-zugferd-en16931-output}"
mkdir -p "$output"
contract="$(curl --fail --silent --show-error "${base_url}/openapi.json")"

export_example() {
  local route="$1" example="$2" name="$3"
  jq -e --arg route "$route" --arg example "$example" \
    '.paths[$route].post.requestBody.content["application/json"].examples[$example].value | objects' \
    <<< "$contract" > "${output}/${name}.json"
}

generate() {
  local route="$1" name="$2"
  curl --fail --silent --show-error \
    --request POST "${invoice_url}${route}?ruleset=${ruleset}" \
    --header "X-API-Key: ${EUINVOICE_API_KEY}" \
    --header 'Content-Type: application/json' \
    --data-binary "@${output}/${name}.json" --output "${output}/${name}.pdf"
}

export_example '/v1/markets/de/invoices/generate/zugferd/en16931' 'b2b' 'ordinary'
export_example '/v1/markets/de/invoices/generate/zugferd/en16931/advance' 'advanceInvoice' 'advance'
export_example '/v1/markets/de/invoices/generate/zugferd/en16931' 'finalAfterAdvance' 'final'

generate '/generate/zugferd/en16931' 'ordinary'
generate '/generate/zugferd/en16931/advance' 'advance'
# The final request is a separate synthetic example in which receipt has already been confirmed.
generate '/generate/zugferd/en16931' 'final'

curl --fail --silent --show-error \
  --request POST "${invoice_url}/validate?ruleset=${ruleset}" \
  --header "X-API-Key: ${EUINVOICE_API_KEY}" \
  --header 'Content-Type: application/pdf' \
  --data-binary "@${output}/final.pdf" --output "${output}/validation.json"

if ! jq -e '.valid == true' "${output}/validation.json" >/dev/null; then
  printf 'Validation did not pass; see %s/validation.json.\n' "$output" >&2
  exit 1
fi

curl --fail --silent --show-error \
  --request POST "${invoice_url}/parse/zugferd" \
  --header "X-API-Key: ${EUINVOICE_API_KEY}" \
  --header 'Content-Type: application/pdf' \
  --data-binary "@${output}/final.pdf" --output "${output}/parsed.json"

jq '{precedingInvoiceReference, grossAmount, prepaidAmount, payableAmount}' "${output}/parsed.json"
