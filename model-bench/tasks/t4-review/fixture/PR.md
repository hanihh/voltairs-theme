# PR #482: Add refund endpoint for merchants

Adds `src/refunds.js` with `createRefund` and `listRefunds`.

Requirements from the ticket:
- A merchant user can only refund orders of their own merchant (`user.merchantId === order.merchantId`). Other merchants must get 404.
- Refunds are allowed up to 30 days after `order.createdAt` (a `Date`).
- The sum of all refunds for an order must never exceed `order.totalCents`, also when two refund requests for the same order arrive at the same time.
- Clients retry on timeouts with the same `requestId`. A retry must never refund the customer twice.
- If the gateway refund fails, the API must return an error and must not record a successful refund.
- `db` supports `db.transaction(async (tx) => ...)` with row locks via `tx.orders.findByIdForUpdate(id)`.
- Money is integer cents everywhere. `feeCents` and `netCents` must be integers.
