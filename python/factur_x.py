import json
import os
import sys
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

CONTENT_TYPES = {".xml": "application/xml", ".pdf": "application/pdf"}


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in ("validate", "parse"):
        print("Usage: python3 python/factur_x.py <validate|parse> <invoice.xml|invoice.pdf>", file=sys.stderr)
        return 2

    api_key = os.environ.get("EUINVOICE_API_KEY")
    if not api_key:
        print("Set EUINVOICE_API_KEY before running this example.", file=sys.stderr)
        return 2

    operation = sys.argv[1]
    invoice_path = Path(sys.argv[2])
    content_type = CONTENT_TYPES.get(invoice_path.suffix.lower())
    if content_type is None:
        print("Choose a Factur-X .xml or .pdf file.", file=sys.stderr)
        return 2

    try:
        invoice = invoice_path.read_bytes()
    except OSError:
        print("Could not read the invoice file.", file=sys.stderr)
        return 2

    base_url = os.environ.get("EUINVOICE_API_BASE_URL", "https://euinvoiceapi.com").rstrip("/")
    try:
        request = Request(
            f"{base_url}/v1/markets/fr/invoices/{operation}",
            data=invoice,
            headers={"X-API-Key": api_key, "Content-Type": content_type},
            method="POST",
        )
        with urlopen(request, timeout=30) as response:
            if response.status != 200:
                print(f"Expected HTTP 200, got HTTP {response.status}.", file=sys.stderr)
                return 2
            result = json.load(response)
    except HTTPError as error:
        print(f"Factur-X {operation} failed with HTTP {error.code}.", file=sys.stderr)
        return 2
    except (OSError, HTTPException, ValueError):
        print(f"Could not complete Factur-X {operation} or read its JSON response.", file=sys.stderr)
        return 2

    if operation == "validate":
        if not isinstance(result, dict) or type(result.get("valid")) is not bool:
            print("Validation report is missing a boolean 'valid' field.", file=sys.stderr)
            return 2
        if not result["valid"]:
            print("Factur-X document did not pass the technical checks.", file=sys.stderr)
            return 1
        print("Factur-X document passed the technical checks.")
        return 0

    if not isinstance(result, dict) or not isinstance(result.get("invoiceNumber"), str):
        print("Parse response is missing an invoice number.", file=sys.stderr)
        return 2
    try:
        Path("factur-x-parsed.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    except OSError:
        print("Could not write factur-x-parsed.json.", file=sys.stderr)
        return 2
    print("Wrote factur-x-parsed.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
