import crypto from 'node:crypto';
import { WORKS, LINKED, IMG, CURRENCY, ALLOWED_COUNTRIES, RESERVATION_MINUTES, deliveryOptions } from './config.mjs';

const API = 'https://api.stripe.com/v1';
export const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
export const now = () => Math.floor(Date.now() / 1000);
export const productId = (work) => 'fp_' + work.replace(/-/g, '_');

// a[b][0][c]=… encoding that Stripe expects
function encode(obj, prefix, out = []) {
  for (const [k, v] of Object.entries(obj)) {
    if (v === undefined || v === null) continue;
    const key = prefix ? `${prefix}[${k}]` : k;
    if (typeof v === 'object') encode(v, key, out);
    else out.push(encodeURIComponent(key) + '=' + encodeURIComponent(String(v)));
  }
  return out;
}

export async function stripe(method, path, params) {
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) throw Object.assign(new Error('STRIPE_SECRET_KEY is not set'), { status: 500 });
  const qs = params ? encode(params).join('&') : '';
  const res = await fetch(API + path + (method === 'GET' && qs ? '?' + qs : ''), {
    method,
    headers: { authorization: 'Bearer ' + key, ...(method !== 'GET' ? { 'content-type': 'application/x-www-form-urlencoded' } : {}) },
    body: method !== 'GET' ? qs : undefined,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw Object.assign(new Error(data?.error?.message || 'Stripe error ' + res.status), { status: res.status, code: data?.error?.code });
  return data;
}

// ── Inventory: one Stripe product per painting, state kept in its metadata ──
// metadata.status = 'sold' once paid; metadata.reserved_until / reserved_session while someone is checking out.

export async function loadProducts(works) {
  const ids = works.map(productId);
  const found = {};
  const res = await stripe('GET', '/products', { ids: Object.fromEntries(ids.map((id, i) => [i, id])), limit: 100 });
  for (const p of res.data || []) found[p.id] = p;
  return Object.fromEntries(works.map((w) => [w, found[productId(w)] || null]));
}

// First to pay wins: opening the checkout holds nothing. A painting is either sold or available.
const ownState = (p) => (p?.metadata?.status === 'sold' ? 'sold' : 'available');

// State of a work taking its linked works into account (the set and its six singles).
export function stateOf(work, products) {
  return [work, ...LINKED[work]].some((w) => ownState(products[w]) === 'sold') ? 'sold' : 'available';
}

export async function availability() {
  const works = Object.keys(WORKS);
  const products = await loadProducts(works);
  return Object.fromEntries(works.map((w) => [w, stateOf(w, products)]));
}

async function ensureProduct(work, existing) {
  const w = WORKS[work];
  if (existing) return existing;
  try {
    return await stripe('POST', '/products', { id: productId(work), name: w.title, description: `Original painting by Faye Francesca Pressly. ${w.detail}. One of one.`, images: { 0: IMG + w.img }, shippable: true, metadata: { work } });
  } catch (e) {
    if (e.code === 'resource_already_exists') return stripe('GET', '/products/' + productId(work));
    throw e;
  }
}

export async function createCheckout(work, origin) {
  const w = WORKS[work];
  if (!w) return { error: 'unknown', status: 404 };
  const all = [work, ...LINKED[work]];
  const products = await loadProducts(all);
  const state = stateOf(work, products);
  if (state !== 'available') return { error: state, status: 409 };
  await ensureProduct(work, products[work]);

  const expires = now() + RESERVATION_MINUTES * 60;
  const session = await stripe('POST', '/checkout/sessions', {
    mode: 'payment',
    ui_mode: 'form',
    return_url: `${origin}/thank-you/?session_id={CHECKOUT_SESSION_ID}`,
    expires_at: expires,
    line_items: { 0: { quantity: 1, price_data: { currency: CURRENCY, unit_amount: w.price, product: productId(work) } } },
    shipping_address_collection: { allowed_countries: Object.fromEntries(ALLOWED_COUNTRIES.map((c, i) => [i, c])) },
    // Placeholder only: replaced by the real rate as soon as the address is entered (see setDelivery).
    shipping_options: { 0: { shipping_rate_data: { display_name: 'Delivery (calculated from your address)', type: 'fixed_amount', fixed_amount: { amount: 0, currency: CURRENCY } } } },
    phone_number_collection: { enabled: true },
    metadata: { work },
    payment_intent_data: { metadata: { work }, description: w.title },
  });

  return { client_secret: session.client_secret, session_id: session.id };
}

export async function setDelivery(sessionId, shippingDetails) {
  const session = await stripe('GET', '/checkout/sessions/' + sessionId);
  const work = session.metadata?.work;
  if (!WORKS[work]) return null;
  // Someone else may have paid while this buyer was typing.
  if (session.status !== 'complete' && stateOf(work, await loadProducts([work, ...LINKED[work]])) === 'sold') {
    if (session.status === 'open') await stripe('POST', `/checkout/sessions/${sessionId}/expire`).catch(() => {});
    return { sold: true };
  }
  if (session.status !== 'open') return null;
  const address = shippingDetails?.address || shippingDetails;
  const options = deliveryOptions(work, address);
  if (!options) return null;
  await stripe('POST', '/checkout/sessions/' + sessionId, {
    shipping_options: Object.fromEntries(options.map((o, i) => [i, { shipping_rate_data: { display_name: o.label, type: 'fixed_amount', fixed_amount: { amount: o.amount, currency: CURRENCY } } }])),
  });
  return options;
}

export async function release(sessionId) {
  const session = await stripe('GET', '/checkout/sessions/' + sessionId);
  const work = session.metadata?.work;
  if (!WORKS[work]) return;
  if (session.status === 'open') await stripe('POST', `/checkout/sessions/${sessionId}/expire`).catch(() => {});
}

// Once a painting is paid for, close every other open checkout for it (and for the set / its singles) so nobody else can pay.
export async function expireOthers(work, keepSessionId) {
  const works = [work, ...LINKED[work]];
  const open = await stripe('GET', '/checkout/sessions', { status: 'open', limit: 100 });
  const others = (open.data || []).filter((s) => s.id !== keepSessionId && works.includes(s.metadata?.work));
  await Promise.all(others.map((s) => stripe('POST', `/checkout/sessions/${s.id}/expire`).catch(() => {})));
  return others.length;
}

export async function clearHold(work, sessionId) {
  const p = (await loadProducts([work]))[work];
  if (p && p.metadata?.reserved_session === sessionId && p.metadata?.status !== 'sold') {
    await stripe('POST', '/products/' + productId(work), { metadata: { reserved_until: '', reserved_session: '' } });
  }
}

// Called from the webhook and from the thank-you page, so a sale is recorded even if one of them is missed.
export async function recordSale(session) {
  const work = session.metadata?.work;
  if (!WORKS[work] || session.payment_status !== 'paid') return { recorded: false };
  const p = (await loadProducts([work]))[work];
  const flags = {};
  if (p?.metadata?.status === 'sold' && p.metadata.sold_session !== session.id) flags.attention = 'DUPLICATE SALE: this painting was already sold. Refund this payment.';
  else if (p?.metadata?.status !== 'sold') {
    await stripe('POST', '/products/' + productId(work), { metadata: { status: 'sold', sold_session: session.id, sold_at: now(), reserved_until: '', reserved_session: '' } });
    await expireOthers(work, session.id).catch((e) => console.error('expireOthers', e));
  }

  // Check the delivery charge that was actually paid against the table.
  const details = session.collected_information?.shipping_details || session.shipping_details;
  const expected = deliveryOptions(work, details?.address);
  const paid = session.shipping_cost?.amount_total ?? session.total_details?.amount_shipping;
  if (!expected || !expected.some((o) => o.amount === paid)) flags.delivery_check = `Delivery paid ${paid} does not match the table for ${details?.address?.country || 'unknown country'}.`;
  if (Object.keys(flags).length && session.payment_intent) {
    await stripe('POST', '/payment_intents/' + (session.payment_intent.id || session.payment_intent), { metadata: flags }).catch(() => {});
    console.error('ATTENTION', session.id, flags);
  }
  return { recorded: true, flags };
}

export function verifyWebhook(rawBody, header, secret, tolerance = 300) {
  if (!header || !secret) return false;
  const parts = Object.fromEntries(header.split(',').map((kv) => kv.split('=').map((s) => s.trim())).filter((p) => p.length === 2 && p[0] !== 'v1'));
  const sigs = header.split(',').map((kv) => kv.trim()).filter((kv) => kv.startsWith('v1=')).map((kv) => kv.slice(3));
  const t = Number(parts.t);
  if (!t || Math.abs(now() - t) > tolerance) return false;
  const expected = crypto.createHmac('sha256', secret).update(`${t}.${rawBody}`).digest('hex');
  return sigs.some((s) => s.length === expected.length && crypto.timingSafeEqual(Buffer.from(s), Buffer.from(expected)));
}
