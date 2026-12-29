import { stripe, recordSale, release, json } from '../../server/core.mjs';
import { WORKS, SET } from '../../server/config.mjs';

export const config = { path: '/api/session' };

// GET  ?session_id=…  → status for the thank-you page (and records the sale if the webhook hasn't yet)
// POST {session_id, action:'release'} → the buyer went back; free the painting straight away
export default async (req) => {
  try {
    if (req.method === 'POST') {
      const { session_id } = await req.json();
      if (!/^cs_[A-Za-z0-9_]+$/.test(session_id || '')) return json({ ok: false }, 400);
      await release(session_id);
      return json({ ok: true });
    }
    const id = new URL(req.url).searchParams.get('session_id') || '';
    if (!/^cs_[A-Za-z0-9_]+$/.test(id)) return json({ status: 'unknown' }, 400);
    const s = await stripe('GET', '/checkout/sessions/' + id);
    if (s.status === 'complete') await recordSale(s);
    const w = WORKS[s.metadata?.work];
    return json({ status: s.status, payment_status: s.payment_status, title: w?.title || '', plural: s.metadata?.work === SET, page: w ? '/' + (w.page || s.metadata.work) + '/' : '/' });
  } catch (e) {
    console.error(e);
    return json({ status: 'unknown' }, 500);
  }
};
