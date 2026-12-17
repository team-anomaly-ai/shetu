# Payments decision

Class 03 homework, item 5.

## Decision

**No payments in the lab build.** Shetu does not take a payment from anyone inside the app.

## Why

- The customer is an organization, not the employee on leave and not the manager. An organization buys a service like this through an invoice or a contract, not a checkout page.
- The employee is the person we protect. They must never be asked to pay, and money must never decide what happens to their job.
- Payments add real work (a gateway, webhooks, refunds, security rules, compliance) and none of it helps show that the core idea works. Our scope list leaves payments out.
- Card numbers and payment details would be the most sensitive data in the system. With none in it, there is less to protect.

## If Shetu were sold

(Hypothesis, not validated with any customer.)

| Question | Answer for now |
|---|---|
| Who pays? | The organization |
| How much? | Per leave managed, or per seat for a team. A figure would come from customer interviews, so we give none |
| How? | A monthly or per-leave invoice, paid by bank transfer. Small organizations may prefer mobile wallets such as bKash or Nagad, which we would add through a payment gateway only after a real customer asks |
| In the app? | No. A billing page for HR could come later, showing invoices only |

## What we would follow if we did add it later

From Class 02: use a gateway between us and the bank, trust the webhook and not the browser, give every payment a state (pending, paid, failed, refunded), and never store card numbers.
