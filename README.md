# EU Invoice API Examples

Small, runnable examples for integrating EU Invoice API. Pick a starting point for
what you're building:

| I want to… | Start here |
| --- | --- |
| Try the REST API directly | Use the [cURL script](curl/generate-xrechnung.sh) or [Postman collection](postman/EU-Invoice-API.postman_collection.json) to see how to authenticate and call the API. |
| Work with French Factur-X | [Generate XML or PDF, validate, and parse](#try-french-factur-x-api-111) with the synthetic French invoice. |
| Work with Belgian Peppol BIS Billing 3.0 | [Generate an invoice or credit note](#try-belgian-peppol-bis-api-112), then validate and parse its UBL XML. |
| Integrate from a Node.js or TypeScript application | Run the [JavaScript SDK examples](#javascript-sdk-example) for XRechnung, Factur-X, Peppol BIS, or a ZUGFeRD replacement correction. |
| Fail a CI job when invoice validation fails | Follow [Validate generated invoices in CI](#validate-generated-invoices-in-ci). The Python script accepts XML or PDF from any generator; your application does not need to use Python. |

The [direct REST examples](#direct-rest-examples) do not require the SDK. Live API
calls require your own API key and use credits; the CI mock tests do not need a
real key or credits.

- [API documentation](https://euinvoiceapi.com/docs)
- [Free online validator](https://euinvoiceapi.com/validator)
- [Dashboard](https://euinvoiceapi.com/dashboard)

## Agent skill

The free [EU Invoice API skill](skills/euinvoice-api/SKILL.md) guides coding agents through
the public API-key operations: generating XRechnung, ZUGFeRD, Factur-X, or Peppol BIS Billing, validating and
parsing invoices, and checking credit balance and usage. The skill is free to install;
live invoice operations still require your own API key and consume credits. It provides
instructions, not an SDK or an offline invoice generator.

Copy the entire [`euinvoice-api`](skills/euinvoice-api/) directory into your project's
skill directory. Keep the folder name so the agent can discover the skill.

| Agent | Destination relative to your project root |
| --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/euinvoice-api/` |
| [Cursor](https://cursor.com/docs/context/skills) | `.cursor/skills/euinvoice-api/` |
| [GitHub Copilot in VS Code](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) | `.github/skills/euinvoice-api/` |

Open the project in your agent and try: “Use the `euinvoice-api` skill to add XRechnung
UBL generation to this project. Use synthetic data and a local mock for tests.”
If it is not listed, reload the project or start a new agent session and check the skill
directory for your agent. The copy in this repository is not discovered automatically
until installed in a supported skill directory.
For live API calls, configure `EUINVOICE_API_KEY` as described in [Get started](#get-started).

## Direct REST examples

| Example | What it does |
| --- | --- |
| [Node.js](node/generate-xrechnung.mjs) | Generate XRechnung UBL XML |
| [Python](python/validate_invoice.py) | Validate an XML or ZUGFeRD PDF file using the authenticated API |
| [PHP](php/generate_zugferd.php) | Generate a ZUGFeRD PDF |
| [Java](java/GenerateXRechnung.java) | Generate XRechnung UBL XML |
| [cURL](curl/generate-xrechnung.sh) | Generate XRechnung UBL XML |
| [Postman collection](postman/EU-Invoice-API.postman_collection.json) | Generate, validate, and parse German XRechnung/ZUGFeRD, French Factur-X, and Belgian Peppol BIS Billing |

The shared [synthetic invoice](invoice.json) is only an example and must be replaced with
accurate invoice data before using the API for real business documents.

## Requirements

- Node.js 20 or later
- Python 3
- PHP 8 with the cURL extension
- Java 17 or later
- cURL
- A EU Invoice API account and API key for authenticated API requests

The free [browser validator](https://euinvoiceapi.com/validator) is for manual checks. It
requires no account or API key and uses no credits. It accepts one document up to 2 MB:
XML or ZUGFeRD PDF for DE, CII XML or Factur-X PDF for FR, and Peppol UBL XML for BE.
The markets share 3 validations per IP per 24 hours and a quota of 60 per hour.
It does not generate invoices. The authenticated Dashboard and API use the same credit
balance for generation and validation.

## Get started

Create an API key in the [Dashboard](https://euinvoiceapi.com/dashboard), then set it in your
shell. Do not paste a real key into source files, Postman collections, screenshots, or commits.

New accounts receive 100 free credits to try the API. Requests use the production API rather
than an isolated sandbox, and consume credits according to the endpoint rates listed below.

```bash
export EUINVOICE_API_KEY="your-api-key"
```

By default, the examples send requests to the live production API at
`https://euinvoiceapi.com`; they do not use a sandbox or staging URL. Requests made with a
real API key can consume credits. For local mock testing, override `EUINVOICE_API_BASE_URL`
with the address of a mock server you run locally:

```bash
export EUINVOICE_API_BASE_URL="http://127.0.0.1:8080"
```

This repository does not provide a hosted staging environment.

Run an example from the repository root:

```bash
node node/generate-xrechnung.mjs
python3 python/validate_invoice.py invoice.xml
php php/generate_zugferd.php
java java/GenerateXRechnung.java
bash curl/generate-xrechnung.sh
```

The Node.js, Java, and cURL examples write `invoice.xml`; the PHP example writes
`invoice-zugferd.pdf`. Run the Python example after generating `invoice.xml`.

To use the Postman collection, import `postman/EU-Invoice-API.postman_collection.json`,
create a local Postman environment with `baseUrl` set to `https://euinvoiceapi.com` and
`apiKey` set to your key, and select that environment. Keep the environment private; do not
export or commit it with a real key.

The XRechnung validation and parsing requests share a built-in synthetic XML document, so you do
not have to run generation first. Expect `valid: true` from validation and
`invoiceNumber: "INV-2025-001"` from parsing.

### Try French Factur-X (API 1.11)

The shared [French synthetic invoice](invoice-factur-x.json) is the `domesticB2B`
request example from the [live OpenAPI document](https://euinvoiceapi.com/openapi.json).
The B2B example is unchanged from API 1.10.0; the `EM` scheme for B2C below requires API 1.11.0 or later.
It includes separate seller SIREN, SIRET and French VAT identifiers; keep them as strings.
Use it only for demos and tests, not as real business data.

From the repository root, with `EUINVOICE_API_KEY` set:

```bash
node node/generate-factur-x.mjs                     # EN16931 CII: factur-x.xml
php php/generate_factur_x.php                       # EN16931 hybrid PDF: factur-x.pdf
python3 python/factur_x.py validate factur-x.xml    # Technical validation verdict
python3 python/factur_x.py parse factur-x.pdf       # Writes factur-x-parsed.json
```

The [cURL workflow](curl/factur-x.sh) covers the same four requests for 5 credits
total, requires `jq`, and saves the documents and JSON responses:

```bash
bash curl/factur-x.sh                         # Writes to factur-x-output/
```

In Postman, open **France — Factur-X**. Both generation requests use the same
synthetic French JSON. Run **Generate Factur-X XML** first; it captures the returned
CII for the raw bodies of **Validate Factur-X** and **Parse Factur-X**. The parse
result should contain `invoiceNumber: "FR-DEMO-001"`. To use the PDF instead, save
the PDF response and select it as a binary body with `Content-Type: application/pdf`.
Send raw document bytes, not multipart, base64, or a JSON wrapper.

XML generation supports `MINIMUM`, `BASIC`, and `EN16931` (the default).
PDF generation supports only `EN16931` and embeds the CII as `factur-x.xml`.
Validation and parsing recognize all three CII profiles. `MINIMUM` and `BASIC`
are not French B2B reform profiles. Only `EN16931` is checked against FNFE-MPE
BR-FR-CTC 1.4.0.04 (XP Z12-012 1.4). These are technical document checks,
not certification of legal compliance or platform acceptance.

Validation may return HTTP 200 with `valid: false`. The Python validator exits
`0` for a pass, `1` for a completed failed check, and `2` when no verdict was
obtained. For PDF input, the report has separate CII and PDF/A-3 results and
does not compare the visible invoice with its XML. Parsing reads declared
fields; it does not validate or recalculate amounts.

#### Domestic Factur-X B2C with an email address (API 1.11+)

To adapt the synthetic B2B request to a French consumer, set `transactionCode` to
`B2C`, omit the buyer's `siren`, and use scheme `EM` with a bare email address.
Keep the seller identifiers and other invoice fields unchanged:

```bash
jq '.transactionCode = "B2C"
    | del(.buyer.siren)
    | .buyer.electronicAddressSchemeId = "EM"
    | .buyer.electronicAddress = "consumer@example.test"' \
  invoice-factur-x.json > invoice-factur-x-b2c.json
```

In Postman, paste the resulting JSON into the **Body** of a Factur-X generation
request in place of `{{exampleFacturXJson}}`. The default B2B example still uses
scheme `0225` for the buyer's routing address.

### Try Belgian Peppol BIS (API 1.12)

Use the [synthetic invoice `380`](invoice-peppol-380.json) or
[credit note `381`](invoice-peppol-381.json). The credit note references the original invoice.
Both parties have a required `endpoint`: the seller uses KBO/BCE scheme `0208` with
`0123456749`, and the buyer uses Belgian VAT scheme `9925` with `BE1123456770`.
Both ten-digit parts satisfy modulo 97. Keep all identifiers as strings to preserve
leading zeroes, and do not use these sample identifiers for real business documents.

From the repository root, with `EUINVOICE_API_KEY` configured, choose any one example.
Each takes `380` (default) or `381`, writes `peppol-380.xml` or `peppol-381.xml` in
the current directory, and uses 1 credit per live request:

```bash
node node/generate-peppol-bis.mjs 380
python3 python/generate_peppol_bis.py 381
php php/generate_peppol_bis.php 380
java java/GeneratePeppolBis.java 381
bash curl/peppol-bis.sh 380
```

In Postman, open **Belgium — Peppol BIS Billing 3.0** and run either generation
request, then **Validate Peppol BIS XML** or **Parse Peppol BIS XML**. The collection
reuses the last successful generation response as raw XML, so use only synthetic
data. Both requests also accept an XML file as the binary body with `Content-Type:
application/xml`; each costs 1 credit. Validation reports technical compliance
against Peppol BIS Billing `3.0.22-hotfix`, EN 16931 UBL `1.3.16`, and UBL `2.1`.
An HTTP `200` may contain `valid: false`. Belgian parsing validates the document first
and returns selected fields and declared totals, not a lossless conversion or a validation report.

No PDF or delivery through a Peppol Access Point is provided for this market.
The API does not retain uploaded invoice documents; these examples intentionally
save generated XML on your machine. A validation pass is not legal, accounting,
or tax advice and does not guarantee acceptance.

### JavaScript SDK example

The [SDK script](node/generate-xrechnung-sdk.mjs) generates XRechnung UBL from the
same synthetic input as the [direct REST script](node/generate-xrechnung.mjs).
With Node.js 20 or later and `EUINVOICE_API_KEY` set, run from the repository root:

```bash
npm ci --prefix node
node node/generate-xrechnung-sdk.mjs
node node/generate-factur-x-sdk.mjs
node node/generate-peppol-bis-sdk.mjs 380
# For a credit note instead, use: node node/generate-peppol-bis-sdk.mjs 381
```

The scripts write (or replace) `invoice.xml`, `factur-x.xml`, or `peppol-380.xml`
(or `peppol-381.xml`) respectively in the current directory. Each live call costs
1 credit. The examples pin SDK `0.11.1`: the
[Factur-X SDK example](node/generate-factur-x-sdk.mjs) generates EN16931 CII,
and the [Belgian SDK example](node/generate-peppol-bis-sdk.mjs) uses the Belgian
market client and its invoice type enum. Set
`EUINVOICE_API_BASE_URL` to use your own local mock instead.
Other examples do not require the SDK dependency.

Run the SDK mock tests without an API key or credits using
`node --test node/*.test.mjs` from the repository root.

With API 1.9 or later and SDK 0.9.0 or later, you can optionally add a German Steuernummer (BT-32)
to a local copy of the synthetic invoice. Merge this JSON excerpt into the
request, keeping the other required invoice and seller fields:

```json
{
  "seller": { "vatId": "DE123456789" },
  "sellerTaxRegistrationId": "012/345/67890"
}
```

Keep both identifiers as strings. Do not copy the Steuernummer into
`seller.vatId` (BT-31): BT-32 alone does not satisfy `BR-CO-26` for generation.
See the [seller identifier guide](https://euinvoiceapi.com/docs#seller-tax-identifiers).

For an [API 1.8 ZUGFeRD replacement correction](#generate-and-parse-a-zugferd-replacement-correction-api-18),
save the synthetic OpenAPI request as `replacement-correction.json` in the
repository root. With the same setup, run the [correction SDK script](node/generate-zugferd-correction-sdk.mjs)
with `node node/generate-zugferd-correction-sdk.mjs`. It calls the EN 16931
endpoint with `zugferd-2.6` and writes (or replaces)
`replacement-correction.pdf`. The live call costs 2 credits. To read the original
invoice reference back, use the Postman parse request described in the correction walkthrough.

To use the SDK in your own project, run `npm install @euinvoiceapi/client` there.
See the [SDK documentation](https://github.com/euinvoiceapi/euinvoice-api-js#usage)
for the TypeScript API and more operations.

### Validate generated invoices in CI

The [GitHub Actions example](.github/workflows/validate-invoice.yml) runs mock tests on
pushes and pull requests that touch the example. For a live check, add the
`EUINVOICE_API_KEY` Actions secret and manually run **Invoice validation example**.
The live job submits one synthetic invoice from a pinned CI demo revision.
Each validation costs 1 credit. In your own workflow, replace the fixture checkout
with your export step and pass its synthetic XML or ZUGFeRD PDF to the same script.

The script exits `0` only for HTTP 200 with `valid: true`, `1` for `valid: false`,
and `2` when input, API, connection, or response errors prevent a verdict. It prints
only the outcome, not the request, API key, or raw validation report. Run the local
mock tests with `python3 -B -m unittest discover -s python`; no API key or credits
are needed.

For ZUGFeRD, the API validates the embedded invoice XML; run veraPDF separately on
the runner if you need to check PDF/A conformance. To check for business-field
regressions that may still pass validation, see the independent
[offline CI demo](https://github.com/euinvoiceapi/euinvoice-ci-demo).

### Generate and check a ZUGFeRD PDF

From the repository root, with `EUINVOICE_API_KEY` configured:

```bash
php php/generate_zugferd.php
```

This generates `invoice-zugferd.pdf` from the synthetic `invoice.json` for 2 credits.
Generation already checks the embedded invoice XML with KoSIT. If you need a separate
report, upload the PDF manually to the [free browser validator](https://euinvoiceapi.com/validator),
or run the following authenticated request for 1 additional credit (3 for both operations):

```bash
python3 python/validate_invoice.py invoice-zugferd.pdf
```

Both validators check the embedded XML, not PDF/A conformance. For the API request,
`valid: false` in an HTTP 200 report means validation completed and found issues.
An HTTP error is not an invalid-invoice verdict.

If you contact support about an API request, include the `X-Trace-ID` response header
when present. Do not send your API key or invoice files.

### Try the ZUGFeRD EN 16931 workflow (API 1.2–1.7)

In Postman, open the **ZUGFeRD EN 16931** folder. For generation, save the matching
synthetic request example from [OpenAPI](https://euinvoiceapi.com/openapi.json) as a JSON
file and select it in the binary body picker:

- Ordinary invoice: `b2b` on `/v1/markets/de/invoices/generate/zugferd/en16931`.
- Advance invoice: `advanceInvoice` on `/v1/markets/de/invoices/generate/zugferd/en16931/advance`.
- Final invoice after one received advance: `finalAfterAdvance` on `/v1/markets/de/invoices/generate/zugferd/en16931`.
- Final invoice after multiple received advances (1.7): `finalAfterMultipleAdvances` on the same endpoint. Save it as `final-multiple-advances.json` for the corresponding Postman request.

The [integration guide](https://euinvoiceapi.com/guides/final-invoice-after-advance)
shows how to extract the advance and final requests and when to use each. Only include
advances whose receipt your ERP has confirmed. Use `receivedAdvance` for one invoice or
`receivedAdvances` for two to twenty distinct invoices sharing the final invoice's standard
VAT rate. When using the list, omit `receivedAdvance` and `precedingInvoiceReference`.

The [two-advance example](https://euinvoiceapi.com/guides/final-invoice-after-advance#multiple-advances)
shows EUR 1,190.00 gross, EUR 357.00 paid, and EUR 833.00 due. Send the resulting PDF to
the **Parse ZUGFeRD EN 16931** request to see both references in `precedingInvoiceReferences`.

For validation or parsing, select a synthetic hybrid PDF in the binary body picker.
The validation request selects `zugferd-2.6`; use `zugferd-2.5.2` in the query to check
the other ruleset. Omitting the ruleset uses KoSIT for standalone validation and 2.5.2
for EN 16931 generation. Validation of a PDF checks the embedded XML; parsing reads
source fields and does not validate them. Never attach real invoice data to an exported
collection.

### Generate and parse a ZUGFeRD replacement correction (API 1.8)

In the Postman collection, open **ZUGFeRD EN 16931 → Generate replacement correction (1.8)**.
Save the `replacementCorrection` request example for
`POST /v1/markets/de/invoices/generate/zugferd/en16931` from
[OpenAPI](https://euinvoiceapi.com/openapi.json) as `replacement-correction.json` and
select it in the binary body picker. Send the full corrected invoice for one domestic
German B2B transaction, not just the difference. Use `invoiceTypeCode: "384"` and set
`precedingInvoiceReference` (BT-25) to the original invoice number, distinct from the
correction's own number. Omit `receivedAdvance` and `receivedAdvances`.

Save the returned PDF and send it to **Parse ZUGFeRD EN 16931**. The synthetic PDF shows
the original invoice number, and parsing returns `invoiceTypeCode: "384"` and
`precedingInvoiceReference: "ORIGINAL-DEMO-001"` from the embedded XML. Generation costs
2 credits and parsing costs 1. This is a replacement correction, not a `381` credit note.

## Endpoints and credit usage

- XRechnung generation: `POST /v1/markets/de/invoices/generate/xrechnung?syntax=ubl` — 1 credit.
- ZUGFeRD generation: `POST /v1/markets/de/invoices/generate/zugferd` — 2 credits.
- Authenticated API validation: `POST /v1/markets/de/invoices/validate` — 1 credit.
- Invoice parsing: `POST /v1/markets/de/invoices/parse` — 1 credit.
- ZUGFeRD EN 16931 generation (ordinary or after one or more received advances): `POST /v1/markets/de/invoices/generate/zugferd/en16931` — 2 credits.
- ZUGFeRD EN 16931 advance invoice generation: `POST /v1/markets/de/invoices/generate/zugferd/en16931/advance` — 2 credits.
- ZUGFeRD EN 16931 parsing: `POST /v1/markets/de/invoices/parse/zugferd` — 1 credit.
- Factur-X XML generation: `POST /v1/markets/fr/invoices/generate/factur-x/xml` — 1 credit.
- Factur-X PDF generation: `POST /v1/markets/fr/invoices/generate/factur-x/pdf` — 2 credits.
- Factur-X validation: `POST /v1/markets/fr/invoices/validate` — 1 credit.
- Factur-X parsing: `POST /v1/markets/fr/invoices/parse` — 1 credit.
- Peppol BIS XML generation: `POST /v1/markets/be/invoices/generate/peppol-bis/xml` — 1 credit.
- Peppol BIS validation: `POST /v1/markets/be/invoices/validate` — 1 credit.
- Peppol BIS parsing: `POST /v1/markets/be/invoices/parse` — 1 credit.

Generation returns the XML or PDF document directly. Validation accepts raw XML or, for DE and FR,
PDF bytes and returns a JSON report; BE accepts XML only. A completed validation request can return HTTP 200 with
`"valid": false`; check the report, not only the HTTP status. See the [API documentation](https://euinvoiceapi.com/docs)
for request limits, error handling, and current behavior.

## Privacy and safety

- Use synthetic data for testing. Never commit customer invoices or personal data.
- Keep API keys in environment variables or an uncommitted local Postman environment.
- Do not log or publish invoice request or response bodies.
- These examples do not replace accounting, tax, or legal review.

## License

This repository is licensed under the MIT License. See [LICENSE](LICENSE).
