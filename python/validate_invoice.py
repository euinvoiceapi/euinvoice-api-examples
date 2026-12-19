import json
import os
import sys
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

CONTENT_TYPES = {".xml": "application/xml", ".pdf": "application/pdf"}


def main() -> int:
    api_key = os.environ.get("EUINVOICE_API_KEY")
    if not api_key:
        print("Set EUINVOICE_API_KEY before running this example.", file=sys.stderr)
        return 2
    if len(sys.argv) != 2:
        print("Usage: python3 python/validate_invoice.py <invoice.xml|invoice.pdf>", file=sys.stderr)
        return 2

    invoice_path = Path(sys.argv[1])
    content_type = CONTENT_TYPES.get(invoice_path.suffix.lower())
    if content_type is None:
        print("Choose an .xml or .pdf invoice file.", file=sys.stderr)
        return 2

    try:
        invoice = invoice_path.read_bytes()
    except OSError:
        print("Could not read the invoice file.", file=sys.stderr)
        return 2

    base_url = os.environ.get("EUINVOICE_API_BASE_URL", "https://euinvoiceapi.com").rstrip("/")

    try:
        request = Request(
            f"{base_url}/v1/markets/de/invoices/validate",
            data=invoice,
            headers={"X-API-Key": api_key, "Content-Type": content_type},
            method="POST",
        )
        with urlopen(request, timeout=30) as response:
            if response.status != 200:
                print(f"Expected HTTP 200 from validation, got HTTP {response.status}.", file=sys.stderr)
                return 2
            report = json.loads(response.read())
    except HTTPError as error:
        print(f"Validation request failed with HTTP {error.code}.", file=sys.stderr)
        return 2
    except (OSError, HTTPException):
        print("Could not complete the validation request.", file=sys.stderr)
        return 2
    except (json.JSONDecodeError, UnicodeDecodeError):
        print("Validation API returned a malformed JSON report.", file=sys.stderr)
        return 2
    except ValueError:
        print("Invalid validation API URL or request configuration.", file=sys.stderr)
        return 2

    if not isinstance(report, dict) or type(report.get("valid")) is not bool:
        print("Validation API report is missing a boolean 'valid' field.", file=sys.stderr)
        return 2

    if not report["valid"]:
        print("Invoice did not pass validation.", file=sys.stderr)
        return 1

    print("Invoice passed validation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
