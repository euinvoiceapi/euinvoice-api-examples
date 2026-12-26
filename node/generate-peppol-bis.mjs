import { readFile, writeFile } from 'node:fs/promises';

const [type = '380', ...extra] = process.argv.slice(2);
if (!['380', '381'].includes(type) || extra.length) {
  throw new Error('Usage: node node/generate-peppol-bis.mjs [380|381]');
}
const apiKey = process.env.EUINVOICE_API_KEY;
if (!apiKey) throw new Error('Set EUINVOICE_API_KEY before running this example.');

const baseUrl = process.env.EUINVOICE_API_BASE_URL ?? 'https://euinvoiceapi.com';
const response = await fetch(new URL('/v1/markets/be/invoices/generate/peppol-bis/xml', baseUrl), {
  method: 'POST',
  headers: { 'X-API-Key': apiKey, 'Content-Type': 'application/json' },
  body: await readFile(new URL(`../invoice-peppol-${type}.json`, import.meta.url)),
  signal: AbortSignal.timeout(30_000),
});
if (!response.ok) throw new Error(`Peppol BIS generation failed with HTTP ${response.status}.`);
const output = `peppol-${type}.xml`;
await writeFile(output, Buffer.from(await response.arrayBuffer()));
console.log(`Generated ${output}`);
