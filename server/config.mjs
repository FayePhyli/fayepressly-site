// ─────────────────────────────────────────────────────────────
// fayepressly.com — the one place prices, sizes and delivery live.
// All money is in euro cents.
// ─────────────────────────────────────────────────────────────

// Switch to true once DHL has approved the account. Nothing else needs to change.
export const DHL_EXPRESS_ENABLED = false;

// Isle of Man is charged at the UK rate. Set to false to stop sending there.
export const ISLE_OF_MAN_ENABLED = true;

// How long a painting is held for someone who has opened the checkout (Stripe's minimum is 30 minutes).
export const RESERVATION_MINUTES = 31;

export const CURRENCY = 'eur';
export const ENQUIRY_EMAIL = 'faye@phyli.studio';
export const IMG = 'https://fayepressly.com/assets/';

const ILLUMINATIONS = ['sensed-before-named', 'a-current', 'it-branches', 'trust-the-rising-of-the-sun', 'half-of-how-living-things-grow', 'planted-in-the-dark'];
export const SET = 'illuminations-set';

// size: a5 | a3 | large | set
export const WORKS = {
  'something-in-me-began-to-move': { title: 'Something in Me Began to Move', size: 'large', price: 42500, detail: '60 × 40 cm', img: '95e3e60e23f6.jpg' },
  'she-comes-out-for-some-people': { title: 'She Comes Out for Some People', size: 'large', price: 42500, detail: '56 × 38 cm', img: '3e4946fa7851.jpg' },
  'sensed-before-named': { title: 'Sensed Before Named', size: 'a5', price: 12500, detail: 'A5', img: 'illum-sensed-before-named.jpg' },
  'a-current': { title: 'A Current', size: 'a5', price: 12500, detail: 'A5', img: 'illum-a-current.jpg' },
  'it-branches': { title: 'It Branches', size: 'a5', price: 12500, detail: 'A5', img: 'illum-it-branches.jpg' },
  'trust-the-rising-of-the-sun': { title: 'Trust the Rising of the Sun', size: 'a5', price: 12500, detail: 'A5', img: 'illum-trust-the-rising-of-the-sun.jpg' },
  'half-of-how-living-things-grow': { title: 'Half of How Living Things Grow', size: 'a5', price: 12500, detail: 'A5', img: 'illum-half-of-how-living-things-grow.jpg' },
  'planted-in-the-dark': { title: 'Planted in the Dark', size: 'a5', price: 12500, detail: 'A5', img: 'illum-planted-in-the-dark.jpg' },
  'prayers-in-neptune': { title: 'Prayers in Neptune', size: 'a3', price: 16500, detail: 'A3', img: 'cfaf8a97d008.jpg' },
  'running-into-dreams': { title: 'Running into Dreams', size: 'a3', price: 16500, detail: 'A3', img: '4209d6001c59.jpg' },
  'signed-in-space': { title: 'Signed in Space', size: 'a3', price: 16500, detail: 'A3', img: 'd478de514eae.jpg' },
  [SET]: { title: 'Illuminations: the full set of six', size: 'set', price: 60000, detail: 'Six A5 originals', img: '8f5aded7e8f7.jpg', page: 'sensed-before-named' },
};

// A work cannot be bought while any work it is linked to is sold or held.
// The set is linked to each of the six, and each of the six to the set.
export const LINKED = Object.fromEntries(Object.keys(WORKS).map((w) => [w, w === SET ? ILLUMINATIONS : ILLUMINATIONS.includes(w) ? [SET] : []]));

// ── Delivery zones ───────────────────────────────────────────
const EU = ['AT', 'BE', 'BG', 'HR', 'CY', 'CZ', 'DK', 'EE', 'FI', 'FR', 'DE', 'GR', 'HU', 'IE', 'IT', 'LV', 'LT', 'LU', 'MT', 'NL', 'PL', 'PT', 'RO', 'SK', 'SI', 'SE'];
export const ZONES = {
  spain: ['ES'],
  uk_europe: ['GB', ...(ISLE_OF_MAN_ENABLED ? ['IM'] : []), ...EU],
  usa_canada: ['US', 'CA'],
  australia: ['AU'],
};
export const ALLOWED_COUNTRIES = Object.values(ZONES).flat();

// Places inside an allowed country that are not served yet (separate customs territories, military post).
// Spain: Canary Islands (35, 38), Ceuta (51), Melilla (52).
const ES_EXCLUDED_POSTCODES = ['35', '38', '51', '52'];
const US_EXCLUDED_STATES = ['AA', 'AE', 'AP', 'PR', 'GU', 'VI', 'AS', 'MP'];

// ── Delivery prices ──────────────────────────────────────────
export const STANDARD = {
  label: 'Standard tracked delivery',
  rates: {
    spain: { a5: 1500, a3: 1800, large: 2500, set: 2500 },
    uk_europe: { a5: 2900, a3: 3200, large: 3500, set: 3500 },
    usa_canada: { a5: 3500, a3: 3900, large: 4900, set: 4900 },
    australia: { a5: 4200, a3: 4500, large: 5900, set: 5900 },
  },
};
export const EXPRESS = {
  label: 'Express delivery (DHL)',
  rates: {
    spain: { a5: 2000, a3: 2500, large: 3000, set: 3000 },
    uk_europe: { a5: 5500, a3: 7000, large: 9500, set: 9500 },
    usa_canada: { a5: 6000, a3: 8000, large: 11500, set: 11500 },
    australia: { a5: 8500, a3: 9500, large: 14000, set: 14000 },
  },
};

export const UNSUPPORTED_MESSAGE = `I can't send there automatically yet. Write to me at ${ENQUIRY_EMAIL} and I'll arrange it for you.`;

export function zoneFor(address) {
  const a = address || {};
  const country = String(a.country || '').toUpperCase();
  const zone = Object.keys(ZONES).find((z) => ZONES[z].includes(country));
  if (!zone) return null; // never fall back to a default rate
  const postcode = String(a.postal_code || a.postalCode || '').replace(/\s/g, '');
  const state = String(a.state || '').toUpperCase();
  if (country === 'ES' && (!/^\d{5}$/.test(postcode) || ES_EXCLUDED_POSTCODES.includes(postcode.slice(0, 2)))) return null;
  if (country === 'US' && US_EXCLUDED_STATES.includes(state)) return null;
  return zone;
}

// Returns the delivery options for a work and an address, Standard first (so it is the default), or null.
export function deliveryOptions(workId, address) {
  const work = WORKS[workId];
  const zone = zoneFor(address);
  if (!work || !zone) return null;
  const options = [{ label: STANDARD.label, amount: STANDARD.rates[zone][work.size] }];
  if (DHL_EXPRESS_ENABLED) options.push({ label: EXPRESS.label, amount: EXPRESS.rates[zone][work.size] });
  return options.every((o) => Number.isInteger(o.amount) && o.amount > 0) ? options : null;
}
