# Carrier events

The carrier posts JSON to our webhook. `orders/webhook.py` handles `shipped` and `delivered` today.

An order has `id`, `status` (`paid`, `shipped`, `delivered`, `cancelled`), `email`, `total` and `promised` (the delivery date we promised, an ISO date).

## New events

| event | fields | what we do |
|---|---|---|
| `delayed` | `order_id`, `eta` (ISO date) | Only for a shipped order. Save the new `eta` on the order. Email the customer the new date. If the new date is more than 5 days after the order's `promised` date, the email also offers coupon `LATE10`. |
| `returned` | `order_id`, `reason`: `refused`, `damaged` or `bad_address` | For a shipped or delivered order. Status becomes `returned`. `refused`: refund the total minus the 5.00 return fee. `damaged`: refund the total and open a carrier claim of kind `damaged`. `bad_address`: no refund; email the customer asking for a corrected address. Every refund is emailed to the customer. |
| `lost` | `order_id` | Only for a shipped order. Status becomes `lost`. Refund the total, open a carrier claim of kind `lost`, and email the customer. |

An event that does not apply to the order's current status changes nothing. Carriers resend events, so the same event arriving twice must not refund or email twice.

`orders/store.py` has `get`, `save`, `refund(order_id, amount)` and `open_claim(order_id, kind)`. `orders/notify.py` has `email(to, subject, body)`.
