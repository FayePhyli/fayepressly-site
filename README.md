# fayepressly.com

Static site in `site/`, checkout in `netlify/functions/`, and every price and delivery rate in `server/config.mjs`.

- Turn on DHL Express: set `DHL_EXPRESS_ENABLED = true` in `server/config.mjs`.
- Netlify environment variables: `STRIPE_PUBLISHABLE_KEY`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`.
- Stripe webhook endpoint: `/api/stripe-webhook` (events: `checkout.session.completed`, `checkout.session.async_payment_succeeded`, `checkout.session.expired`).
- Checks: `node tests/test.mjs`
