import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest


ROOT = Path(__file__).resolve().parents[1]
INVOICE_PATH = "/v1/markets/be/invoices/generate/peppol-bis/xml"


class PeppolExamplesTest(unittest.TestCase):
    def test_postman_routes_and_synthetic_identifiers(self):
        path = ROOT / "postman/EU-Invoice-API.postman_collection.json"
        collection = json.loads(path.read_text(encoding="utf-8"))
        market_requests = {}
        for name, routes in (
            ("France", {
                "/generate/factur-x/xml",
                "/generate/factur-x/pdf",
                "/validate",
                "/parse",
            }),
            ("Belgium", {"/generate/peppol-bis/xml", "/validate", "/parse"}),
        ):
            folder = next(group for group in collection["item"] if group["name"].startswith(name))
            requests = [item["request"] for item in folder["item"]]
            market_requests[name] = requests
            self.assertEqual({"/" + "/".join(req["url"]["path"][4:]) for req in requests}, routes)
            for request in requests:
                self.assertIn({"key": "X-API-Key", "value": "{{apiKey}}"}, request["header"])

        invoices = {}
        for request in market_requests["Belgium"]:
            if request["url"]["raw"].endswith(INVOICE_PATH):
                invoice = json.loads(request["body"]["raw"])
                code = invoice["invoiceTypeCode"]
                self.assertEqual(invoice, json.loads((ROOT / f"invoice-peppol-{code}.json").read_bytes()))
                for party, scheme in (("seller", "0208"), ("buyer", "9925")):
                    identifier = invoice[party]["enterpriseNumber"]
                    self.assertRegex(identifier, r"^[01][0-9]{9}$")
                    self.assertEqual(int(identifier[-2:]), 97 - int(identifier[:8]) % 97)
                    vat = f"BE{identifier}"
                    self.assertEqual(invoice[party]["vatId"], vat)
                    self.assertEqual(
                        invoice[party]["endpoint"],
                        {"schemeId": scheme, "id": identifier if scheme == "0208" else vat},
                    )
                invoices[code] = invoice
            else:
                self.assertIn({"key": "Content-Type", "value": "application/xml"}, request["header"])
                self.assertEqual(request["body"]["raw"], "{{examplePeppolUbl}}")
        self.assertEqual(set(invoices), {"380", "381"})
        self.assertEqual(invoices["381"]["precedingInvoiceReference"], invoices["380"]["invoiceNumber"])

    def test_all_available_examples_post_both_documents_to_a_local_mock(self):
        calls = []

        class MockHandler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                calls.append((self.path, self.headers["X-API-Key"], self.headers["Content-Type"], body))
                self.send_response(200)
                self.send_header("Content-Type", "application/xml")
                self.end_headers()
                self.wfile.write(b"<mock-ubl/>")

            def log_message(self, *args):
                pass

        commands = [
            ("node", [ROOT / "node/generate-peppol-bis.mjs"]),
            (sys.executable, [ROOT / "python/generate_peppol_bis.py"]),
            ("php", [ROOT / "php/generate_peppol_bis.php"]),
            ("java", [ROOT / "java/GeneratePeppolBis.java"]),
            ("bash", [ROOT / "curl/peppol-bis.sh"]),
        ]
        with HTTPServer(("127.0.0.1", 0), MockHandler) as server, tempfile.TemporaryDirectory() as directory:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                env = {
                    **os.environ,
                    "EUINVOICE_API_BASE_URL": f"http://127.0.0.1:{server.server_port}",
                    "EUINVOICE_API_KEY": "synthetic-test-key",
                    "NO_PROXY": "127.0.0.1",
                    "no_proxy": "127.0.0.1",
                }
                for executable, args in commands:
                    for code in ("380", "381"):
                        with self.subTest(executable=executable, code=code):
                            if not shutil.which(executable):
                                self.skipTest(f"{executable} is not installed")
                            fixture = ROOT / f"invoice-peppol-{code}.json"
                            shutil.copyfile(fixture, Path(directory) / fixture.name)
                            result = subprocess.run(
                                [executable, *args, code],
                                cwd=directory,
                                env=env,
                                capture_output=True,
                                text=True,
                                timeout=35,
                            )
                            self.assertEqual(result.returncode, 0, result.stderr)
                            self.assertEqual(
                                calls.pop(0),
                                (INVOICE_PATH, "synthetic-test-key", "application/json", fixture.read_bytes()),
                            )
                            output = Path(directory) / f"peppol-{code}.xml"
                            self.assertEqual(output.read_bytes(), b"<mock-ubl/>")
                            output.unlink()
            finally:
                server.shutdown()
                worker.join()


if __name__ == "__main__":
    unittest.main()
