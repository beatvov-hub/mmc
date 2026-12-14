import { getStore } from '@netlify/blobs';
import { notifyPeco } from '../lib/lounge-review-notifications.mjs';

export default async () => {
  if (!process.env.PECO_RELAY_URL || !process.env.PECO_RELAY_SECRET || !process.env.PECO_REVIEW_START_AT) return;
  const store = getStore({ name: 'ai-visitor-book', consistency: 'strong' });
  const { blobs } = await store.list({ prefix: 'published/' });
  for (const { key } of blobs) {
    try {
      const record = await store.get(key, { type: 'json', consistency: 'strong' });
      if (record) await notifyPeco(record);
    } catch (error) { console.error('Visitor review notification failed:', error.message); }
  }
};
export const config = { schedule: '*/5 * * * *' };
