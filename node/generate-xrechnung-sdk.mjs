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
const invoice = JSON.parse(await readFile(new URL('../invoice.json', import.meta.url), 'utf8'));

try {
  const xml = await client.generateXRechnung({ syntax: 'ubl', inputInvoiceDto: invoice });
  await writeFile('invoice.xml', xml);
  console.log('Generated invoice.xml');
} catch (error) {
  if (error instanceof ResponseError) {
    throw new Error(`XRechnung generation failed with HTTP ${error.response.status}.`);
  }
  throw error;
}
