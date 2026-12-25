import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

test('Factur-X SDK example sends the synthetic invoice and saves the returned XML', async (t) => {
  const directory = await mkdtemp(join(tmpdir(), 'factur-x-sdk-example-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const calls = [];
  const server = createServer(async (request, response) => {
    const chunks = [];
    for await (const chunk of request) chunks.push(chunk);
    calls.push({
      url: request.url,
      method: request.method,
      contentType: request.headers['content-type'],
      apiKey: request.headers['x-api-key'],
      body: JSON.parse(Buffer.concat(chunks).toString()),
    });
    response.writeHead(200, { 'Content-Type': 'application/xml' });
    response.end('<CrossIndustryInvoice/>');
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  t.after(() => new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve())));

  const child = spawn(process.execPath, [fileURLToPath(new URL('./generate-factur-x-sdk.mjs', import.meta.url))], {
    cwd: directory,
    env: { ...process.env, EUINVOICE_API_KEY: 'synthetic-key', EUINVOICE_API_BASE_URL: `http://127.0.0.1:${server.address().port}` },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  let stderr = '';
  child.stderr.setEncoding('utf8');
  child.stderr.on('data', (data) => { stderr += data; });
  child.stdout.resume();
  const exitCode = await new Promise((resolve, reject) => {
    child.on('error', reject);
    child.on('close', resolve);
  });
  assert.equal(exitCode, 0, stderr);
  assert.equal(await readFile(join(directory, 'factur-x.xml'), 'utf8'), '<CrossIndustryInvoice/>');
  const fixture = JSON.parse(await readFile(new URL('../invoice-factur-x.json', import.meta.url), 'utf8'));
  assert.deepEqual(calls, [{
    url: '/v1/markets/fr/invoices/generate/factur-x/xml?profile=EN16931',
    method: 'POST',
    contentType: 'application/json',
    apiKey: 'synthetic-key',
    body: fixture,
  }]);
});
