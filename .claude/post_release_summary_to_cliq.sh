#!/bin/bash
# Post the daily release summary to Zoho Cliq.
# Requires env vars: CLIQ_CLIENT_ID, CLIQ_CLIENT_SECRET, CLIQ_REFRESH_TOKEN, CLIQ_WEBHOOK_URL
# Optional env var: CLIQ_MESSAGE (override the message body)
# Place this at /home/user/.claude/post_release_summary_to_cliq.sh

set -euo pipefail

ZOHO_ACCOUNTS_URL="https://accounts.zoho.in/oauth/v2/token"

# ── 1. Refresh the access token ─────────────────────────────────────
echo "[Cliq] Refreshing access token..."
TOKEN_RESPONSE=$(curl -sf -X POST "$ZOHO_ACCOUNTS_URL" \
  -d "grant_type=refresh_token" \
  -d "client_id=${CLIQ_CLIENT_ID}" \
  -d "client_secret=${CLIQ_CLIENT_SECRET}" \
  -d "refresh_token=${CLIQ_REFRESH_TOKEN}")

ACCESS_TOKEN=$(echo "$TOKEN_RESPONSE" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['access_token'])")

if [ -z "$ACCESS_TOKEN" ]; then
  echo "[Cliq] ERROR: Could not retrieve access token. Response: $TOKEN_RESPONSE"
  exit 1
fi
echo "[Cliq] Access token obtained."

# ── 2. Build the message ─────────────────────────────────────────────
DATE=$(date +%Y-%m-%d)

if [ -n "${CLIQ_MESSAGE:-}" ]; then
  MESSAGE="$CLIQ_MESSAGE"
else
  MESSAGE="*Datman Engineering — Daily Release & Task Summary (${DATE})*

*RELEASE (1)*
• [CP-Reseller] Show Attempted & Failure Transactions
  Dev: Vivek Joshi | QA: Anant Priyadarshi | Ticket: DN-19815 (QA) | SP: 2
  Apps: cp-frontend-v2, cp-backend-v2
  _Added display of attempted & failed transactions in the Reseller Portal._

*JIRA TASK UPDATES — ${DATE}*

✅ *Done / Complete*
• DN-19929 — DEV - Reseller portal timezone setting — Vivek Joshi — Done
• DN-19905 — MP + RP - Add credit day/month/year missing issue — Harsh Saxena — Complete

🔄 *In Progress / Review*
• DN-19938 — Dev - Payout Transaction Visibility (Adyen Bank Account Details) — Harsh Saxena — Review

🔍 *PR Reviews*
• DN-20012 — PR Review -1 [Reseller portal timezone setting] — Review Complete

🐛 *New Bugs (P2 — needs attention)*
• DN-20050 — [Prod] Wrong transaction mode seeded in payments table for refunded txns — Suraj Vishwakarma [prod_defect]
• DN-20017 — Bugs on show attempts and failure transaction on Reseller Portal — Vivek Joshi

📋 *To Do*
• DN-19712 — Dev - Show Adyen payout classification on Admin Portal — Harsh Saxena"
fi

# ── 3. Post to the Cliq channel ──────────────────────────────────────
echo "[Cliq] Posting to channel..."
PAYLOAD=$(python3 -c "import json,sys; print(json.dumps({'text': sys.argv[1]}))" "$MESSAGE")

RESPONSE=$(curl -sf -X POST "$CLIQ_WEBHOOK_URL" \
  -H "Authorization: Zoho-oauthtoken ${ACCESS_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "$PAYLOAD")

echo "[Cliq] Response: $RESPONSE"
echo "[Cliq] Done."
