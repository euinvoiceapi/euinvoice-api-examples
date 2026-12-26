---
name: euinvoice-api
description: Integrate EU Invoice API for German XRechnung and ZUGFeRD, French Factur-X, and Belgian Peppol BIS Billing generation, validation, and parsing, or to check API credit balance or usage. Use when a project needs these e-invoice formats or help diagnosing document validation results.
license: MIT
---

# EU Invoice API

Use the [API docs](https://euinvoiceapi.com/docs) and the [public OpenAPI contract](https://euinvoiceapi.com/openapi.json) for current request schemas, examples, limits, and response details. If the contract is unavailable and the necessary schema is not already known, ask the user for it rather than inventing fields. The base URL is `https://euinvoiceapi.com`. This is production, not a sandbox.

## Choose the operation

For a one-off manual check, offer the [free browser validator](https://euinvoiceapi.com/validator) for the matching market: XML or ZUGFeRD PDF for DE, CII XML or Factur-X PDF for FR, and Peppol UBL XML for BE. It requires no account or API key and consumes no credits. It accepts one file up to 2 MB; the markets share 3 validations per IP per 24 hours and a quota of 60 per hour. It does not generate invoices. Do not automate the browser form or use it as a fallback to bypass credits or quotas.

For the authenticated API operations below, send `X-API-Key` on every request. `EUINVOICE_API_KEY` is the environment variable convention used by the examples, not an HTTP header. If the key is missing, direct the user to the [Dashboard](https://euinvoiceapi.com/dashboard) to create it and set it locally; do not ask them to paste it into chat or source code. Invoice generation and authenticated validation draw from the same credit balance whether used through the API or Dashboard. New accounts receive 100 signup credits.

| Task | Request | Body | Successful response | Credits |
| --- | --- | --- | --- | ---: |
| Generate XRechnung | `POST /v1/markets/de/invoices/generate/xrechnung?syntax=ubl` or `?syntax=cii` on the same path | Invoice JSON (`application/json`) | KoSIT-validated XML (`application/xml`) | 1 |
| Generate ZUGFeRD | `POST /v1/markets/de/invoices/generate/zugferd` | Invoice JSON (`application/json`) | PDF/A-3b with embedded CII XML, XRECHNUNG profile (`application/pdf`) | 2 |
| Generate ZUGFeRD EN 16931 | `POST /v1/markets/de/invoices/generate/zugferd/en16931` | EN 16931 invoice JSON; optional `receivedAdvance` for one received advance or `receivedAdvances` for two to twenty | Hybrid PDF with embedded CII (`application/pdf`) | 2 |
| Generate an EN 16931 advance invoice | `POST /v1/markets/de/invoices/generate/zugferd/en16931/advance` | Dedicated advance invoice JSON | Hybrid PDF requesting payment, not confirming receipt (`application/pdf`) | 2 |
| Validate an invoice | `POST /v1/markets/de/invoices/validate` | Raw XML (`application/xml` or `text/xml`) or raw PDF (`application/pdf`) | JSON report with `valid`, `inputFormat`, `validatorVersion`, and `issues` | 1 |
| Parse an invoice | `POST /v1/markets/de/invoices/parse` | Raw XML (`application/xml` or `text/xml`) or raw PDF (`application/pdf`) | JSON with the supported fields mapped to the canonical invoice shape | 1 |
| Parse ZUGFeRD EN 16931 | `POST /v1/markets/de/invoices/parse/zugferd` | Raw CII XML or raw hybrid PDF | JSON with supported source fields, including declared settlement amounts when present | 1 |
| Generate Factur-X XML | `POST /v1/markets/fr/invoices/generate/factur-x/xml?profile=EN16931` | Factur-X invoice JSON (`application/json`) | Raw CII (`application/xml`); `profile` also accepts `MINIMUM` or `BASIC` | 1 |
| Generate Factur-X PDF | `POST /v1/markets/fr/invoices/generate/factur-x/pdf` | Factur-X invoice JSON (`application/json`) | PDF/A-3 with EN16931 CII embedded as `factur-x.xml` (`application/pdf`) | 2 |
| Validate Factur-X | `POST /v1/markets/fr/invoices/validate` | Raw CII (`application/xml` or `text/xml`) or raw Factur-X PDF (`application/pdf`) | JSON report with `valid`, `xmlValid`, `issues`, and a separate `pdfA3Conformant` result for PDF | 1 |
| Parse Factur-X | `POST /v1/markets/fr/invoices/parse` | Raw CII (`application/xml` or `text/xml`) or raw Factur-X PDF (`application/pdf`) | JSON with declared invoice fields, not a validation verdict | 1 |
| Generate Peppol BIS XML | `POST /v1/markets/be/invoices/generate/peppol-bis/xml` | Peppol invoice JSON (`application/json`) | UBL Invoice `380` or CreditNote `381` XML (`application/xml`) | 1 |
| Validate Peppol BIS | `POST /v1/markets/be/invoices/validate` | Raw UBL XML (`application/xml` or `text/xml`) | JSON report with `valid`, `rulesetVersion`, and `issues` | 1 |
| Parse Peppol BIS | `POST /v1/markets/be/invoices/parse` | Raw UBL XML (`application/xml` or `text/xml`) | JSON with declared invoice or credit-note fields | 1 |
| Check credit balance | `GET /v1/account/credits` | None | JSON with `creditsBalance` | 0 |
| Inspect recent usage | `GET /v1/account/usage` | None | JSON with `items`, up to 100 recent usage records, without invoice contents | 0 |

## Implement the workflow

1. Determine the market, requested operation, and output format. For XRechnung, choose `ubl` or `cii` based on the recipient's requirements. For a human-readable PDF with embedded invoice XML, choose ZUGFeRD or Factur-X according to the market and recipient requirements.
2. For generation, build JSON using the schema and examples of the selected endpoint in OpenAPI. For XRechnung credit notes use `invoiceTypeCode: "381"` with `precedingInvoiceReference`; check the schema for other restrictions. Do not infer missing invoice identifiers, tax values, payment details, or buyer references. Ask for the missing data rather than silently substituting values. Preserve decimal strings where required by the schema.
3. For validation or parsing, send the original bytes as the body, not multipart, base64, or a JSON wrapper. PDF input must contain the embedded invoice XML for that format. German PDF validation checks that XML, not PDF/A-3 conformance. French Factur-X validation reports separate CII and PDF/A-3 results without comparing visible PDF content against the XML. German and French parsing do not validate. Belgian parsing validates first but returns a projection rather than a validation report; parsing does not guarantee a lossless round trip.
4. Check the HTTP status before treating a response as a document or a success payload. Save successful XML/PDF responses as bytes to the requested destination; never save an API error as an invoice. A validation HTTP 200 can contain `valid: false`; report that outcome and use the normalized `issues` codes, severities, and locations to guide corrections.
5. On `400 VALIDATION_FAILED`, use the field-level details to correct the request. On generation rejection (`400 INVOICE_VALIDATION_FAILED`), use the returned rule codes. On `401`, check the configured key without exposing it; on `402`, report insufficient credits. `409 DUPLICATE_INVOICE_REQUEST` means a matching request is still in progress: wait for its result rather than starting another. Do not blindly retry credit-consuming POSTs after timeouts or ambiguous failures.

For seller tax identifiers, keep the optional Steuernummer (`sellerTaxRegistrationId`, BT-32) as a string, separate from the VAT ID (`seller.vatId`, BT-31). Never substitute one for the other. The generation API does not accept BT-29 or BT-30 as alternative inputs, so BT-32 alone does not satisfy `BR-CO-26`. When parsing, leave an absent VAT ID absent. See the [seller identifier guide](https://euinvoiceapi.com/docs#seller-tax-identifiers).

## Example: generate and optionally validate a ZUGFeRD PDF in the XRechnung profile

1. Use the [synthetic `invoice.json` and runnable examples](https://github.com/euinvoiceapi/euinvoice-api-examples#generate-and-check-a-zugferd-pdf). Generate the PDF for 2 credits. The API already checks the invoice XML with KoSIT before returning the PDF.
2. Only repeat validation if the user needs a separate report. For a manual check, have the user upload the file to the free browser validator. For an automated check, use the authenticated endpoint for 1 additional credit (3 total for both operations), sending the raw PDF as `application/pdf`.
3. Distinguish `valid: true`, `valid: false` with findings, and an HTTP or transport error where no validation result was obtained. In either validator, the report covers the embedded XML, not PDF/A conformance.

## Example: ZUGFeRD EN 16931 advances

- For a manual walkthrough, see the public demo in [English](https://euinvoiceapi.com/guides/final-invoice-after-advance#demo) or [German](https://euinvoiceapi.com/de/guides/schlussrechnung-nach-anzahlung#demo). The synthetic PDFs can be downloaded without signing in; generating, validating, and parsing in the dashboard require sign-in and use credits.
- Use the [synthetic workflow](https://github.com/euinvoiceapi/euinvoice-api-examples#try-the-zugferd-en-16931-workflow-api-1217) for a domestic German B2B transaction in EUR. Generate an advance invoice before payment if needed. Send the full final invoice only with advance data the ERP has confirmed as received. Use `receivedAdvance` for one previously invoiced advance, or `receivedAdvances` for two to twenty distinct advances with the same standard VAT rate as the final invoice. With the list, omit `receivedAdvance` and `precedingInvoiceReference`. Do not use a negative line to represent an advance. The API does not track receipt.
- Both EN 16931 generation endpoints default to `zugferd-2.5.2`; opt into `zugferd-2.6` via `ruleset`. For a separate authenticated EN 16931 validation report, pass the desired ruleset explicitly; omitting it uses KoSIT. Do not send EN 16931 invoices to the free KoSIT validator expecting an EN 16931 ruleset result.
- To read the result, use `/parse/zugferd`. It reports source amounts and the prior invoice reference when present; use `precedingInvoiceReferences` to read the full list when multiple references are present. Parsing does not confirm payment or validate the invoice.

## Example: ZUGFeRD EN 16931 replacement correction

- For one domestic German B2B replacement, use the [synthetic `replacementCorrection` workflow](https://github.com/euinvoiceapi/euinvoice-api-examples#generate-and-parse-a-zugferd-replacement-correction-api-18). Send the full corrected invoice to `/generate/zugferd/en16931` with `invoiceTypeCode: "384"` and one original invoice number in `precedingInvoiceReference` (BT-25), distinct from the correction's own number. Omit `receivedAdvance` and `receivedAdvances`. Do not substitute `384` for a `381` credit note or use it for XRechnung.
- Use `/parse/zugferd` to read type `384` and the original reference when present. Parsing does not establish that the referenced invoice exists.

## Example: French Factur-X (API 1.11)

- Use the `domesticB2B` example under the French generation operations in the published OpenAPI contract or the [French fixture and runnable examples](https://github.com/euinvoiceapi/euinvoice-api-examples#try-french-factur-x-api-111). The body uses `FacturXInputDto`, not the German invoice schema. Preserve `seller.siren`, `seller.siret`, and `seller.vatId` as distinct string identifiers, and use decimal strings where required.
- With API 1.11.0 or later, adapt the synthetic example for domestic B2C by setting `transactionCode` to `B2C`, omitting `buyer.siren`, and setting `buyer.electronicAddressSchemeId` to `EM` and `buyer.electronicAddress` to a bare email address. For domestic B2B, keep the buyer's `0225` routing scheme and SIREN-based address.
- XML generation, validation, and parsing support `MINIMUM`, `BASIC`, and `EN16931`. The XML generation default is `EN16931`. PDF generation is `EN16931` only and has no profile query parameter. Do not select `MINIMUM` or `BASIC` for French B2B reform invoices.
- Only `EN16931` is checked against FNFE-MPE BR-FR-CTC 1.4.0.04 (XP Z12-012 1.4). These are technical document checks, not certification of legal compliance or platform acceptance. Check `valid` even on HTTP 200. Parsing reads declared fields, omits fields not present, and does not recalculate amounts; `MINIMUM` has no lines.

## Example: Belgian Peppol BIS Billing 3.0 (API 1.12)

- Start with the [synthetic invoice or credit note](https://github.com/euinvoiceapi/euinvoice-api-examples#try-belgian-peppol-bis-api-112). Set `invoiceTypeCode` to `"380"` or `"381"`; the sample credit note links to its original invoice through `precedingInvoiceReference`.
- Both parties require an electronic `endpoint`. For `schemeId: "0208"` use the ten-digit KBO/BCE number; for `schemeId: "9925"` use `BE` followed by those ten digits. The number starts with `0` or `1` and its last two digits must equal `97 - (first eight digits % 97)`. Keep these identifiers as strings and distinguish the endpoint from `vatId`.
- Send raw UBL 2.1 XML for validation and parsing, never a PDF. The validation report identifies Peppol BIS Billing `3.0.22-hotfix`, EN 16931 UBL `1.3.16`, and UBL `2.1`. Belgian parsing validates before returning selected fields and declared totals. These are technical checks, not legal, accounting, or tax advice. Neither operation sends the document via a Peppol Access Point.

## Test and handle data safely

- Prefer local mocks and synthetic invoices for integration tests. Cover the requested operation's content type and response, HTTP errors, and, for validation, HTTP 200 with `valid: false`. For a live smoke test, use synthetic data and explicitly account for credit costs. Generation already validates the XML, so do not add a separate paid validation request unless needed.
- Before a live call, make clear which data will be sent to production and whether the operation costs credits. Only send real invoice data when the user has authorized that upload.
- Keep keys out of source, logs, command traces, and responses. Do not log or unnecessarily copy invoice request or response bodies, even when reporting errors. EU Invoice API does not retain invoice payloads or documents; limited account, billing, rate-limit, and operational metadata may be retained.
- The EU Invoice API retention policy does not cover the agent, its model provider, or other tools. Avoid placing real invoice data in prompts or tool output; follow the user's policies for those services.
- Do not expose usage records outside the user's authorized context. API key creation and management are done in the Dashboard, not through this skill.
