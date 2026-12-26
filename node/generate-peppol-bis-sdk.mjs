import { readFile, writeFile } from 'node:fs/promises';
import { EuInvoiceClient, PeppolInputDtoInvoiceTypeCodeEnum, ResponseError } from '@euinvoiceapi/client';

const [type = '380', ...extra] = process.argv.slice(2);
if (!['380', '381'].includes(type) || extra.length) {
  throw new Error('Usage: node node/generate-peppol-bis-sdk.mjs [380|381]');
}
const apiKey = process.env.EUINVOICE_API_KEY;
if (!apiKey) throw new Error('Set EUINVOICE_API_KEY before running this example.');

const client = new EuInvoiceClient({
  apiKey,
  basePath: process.env.EUINVOICE_API_BASE_URL?.replace(/\/+$/, ''),
});
const invoice = JSON.parse(await readFile(new URL(`../invoice-peppol-${type}.json`, import.meta.url), 'utf8'));
invoice.invoiceTypeCode = type === '380'
  ? PeppolInputDtoInvoiceTypeCodeEnum._380
  : PeppolInputDtoInvoiceTypeCodeEnum._381;

try {
  const xml = await client.markets.be.invoices.generateXml({ peppolInputDto: invoice });
  const output = `peppol-${type}.xml`;
  await writeFile(output, xml);
  console.log(`Generated ${output}`);
} catch (error) {
  if (error instanceof ResponseError) {
    throw new Error(`Peppol BIS generation failed with HTTP ${error.response.status}.`);
  }
  throw error;
}
