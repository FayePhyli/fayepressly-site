import { setDelivery, json } from '../../server/core.mjs';
import { UNSUPPORTED_MESSAGE } from '../../server/config.mjs';

export const config = { path: '/api/shipping' };

// Called every time the delivery address is completed or changed. The price is worked out here, never in the browser.
export default async (req) => {
  if (req.method !== 'POST') return json({ type: 'error', message: 'Method not allowed' }, 405);
  try {
    const { checkout_session_id, shipping_details } = await req.json();
    if (!/^cs_[A-Za-z0-9_]+$/.test(checkout_session_id || '')) return json({ type: 'error', message: 'Something went wrong. Please refresh and try again.' });
    const options = await setDelivery(checkout_session_id, shipping_details);
    if (options?.sold) return json({ type: 'error', message: 'This one has just been spoken for.' });
    if (!options) return json({ type: 'error', message: UNSUPPORTED_MESSAGE });
    return json({ type: 'object', value: { succeeded: true } });
  } catch (e) {
    console.error(e);
    return json({ type: 'error', message: 'Delivery could not be calculated. Please try again in a moment.' });
  }
};
