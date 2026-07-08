#!/usr/bin/env python3
"""Scan the billing-collector Gmail over IMAP and emit a JSON summary.

The collector account holds only billing mail auto-forwarded from Kate's
four inboxes, so a read-only IMAP scan of it is the whole data source.

Credentials come from environment variables (set them as secrets in the
Claude Code environment settings, never in the repo):
  BILLING_GMAIL_USER          e.g. katereed.billing@gmail.com
  BILLING_GMAIL_APP_PASSWORD  16-char Google app password for that account

Usage: python3 scripts/scan_collector.py [--days 45]
Output: JSON on stdout — one record per billing message with date, sender,
subject, original recipient account, and any dollar amounts found.
"""

import argparse
import email
import email.utils
import imaplib
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

IMAP_HOST = "imap.gmail.com"

# Kate's real inboxes; forwarded mail keeps the original To:/Delivered-To:,
# which is how each receipt is attributed to its source account.
KNOWN_ACCOUNTS = [
    "kate@aideinstitute.com",
    "katerussellreed@gmail.com",
    "kate.c.russell@gmail.com",
    "kate@makrventuresllc.com",
]

BILLING_HINT = re.compile(
    r"receipt|invoice|renew|subscription|payment|charged|trial|billing",
    re.IGNORECASE,
)
AMOUNT = re.compile(r"\$\s?([0-9][0-9,]*\.[0-9]{2})")


def body_text(msg):
    parts = msg.walk() if msg.is_multipart() else [msg]
    for part in parts:
        if part.get_content_type() == "text/plain":
            payload = part.get_payload(decode=True)
            if payload:
                return payload.decode(part.get_content_charset() or "utf-8", "replace")
    return ""


def source_account(msg):
    haystack = " ".join(
        str(msg.get(h, "")) for h in ("Delivered-To", "To", "X-Forwarded-To", "Cc")
    ).lower()
    for account in KNOWN_ACCOUNTS:
        if account in haystack:
            return account
    return "unknown"


def scan(days):
    user = os.environ.get("BILLING_GMAIL_USER")
    password = os.environ.get("BILLING_GMAIL_APP_PASSWORD")
    if not user or not password:
        sys.exit("BILLING_GMAIL_USER / BILLING_GMAIL_APP_PASSWORD not set")

    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%d-%b-%Y")
    imap = imaplib.IMAP4_SSL(IMAP_HOST)
    imap.login(user, password)
    imap.select("INBOX", readonly=True)
    _, data = imap.search(None, f"(SINCE {since})")

    records = []
    for num in data[0].split():
        _, fetched = imap.fetch(num, "(RFC822)")
        msg = email.message_from_bytes(fetched[0][1])
        subject = str(email.header.make_header(email.header.decode_header(msg.get("Subject", ""))))
        text = body_text(msg)
        if not BILLING_HINT.search(subject + " " + text[:2000]):
            continue
        date = email.utils.parsedate_to_datetime(msg.get("Date"))
        records.append(
            {
                "date": date.date().isoformat() if date else None,
                "from": email.utils.parseaddr(msg.get("From", ""))[1],
                "subject": subject,
                "account": source_account(msg),
                "amounts_usd": [float(a.replace(",", "")) for a in AMOUNT.findall(text)],
                "snippet": " ".join(text.split())[:200],
            }
        )

    imap.logout()
    return records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=45)
    args = parser.parse_args()
    records = scan(args.days)
    json.dump({"count": len(records), "messages": records}, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
