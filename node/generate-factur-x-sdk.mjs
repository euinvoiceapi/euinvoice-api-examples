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
const invoice = JSON.parse(await readFile(new URL('../invoice-factur-x.json', import.meta.url), 'utf8'));

try {
  const xml = await client.markets.fr.invoices.generateXml({
    facturXInputDto: invoice,
    profile: 'EN16931',
  });
  await writeFile('factur-x.xml', xml);
  console.log('Generated factur-x.xml');
} catch (error) {
  if (error instanceof ResponseError) {
    throw new Error(`Factur-X XML generation failed with HTTP ${error.response.status}.`);
  }
  throw error;
}
