# FreshGo · Grocery Ecommerce With Delivery Portal

![FreshGo](entries/Board-1.png)

## Demo

Use Node 24. Run `npm ci` and `npm start`. Open http://localhost:3000. For a clean demo, use a fresh browser profile. Use fictional details only.

1. Shop → add products → Cart → Checkout → Cash on delivery.
2. Admin → assign the new order to Mia. Products lets you add or update items. Set stock to zero to stop sales.
3. Driver → Mia → Start delivery. Shop → Orders shows the new status.
4. Driver → confirm cash received and delivery. Earnings increases by $5.50. Refresh to see changes in other tabs.

Each browser cookie has its own SQLite-backed demo shop, seven seed orders and a role switcher. Roles are deliberately accessible to the same tester. Data stays on disk until the database is removed. This is a contest demo. Production requires separate authenticated accounts and access control, shared tenancy, durable hosting, retention controls, transaction reconciliation, tax and service-area rules.

## Payments

Cash orders use the delivery confirmation flow. Card and wallet simulate checkout by default. Optional Stripe Checkout requires STRIPE_SECRET_KEY (sk_test_ only) and PUBLIC_URL (trusted origin). Set them in the server environment, never in Git. Eligible card wallets depend on Stripe, domain and device support. Only the return flow checks the Stripe session. Before production add signed idempotent webhooks, recovery for abandoned sessions, refund handling and a verified merchant account. No live payments.

## Verification

Start the server, install Python Playwright and Chromium at /usr/bin/chromium, then run `npm test` and `python3 boards.py`. These overwrite the demo images. The browser test uses an isolated cookie, cash checkout, assignment, fulfillment, stock edits, reload and layout checks at 320–1440px.

## Assets and entry

Product photos are demo fixtures from https://dummyjson.com/products/category/groceries. Replace with the merchant's licensed catalog before commercial use. Hero generated using OpenAI image generation. Type by DM Sans and Fraunces via Fontsource, icons by Lucide. The entries folder contains screenshots and three presentation boards. Contest listing https://www.freelancer.com/contest/grocery-ecommerce-with-delivery-portal-2810166
