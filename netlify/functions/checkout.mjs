import { createCheckout, json } from '../../server/core.mjs';
import { WORKS } from '../../server/config.mjs';

export const config = { path: '/api/checkout' };

export default async (req) => {
  if (req.method !== 'POST') return json({ error: 'method' }, 405);
  try {
    const { work } = await req.json();
    const out = await createCheckout(String(work || ''), new URL(req.url).origin);
    if (out.error) return json({ error: out.error }, out.status);
    const w = WORKS[work];
    return json({ ...out, publishable_key: process.env.STRIPE_PUBLISHABLE_KEY || '', work: { title: w.title, detail: w.detail, price: w.price, img: '/assets/' + w.img, page: '/' + (w.page || work) + '/' } });
  } catch (e) {
    console.error(e);
    return json({ error: 'server' }, 500);
  }
};
