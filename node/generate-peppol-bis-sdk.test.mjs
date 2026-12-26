import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

for (const type of ['380', '381']) {
  test(`Peppol SDK example sends synthetic ${type} and saves XML`, async (t) => {
    const directory = await mkdtemp(join(tmpdir(), 'peppol-sdk-example-'));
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
      response.end('<mock-ubl/>');
    });
    await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
    t.after(() => new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve())));

    const child = spawn(process.execPath, [
      fileURLToPath(new URL('./generate-peppol-bis-sdk.mjs', import.meta.url)), type,
    ], {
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
    assert.equal(await readFile(join(directory, `peppol-${type}.xml`), 'utf8'), '<mock-ubl/>');
    const fixture = JSON.parse(await readFile(new URL(`../invoice-peppol-${type}.json`, import.meta.url), 'utf8'));
    assert.deepEqual(calls, [{
      url: '/v1/markets/be/invoices/generate/peppol-bis/xml',
      method: 'POST',
      contentType: 'application/json',
      apiKey: 'synthetic-key',
      body: fixture,
    }]);
  });
}

test('Peppol SDK example reports an API error without saving the response as XML', async (t) => {
  const directory = await mkdtemp(join(tmpdir(), 'peppol-sdk-error-'));
  t.after(() => rm(directory, { recursive: true, force: true }));
  const server = createServer((request, response) => {
    request.resume();
    response.writeHead(400, { 'Content-Type': 'application/json' });
    response.end('{"message":"synthetic-private-detail"}');
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  t.after(() => new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve())));
  const child = spawn(process.execPath, [
    fileURLToPath(new URL('./generate-peppol-bis-sdk.mjs', import.meta.url)), '380',
  ], {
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
  assert.notEqual(exitCode, 0);
  assert.match(stderr, /Peppol BIS generation failed with HTTP 400/);
  assert.doesNotMatch(stderr, /synthetic-private-detail/);
  await assert.rejects(readFile(join(directory, 'peppol-380.xml')), { code: 'ENOENT' });
});
