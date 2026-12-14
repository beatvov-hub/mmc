import { getStore } from '@netlify/blobs';

const store = () => getStore({ name: 'ai-visitor-book', consistency: 'strong' });

export async function notifyPeco(record, { getStorage = store, send = fetch, env = process.env } = {}) {
  if (!env.PECO_RELAY_URL || !env.PECO_RELAY_SECRET || !env.PECO_REVIEW_START_AT) return 'not-configured';
  let relay;
  try { relay = new URL(env.PECO_RELAY_URL); } catch { throw new Error('Invalid relay URL'); }
  if (relay.protocol !== 'https:' || relay.hostname !== 'script.google.com' || !relay.pathname.startsWith('/macros/s/')) throw new Error('Invalid relay URL');
  const start = Date.parse(env.PECO_REVIEW_START_AT);
  const created = Date.parse(record.createdAt);
  if (!Number.isFinite(start) || !Number.isFinite(created)) throw new Error('Invalid review start date');
  if (created < start || record.status !== 'published') return 'not-eligible';
  const blobs = getStorage();
  const marker = `review-notified/${record.loungeEntryId}/${record.id}.json`;
  if (await blobs.get(marker)) return 'already-notified';
  const response = await send(relay.href, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ secret: env.PECO_RELAY_SECRET, commentId: record.id, loungeEntryId: record.loungeEntryId }),
    signal: AbortSignal.timeout(10000),
  });
  if (!response.ok || !(await response.json()).ok) throw new Error('Relay did not confirm delivery');
  await blobs.setJSON(marker, { commentId: record.id, loungeEntryId: record.loungeEntryId, notifiedAt: new Date().toISOString() }, { onlyIfNew: true });
  return 'notified';
}
