import { verifyWebhook, recordSale, clearHold, json } from '../../server/core.mjs';

export const config = { path: '/api/stripe-webhook' };

export default async (req) => {
  const raw = await req.text();
  if (!verifyWebhook(raw, req.headers.get('stripe-signature'), process.env.STRIPE_WEBHOOK_SECRET)) return json({ error: 'signature' }, 400);
  try {
    const event = JSON.parse(raw);
    const s = event.data?.object;
    if (event.type === 'checkout.session.completed' || event.type === 'checkout.session.async_payment_succeeded') await recordSale(s);
    if (event.type === 'checkout.session.expired' && s?.metadata?.work) await clearHold(s.metadata.work, s.id);
    return json({ received: true });
  } catch (e) {
    console.error(e);
    return json({ error: 'server' }, 500);
  }
};
