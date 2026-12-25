import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch
from urllib.error import HTTPError

import factur_x


class FacturXTest(unittest.TestCase):
    def test_validate_rejects_invalid_verdict_and_distinguishes_api_errors(self):
        cases = (
            (b'{"valid":true}', 0),
            (b'{"valid":false}', 1),
            (b'{"valid":"false"}', 2),
            (HTTPError("http://mock.invalid", 402, "", {}, None), 2),
        )
        for result, expected in cases:
            with self.subTest(result=result), patch.dict("os.environ", {
                "EUINVOICE_API_KEY": "mock-key",
                "EUINVOICE_API_BASE_URL": "http://mock.invalid/",
            }), patch("sys.argv", ["factur_x.py", "validate", "invoice.xml"]), \
                    patch.object(factur_x.Path, "read_bytes", return_value=b"<CII/>"), \
                    patch.object(factur_x, "urlopen") as request, \
                    redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                if isinstance(result, HTTPError):
                    request.side_effect = result
                else:
                    response = io.BytesIO(result)
                    response.status = 200
                    request.return_value = response
                self.assertEqual(factur_x.main(), expected)
                sent = request.call_args.args[0]
                self.assertEqual(sent.full_url, "http://mock.invalid/v1/markets/fr/invoices/validate")
                self.assertEqual(sent.data, b"<CII/>")
                self.assertEqual(sent.get_header("Content-type"), "application/xml")

    def test_parse_sends_raw_pdf_and_saves_json_without_printing_invoice_fields(self):
        parsed = {"invoiceNumber": "FR-DEMO-001", "profile": "EN16931"}
        response = io.BytesIO(json.dumps(parsed).encode())
        response.status = 200
        with patch.dict("os.environ", {
            "EUINVOICE_API_KEY": "mock-key",
            "EUINVOICE_API_BASE_URL": "http://mock.invalid",
        }), patch("sys.argv", ["factur_x.py", "parse", "invoice.pdf"]), \
                patch.object(factur_x.Path, "read_bytes", return_value=b"%PDF-1.7"), \
                patch.object(factur_x.Path, "write_text", autospec=True) as write, \
                patch.object(factur_x, "urlopen", return_value=response) as request, \
                redirect_stdout(io.StringIO()) as output:
            self.assertEqual(factur_x.main(), 0)
            sent = request.call_args.args[0]
            self.assertEqual(sent.full_url, "http://mock.invalid/v1/markets/fr/invoices/parse")
            self.assertEqual(sent.get_header("X-api-key"), "mock-key")
            self.assertEqual(sent.get_header("Content-type"), "application/pdf")
            self.assertEqual(sent.data, b"%PDF-1.7")
            destination, body = write.call_args.args
            self.assertEqual(destination.name, "factur-x-parsed.json")
            self.assertEqual(json.loads(body), parsed)
            self.assertNotIn(parsed["invoiceNumber"], output.getvalue())
