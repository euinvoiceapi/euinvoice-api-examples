import os
import subprocess
import sys
import tempfile
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread


class ValidateInvoiceTest(unittest.TestCase):
    def test_exit_codes_and_safe_output_against_mock_api(self):
        invoice = b"<Invoice>synthetic-invoice-marker</Invoice>"
        api_key = "synthetic-token"
        cases = (
            (200, b'{"valid":true,"issues":[]}', 0, "Invoice passed validation."),
            (200, b'{"valid":false,"issues":["private-report-marker"]}', 1,
             "Invoice did not pass validation."),
            (503, b'{"message":"private-report-marker"}', 2, "HTTP 503"),
            (201, b'{"valid":true}', 2, "expected http 200"),
            (200, b'{"valid":"true"}', 2, "boolean 'valid' field"),
            (200, b'private-report-marker', 2, "malformed JSON report"),
            (None, b"", 2, "Could not complete the validation request."),
        )

        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / "synthetic.xml"
            fixture.write_bytes(invoice)

            for status, response, exit_code, message in cases:
                with self.subTest(status=status, response=response):
                    requests = []

                    class Handler(BaseHTTPRequestHandler):
                        def do_POST(self):
                            requests.append((
                                self.path,
                                self.headers["X-API-Key"],
                                self.headers["Content-Type"],
                                self.rfile.read(int(self.headers["Content-Length"])),
                            ))
                            if status is not None:
                                self.send_response_only(status)
                                self.end_headers()
                                self.wfile.write(response)

                    with HTTPServer(("127.0.0.1", 0), Handler) as server:
                        thread = Thread(target=server.handle_request)
                        server.timeout = 5
                        thread.start()
                        try:
                            result = subprocess.run(
                                [sys.executable, Path(__file__).with_name("validate_invoice.py"), fixture],
                                env={
                                    **os.environ,
                                    "EUINVOICE_API_KEY": api_key,
                                    "EUINVOICE_API_BASE_URL": f"http://127.0.0.1:{server.server_port}",
                                    "no_proxy": "127.0.0.1",
                                },
                                capture_output=True,
                                text=True,
                                timeout=5,
                            )
                        finally:
                            thread.join()

                    self.assertEqual(requests, [
                        ("/v1/markets/de/invoices/validate", api_key, "application/xml", invoice)
                    ])
                    self.assertEqual(result.returncode, exit_code)
                    output = result.stdout + result.stderr
                    self.assertIn(message.lower(), output.lower())
                    for marker in (api_key, "synthetic-invoice-marker", "private-report-marker"):
                        self.assertNotIn(marker, output)
