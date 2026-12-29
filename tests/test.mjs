import assert from 'node:assert';
import crypto from 'node:crypto';
import { deliveryOptions, zoneFor, WORKS, SET } from '../server/config.mjs';
process.env.STRIPE_SECRET_KEY = 'rk_test_x';
const core = await import('../server/core.mjs');

// ── fake Stripe ──
const products = {}, sessions = {}, pis = {}; let n = 0;
const parse = (body) => { const o = {}; for (const [k, v] of new URLSearchParams(body)) { const path = k.replace(/\]/g, '').split('['); let c = o; path.forEach((p, i) => { if (i === path.length - 1) c[p] = v; else c = c[p] ??= {}; }); } return o; };
globalThis.fetch = async (url, init) => {
  const u = new URL(url), p = u.pathname.replace('/v1', ''), m = init.method, b = init.body ? parse(init.body) : {};
  const ok = (d) => new Response(JSON.stringify(d), { status: 200 }), err = (s, code) => new Response(JSON.stringify({ error: { code, message: code } }), { status: s });
  if (m === 'GET' && p === '/products') { const ids = [...u.searchParams].filter(([k]) => k.startsWith('ids')).map(([, v]) => v); return ok({ data: ids.map((i) => products[i]).filter(Boolean) }); }
  if (m === 'POST' && p === '/products') { if (products[b.id]) return err(400, 'resource_already_exists'); products[b.id] = { id: b.id, name: b.name, metadata: b.metadata || {} }; return ok(products[b.id]); }
  let x;
  if ((x = p.match(/^\/products\/(\w+)$/))) { const pr = products[x[1]]; if (!pr) return err(404, 'resource_missing'); if (m === 'POST') for (const [k, v] of Object.entries(b.metadata || {})) v === '' ? delete pr.metadata[k] : (pr.metadata[k] = v); return ok(pr); }
  if (m === 'POST' && p === '/checkout/sessions') { const id = 'cs_test_' + ++n; sessions[id] = { id, status: 'open', payment_status: 'unpaid', client_secret: id + '_secret', metadata: b.metadata, amount: Number(b.line_items[0].price_data.unit_amount), shipping_options: b.shipping_options, payment_intent: 'pi_' + n, ui_mode: b.ui_mode, allowed: Object.values(b.shipping_address_collection.allowed_countries) }; return ok(sessions[id]); }
  if ((x = p.match(/^\/checkout\/sessions\/(\w+)\/expire$/))) { sessions[x[1]].status = 'expired'; return ok(sessions[x[1]]); }
  if ((x = p.match(/^\/checkout\/sessions\/(\w+)$/))) { const s = sessions[x[1]]; if (!s) return err(404, 'resource_missing'); if (m === 'POST') s.shipping_options = b.shipping_options; return ok(s); }
  if ((x = p.match(/^\/payment_intents\/(\w+)$/))) { pis[x[1]] = b.metadata; return ok({}); }
  throw new Error('unmocked ' + m + ' ' + p);
};
const rate = (s) => Object.values(s.shipping_options).map((o) => Number(o.shipping_rate_data.fixed_amount.amount));
const pay = (s, address) => { s.status = 'complete'; s.payment_status = 'paid'; s.collected_information = { shipping_details: { address } }; s.shipping_cost = { amount_total: rate(s)[0] }; };

// ── 1. the ten totals from the brief ──
const cases = [['a-current', { country: 'ES', postal_code: '28001' }, 140], ['a-current', { country: 'GB', postal_code: 'SW1A 1AA' }, 154], ['a-current', { country: 'US', state: 'CA', postal_code: '90001' }, 160],
  ['prayers-in-neptune', { country: 'CA', postal_code: 'M5V 2T6' }, 204], ['prayers-in-neptune', { country: 'ES', postal_code: '28001' }, 183], ['something-in-me-began-to-move', { country: 'ES', postal_code: '28001' }, 450],
  ['something-in-me-began-to-move', { country: 'GB', postal_code: 'SW1A 1AA' }, 460], ['she-comes-out-for-some-people', { country: 'US', state: 'CA', postal_code: '92101' }, 474], ['she-comes-out-for-some-people', { country: 'AU', postal_code: '2000' }, 484], [SET, { country: 'US', state: 'NY', postal_code: '10001' }, 649]];
for (const [w, a, total] of cases) { const o = deliveryOptions(w, a); assert.equal(o.length, 1); assert.equal(o[0].label, 'Standard tracked delivery'); assert.equal((WORKS[w].price + o[0].amount) / 100, total, w + ' ' + a.country); }
// ── 2. zones ──
assert.equal(zoneFor({ country: 'ES', postal_code: '07001' }), 'spain'); // Balearics
for (const pc of ['35001', '38001', '51001', '52001']) assert.equal(zoneFor({ country: 'ES', postal_code: pc }), null); // Canaries, Ceuta, Melilla
assert.equal(zoneFor({ country: 'IM', postal_code: 'IM1 1AA' }), 'uk_europe');
for (const c of ['CH', 'NO', 'JP', 'BR', 'MX', 'NZ', '', undefined]) assert.equal(zoneFor({ country: c }), null); // no default rate
assert.equal(zoneFor({ country: 'US', state: 'AE' }), null);
assert.equal(deliveryOptions('nope', { country: 'ES', postal_code: '28001' }), null);

// ── 3. checkout, address changes, tamper-proof price ──
let a = await core.createCheckout('a-current', 'https://fayepressly.com');
assert.ok(a.client_secret); const sa = sessions[a.session_id];
assert.equal(sa.amount, 12500); assert.equal(sa.ui_mode, 'form'); assert.deepEqual(rate(sa), [0]); assert.ok(!sa.allowed.includes('CH'));
assert.ok(await core.setDelivery(a.session_id, { name: 'x', address: { country: 'ES', postal_code: '28001' } })); assert.deepEqual(rate(sa), [1500]);
assert.ok(await core.setDelivery(a.session_id, { address: { country: 'AU', postal_code: '2000' } })); assert.deepEqual(rate(sa), [4200]); // changed address
assert.equal(await core.setDelivery(a.session_id, { address: { country: 'ES', postal_code: '35001' } }), null); // unsupported
assert.equal((await core.createCheckout('not-a-work', 'x')).status, 404);

// ── 4. one buyer at a time; set and singles block each other ──
assert.equal((await core.createCheckout('a-current', 'x')).error, 'reserved');
assert.equal((await core.createCheckout(SET, 'x')).error, 'reserved');
let av = await core.availability(); assert.equal(av['a-current'], 'reserved'); assert.equal(av[SET], 'reserved'); assert.equal(av['it-branches'], 'available');
// abandoned: buyer goes back → freed at once
await core.release(a.session_id); assert.equal(sa.status, 'expired');
av = await core.availability(); assert.equal(av['a-current'], 'available'); assert.equal(av[SET], 'available');
// abandoned: checkout simply expires → webhook frees it
a = await core.createCheckout('a-current', 'x'); sessions[a.session_id].status = 'expired'; await core.clearHold('a-current', a.session_id);
assert.equal((await core.availability())['a-current'], 'available');
// failed payment: session stays open, hold stays, nothing sold
a = await core.createCheckout('a-current', 'x'); assert.equal((await core.recordSale(sessions[a.session_id])).recorded, false); assert.equal((await core.availability())['a-current'], 'reserved');
// simultaneous: two people press Collect in the same instant
const [r1, r2] = await Promise.all([core.createCheckout('it-branches', 'x'), core.createCheckout('it-branches', 'x')]);
assert.equal([r1, r2].filter((r) => r.client_secret).length, 1, 'exactly one buyer gets through'); assert.equal([r1, r2].filter((r) => r.error === 'reserved').length, 1);

// ── 5. sale ──
await core.setDelivery(a.session_id, { address: { country: 'GB', postal_code: 'SW1A 1AA' } }); pay(sessions[a.session_id], { country: 'GB', postal_code: 'SW1A 1AA' });
let rs = await core.recordSale(sessions[a.session_id]); assert.equal(rs.recorded, true); assert.deepEqual(rs.flags, {});
await core.recordSale(sessions[a.session_id]); // webhook + thank-you page both report: still fine
av = await core.availability(); assert.equal(av['a-current'], 'sold'); assert.equal(av[SET], 'sold'); assert.equal(av['sensed-before-named'], 'available');
assert.equal((await core.createCheckout('a-current', 'x')).error, 'sold'); assert.equal((await core.createCheckout(SET, 'x')).error, 'sold');
// set sells → all six unavailable (fresh world)
for (const k of Object.keys(products)) delete products[k];
const s = await core.createCheckout(SET, 'x'); await core.setDelivery(s.session_id, { address: { country: 'US', state: 'NY', postal_code: '10001' } }); assert.deepEqual(rate(sessions[s.session_id]), [4900]);
pay(sessions[s.session_id], { country: 'US', state: 'NY', postal_code: '10001' }); await core.recordSale(sessions[s.session_id]);
av = await core.availability(); for (const w of ['sensed-before-named', 'a-current', 'it-branches', 'trust-the-rising-of-the-sun', 'half-of-how-living-things-grow', 'planted-in-the-dark', SET]) assert.equal(av[w], 'sold', w);
assert.equal(av['prayers-in-neptune'], 'available');
// someone pays with the €0 placeholder → flagged
const z = await core.createCheckout('signed-in-space', 'x'); pay(sessions[z.session_id], { country: 'US', state: 'NY', postal_code: '10001' });
rs = await core.recordSale(sessions[z.session_id]); assert.ok(rs.flags.delivery_check); assert.ok(pis[sessions[z.session_id].payment_intent].delivery_check);

// ── 6. webhook signature ──
const body = '{"x":1}', t = core.now(), secret = 'whsec_x', sig = crypto.createHmac('sha256', secret).update(`${t}.${body}`).digest('hex');
assert.equal(core.verifyWebhook(body, `t=${t},v1=${sig}`, secret), true);
assert.equal(core.verifyWebhook(body + ' ', `t=${t},v1=${sig}`, secret), false);
assert.equal(core.verifyWebhook(body, `t=${t - 4000},v1=${sig}`, secret), false);
assert.equal(core.verifyWebhook(body, null, secret), false);
console.log('all checks passed');
