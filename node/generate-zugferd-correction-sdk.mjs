import { readFile, writeFile } from 'node:fs/promises';
import { EuInvoiceClient, ResponseError } from '@euinvoiceapi/client';

const apiKey = process.env.EUINVOICE_API_KEY;
if (!apiKey) {
  throw new Error('Set EUINVOICE_API_KEY before running this example.');
}

const client = new EuInvoiceClient({
  apiKey,
  basePath: process.env.EUINVOICE_API_BASE_URL?.replace(/\/+$/, ''),
});
const invoice = JSON.parse(await readFile('replacement-correction.json', 'utf8'));

try {
  const pdf = await client.invoices.invoicesControllerGenerateZugferdEn16931({
    inputZugferdInvoiceDto: invoice,
    ruleset: 'zugferd-2.6',
  });
  await writeFile('replacement-correction.pdf', Buffer.from(await pdf.arrayBuffer()));
  console.log('Generated replacement-correction.pdf');
} catch (error) {
  if (error instanceof ResponseError) {
    throw new Error(`ZUGFeRD correction generation failed with HTTP ${error.response.status}.`);
  }
  throw error;
}
