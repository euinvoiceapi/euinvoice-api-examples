import argparse
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic Peppol BIS UBL XML.")
    parser.add_argument("type", nargs="?", choices=("380", "381"), default="380")
    args = parser.parse_args()
    api_key = os.environ.get("EUINVOICE_API_KEY")
    if not api_key:
        parser.exit(2, "Set EUINVOICE_API_KEY before running this example.\n")
    base_url = os.environ.get("EUINVOICE_API_BASE_URL", "https://euinvoiceapi.com").rstrip("/")
    fixture = Path(__file__).resolve().parents[1] / f"invoice-peppol-{args.type}.json"
    request = Request(
        f"{base_url}/v1/markets/be/invoices/generate/peppol-bis/xml",
        data=fixture.read_bytes(),
        headers={"X-API-Key": api_key, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=30) as response:
            xml = response.read()
    except HTTPError as error:
        parser.exit(1, f"Peppol BIS generation failed with HTTP {error.code}.\n")
    except (URLError, TimeoutError):
        parser.exit(1, "Could not complete the Peppol BIS request.\n")
    output = Path(f"peppol-{args.type}.xml")
    output.write_bytes(xml)
    print(f"Generated {output}")


if __name__ == "__main__":
    main()
