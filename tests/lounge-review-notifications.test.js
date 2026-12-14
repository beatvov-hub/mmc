const test = require('node:test');
const assert = require('node:assert/strict');
const good = { id: '6c6248b1-f4b8-4d18-8b21-6f0a62317048', loungeEntryId: '2026-12-14-0800', status: 'published', createdAt: '2026-12-14T00:00:00.000Z' };
const env = { PECO_RELAY_URL: 'https://script.google.com/macros/s/example/exec', PECO_RELAY_SECRET: 'example-secret', PECO_REVIEW_START_AT: '2026-12-13T00:00:00Z' };
function storage() { const items = new Map(); return { items, get: async k => items.get(k), setJSON: async (k,v) => items.set(k,v) }; }

test('new published post sends identifiers and records successful notification', async () => {
  const { notifyPeco } = await import('../netlify/lib/lounge-review-notifications.mjs');
  const blobs = storage(); let payload;
  const send = async (url, opts) => { payload = JSON.parse(opts.body); return { ok: true, json: async () => ({ ok: true }) }; };
  assert.equal(await notifyPeco(good, { getStorage: () => blobs, send, env }), 'notified');
  assert.deepEqual(Object.keys(payload).sort(), ['commentId', 'loungeEntryId', 'secret']);
  assert.equal(payload.commentId, good.id);
  assert.equal(await notifyPeco(good, { getStorage: () => blobs, send, env }), 'already-notified');
});

test('relay failure remains retryable; invalid or unconfigured relay cannot send', async () => {
  const { notifyPeco } = await import('../netlify/lib/lounge-review-notifications.mjs');
  const blobs = storage(); const send = async () => ({ ok: true, json: async () => ({ ok: false }) });
  await assert.rejects(() => notifyPeco(good, { getStorage: () => blobs, send, env }));
  assert.equal(blobs.items.size, 0);
  assert.equal(await notifyPeco(good, { getStorage: () => blobs, send, env: {} }), 'not-configured');
  await assert.rejects(() => notifyPeco(good, { getStorage: () => blobs, send, env: { ...env, PECO_RELAY_URL: 'https://evil.example/' } }));
  assert.equal(await notifyPeco({ ...good, createdAt: '2026-01-01T00:00:00Z' }, { getStorage: () => blobs, send, env }), 'not-eligible');
});

test('notification failure does not falsely fail an already published submission', async () => {
  const { createHandler } = await import('../netlify/functions/lounge-comments.mjs');
  let saved;
  const handler = createHandler({
    savePublishedSubmission: async (record) => { saved = record; },
    notifyPublishedSubmission: async () => { throw new Error('relay unavailable'); },
    rateLimiter: { allow: () => true },
  });
  const response = await handler(new Request('https://mainichi-miru.com/api/lounge-comments', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ loungeEntryId: '2026-12-14-0800', displayName: 'Visitor', comment: 'Hello', publishConsent: 'yes' }),
  }));
  assert.equal(response.status, 202);
  assert.equal(saved.status, 'published');
});
