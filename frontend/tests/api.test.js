import assert from 'node:assert/strict';
import { test } from 'node:test';
import { listFamilies, solveBisection } from '../src/js/api.js';

test('el catálogo se recupera tras una página de arranque y un 503', async (t) => {
  const responses = [
    new Response('<html>Iniciando</html>', { headers: { 'Content-Type': 'text/html' } }),
    new Response('', { status: 503 }),
    Response.json([{ id: 'cubic' }]),
  ];
  const fetch = t.mock.method(globalThis, 'fetch', async () => responses.shift());
  assert.deepEqual(await listFamilies(), [{ id: 'cubic' }]);
  assert.equal(fetch.mock.callCount(), 3);
});

test('un POST fallido no se reenvía automáticamente', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => new Response('', { status: 503 }));
  await assert.rejects(solveBisection({}), /vuelve a intentarlo/);
  assert.equal(fetch.mock.callCount(), 1);
});

test('un 422 conserva el mensaje de validación', async (t) => {
  t.mock.method(globalThis, 'fetch', async () =>
    Response.json({ detail: 'El intervalo es inválido.' }, { status: 422 }));
  await assert.rejects(solveBisection({}), /El intervalo es inválido/);
});

test('una cancelación del formulario se propaga al cliente', async (t) => {
  const controller = new AbortController();
  controller.abort();
  const fetch = t.mock.method(globalThis, 'fetch');
  await assert.rejects(solveBisection({}, controller.signal), { name: 'AbortError' });
  assert.equal(fetch.mock.callCount(), 0);
});
