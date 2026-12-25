import { readFile, writeFile } from 'node:fs/promises';

const apiKey = process.env.EUINVOICE_API_KEY;
if (!apiKey) {
  throw new Error('Set EUINVOICE_API_KEY before running this example.');
}

const baseUrl = process.env.EUINVOICE_API_BASE_URL ?? 'https://euinvoiceapi.com';
const invoice = await readFile(new URL('../invoice-factur-x.json', import.meta.url), 'utf8');
const response = await fetch(
  new URL('/v1/markets/fr/invoices/generate/factur-x/xml?profile=EN16931', baseUrl),
  {
    method: 'POST',
    headers: {
      'X-API-Key': apiKey,
      'Content-Type': 'application/json',
    },
    body: invoice,
    signal: AbortSignal.timeout(30_000),
  },
);

if (response.status !== 200) {
  throw new Error(`Factur-X XML generation failed with HTTP ${response.status}.`);
}

await writeFile('factur-x.xml', Buffer.from(await response.arrayBuffer()));
console.log('Generated factur-x.xml');
