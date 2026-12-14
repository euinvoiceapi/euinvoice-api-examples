import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

CONTENT_TYPES = {".xml": "application/xml", ".pdf": "application/pdf"}


def main() -> None:
    api_key = os.environ.get("EUINVOICE_API_KEY")
    if not api_key:
        raise RuntimeError("Set EUINVOICE_API_KEY before running this example.")
    if len(sys.argv) != 2:
        raise RuntimeError("Usage: python3 python/validate_invoice.py <invoice.xml|invoice.pdf>")

    invoice_path = Path(sys.argv[1])
    content_type = CONTENT_TYPES.get(invoice_path.suffix.lower())
    if content_type is None:
        raise RuntimeError("Choose an .xml or .pdf invoice file.")

    base_url = os.environ.get("EUINVOICE_API_BASE_URL", "https://euinvoiceapi.com").rstrip("/")
    request = Request(
        f"{base_url}/v1/markets/de/invoices/validate",
        data=invoice_path.read_bytes(),
        headers={
            "X-API-Key": api_key,
            "Content-Type": content_type,
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=30) as response:
            report = response.read().decode("utf-8")
    except HTTPError as error:
        raise RuntimeError(f"Invoice validation failed with HTTP {error.code}.") from error
    except URLError as error:
        raise RuntimeError("Could not connect to the EU Invoice API.") from error

    print(report)


if __name__ == "__main__":
    main()
