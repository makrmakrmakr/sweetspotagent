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
Only the account owner can grant access.

Constraints (both verified/stated 2026-07-08):
- The Claude Gmail connector supports ONE Google account at a time
  (disconnect/reconnect to switch; multi-account is an open feature request).
- Personal mail must NOT land in the AIDE mailbox.

**Chosen design — neutral collector mailbox:**

1. Create a dedicated free Gmail used for nothing else (e.g.
   katereed.billing@gmail.com). It holds only forwarded receipts — no
   personal or work correspondence.
2. In EACH of the four accounts (AIDE + 3 personal), one-time setup:
   Settings → Forwarding → add the collector address (verify via the link
   Google sends), then Settings → Filters → new filter with
   `subject:(receipt OR invoice OR renewal OR "payment confirmation") OR from:(stripe.com OR paypal.com OR apple.com OR play.google.com) OR "has been charged" OR "your trial ends" OR "will renew"`
   → action "Forward it to <collector>". Only billing-matching mail is
   forwarded; inboxes otherwise stay private and separate.
3. The Claude Gmail connector STAYS on AIDE (switching it back and forth
   would break whichever side isn't connected). The agent reads the
   collector directly over IMAP instead, using a Google app password scoped
   to the collector account only (real accounts never get an app password):
   - In the collector account: enable 2-Step Verification, then
     myaccount.google.com → Security → 2-Step Verification → App passwords
     → create one for "Mail".
   - Store it in the Claude Code environment settings as secrets:
     BILLING_GMAIL_USER and BILLING_GMAIL_APP_PASSWORD.
   - `scripts/scan_collector.py` does the read-only IMAP scan and emits
     JSON (date, sender, subject, source account, amounts).
4. The monthly agent runs the script for the collector plus the Gmail
   connector for AIDE engagement signals. Forwarded messages keep the
   original To: address, so the ledger attributes every subscription to its
   source account and the report breaks out AIDE vs each personal account.

This keeps full AIDE inbox access (engagement signals for zombie detection)
AND complete billing coverage across all four accounts, with no connector
switching and full privacy separation.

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
