import { availability, json } from '../../server/core.mjs';

export const config = { path: '/api/availability' };

export default async () => {
  try {
    return json({ works: await availability() });
  } catch (e) {
    console.error(e);
    return json({ works: {} }, 200); // if Stripe can't be reached, pages stay as they are; the checkout still refuses sold work
  }
};
