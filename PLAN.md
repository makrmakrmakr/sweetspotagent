# Subscription Leakage Detector — Plan

**Goal:** A monthly agent that scans email for subscription "leakage" — forgotten
subscriptions, trial-to-paid conversions, price creep, duplicate tools — and
delivers a report with a suggested action for each finding (cancel, downgrade,
review, keep).

## What "leakage" means (detection heuristics)

| Signal | How it's detected in email |
|---|---|
| Trial converting to paid | "Your trial ends on…" emails; flag before the conversion date |
| Price creep | Same merchant, recurring receipts with rising amounts month-over-month |
| Zombie subscriptions | Recurring charges with no other engagement email from that product in 60+ days |
| Duplicate tools | Two active subscriptions in the same category (e.g. two note apps, two video tools) |
| Annual renewals | "Your plan renews on…" notices — flag 30 days ahead, when there's still time to cancel |
| Forgotten sign-ups | "Welcome" / "confirm your subscription" emails with no matching cancellation later |

## Architecture (recommended: no code needed for v1)

**v1 — a scheduled Routine using the already-connected tools:**

1. **Monthly trigger** (1st of each month, morning) fires a prompt into a session
   with the Gmail connector.
2. **Scan:** Gmail searches over the last ~13 months for receipts, invoices,
   renewal notices, trial notices, and welcome emails. 13 months so annual
   renewals are caught once a year of history exists.
3. **Inventory:** Build/refresh a subscription ledger — merchant, amount,
   cadence, payment card (last 4), last charge date, trial/renewal dates.
   Persist it (Drive file or repo JSON) so month-over-month deltas are real,
   not re-derived.
4. **Flag:** Apply the heuristics above against the ledger.
5. **Report:** Deliver monthly as (pick one or more):
   - a Gmail **draft** addressed to you (never auto-sent),
   - a Slack DM,
   - an HTML artifact with the table + flagged actions.
6. **Actions:** For each flag, include the cancel/manage link from the merchant's
   email, and optionally a pre-written **draft** cancellation email. The agent
   never cancels or sends anything itself — human approves every action.

**v2 — multi-account coverage (required scope)**

Accounts to cover:
1. kate@aideinstitute.com (connected — covered today)
2. katerussellreed@gmail.com (not connected)
3. kate.c.russell@gmail.com (not connected)
4. kate@makrventuresllc.com (not connected)

Verified 2026-07-08: no billing mail from accounts 2–4 reaches the AIDE
mailbox (only calendar invites), so they are fully dark to the agent today.
Only the account owner can grant access. Two routes:

- **Route A — billing-forward filters (recommended, one-time ~5 min per
  account):** in each of the three unconnected accounts, create a Gmail
  filter that auto-forwards billing mail to kate@aideinstitute.com. The agent
  labels forwarded mail `Billing/<account>` and folds it into the one ledger,
  reported per-account. Filter recipe (Settings → Filters → Create):
  `subject:(receipt OR invoice OR renewal OR "payment confirmation") OR from:(stripe.com OR paypal.com OR apple.com OR play.google.com) OR "has been charged" OR "your trial ends" OR "will renew"`
  → Forward to kate@aideinstitute.com (requires one-time forwarding-address
  verification in Settings → Forwarding).
- **Route B — connect each account:** re-authenticate the session's Gmail
  connector per account, or add each as a connector if the plan allows
  multiple. Full-inbox visibility (engagement signals for zombie detection),
  but connector slots are usually one Google account at a time.

**Remaining gaps regardless of route:**

- **Phone/app-store subscriptions:** Apple/Google don't always email receipts.
  The reliable source of record is the **card statement**: drop a monthly
  CSV/PDF export into a Drive folder; the agent reconciles statement lines
  against the email-derived ledger and flags charges with no email trail —
  those are the sneakiest leaks.
- **History:** Supabase table for the ledger if the repo-JSON approach gets
  unwieldy.

## Proof of signal (90-day probe of kate@aideinstitute.com, 2026-07-07)

- **Loom Business + AI trial** started Jun 29, **converts to paid Jul 13** — classic leakage window.
- **HubSpot** monthly charges climbing: $47.81 (May) → $146.36 (Jun 3) → $154.07 (Jul 3) on MASTERCARD •2388 — price/usage creep worth reviewing.
- **Lovable** recurring monthly receipts (May 16, Jun 16).
- Newsletter/product marketing (Substack, beehiiv, Attio) — engagement signals usable for zombie detection.

## Open decisions

1. Report delivery channel: Gmail draft, Slack DM, or artifact page?
2. Ledger storage: Drive file, repo JSON, or Supabase?
3. Schedule day/time (default: 1st of month, 9am ET)?
4. Add personal Gmail / card-statement Drive folder for v2?
