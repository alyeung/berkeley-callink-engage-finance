# Finance & Reconciliation Guardrails

Follow these rules whenever using these skills to inspect Engage / CalLink accounts, prepare purchase requests, or update a budget workbook.

## 1. Login & Security
* **Never bypass login or ask for secrets:** Never ask for, save, or log campus SSO passwords, Duo 2FA codes, cookies, or session tokens.
* **User-authenticated access only:** Only read CalLink / Engage from a browser tab the user has already logged into themselves, or parse screenshots, CSVs, and PDFs they share in chat.

## 2. Step-by-Step Reconciliation & Spreadsheet Safety
* **Confirm step by step:** Walk through cash balances, edits to existing rows, new clear entries, and judgment-call items one step at a time instead of batching all decisions at once.
* **Confirm before editing:** Never modify a budget spreadsheet or generator script silently. Always preview proposed rows and the before/after impact first.
* **Check both operating and grant accounts:** Always check any separate student-government grant account (e.g., `GRSO`) alongside the main operating account (`MISC`). Track when grants replenish the pool vs. get spent down so grants are never double-counted.
* **Cross-check contracts and docs:** Compare CalLink / Engage requests against signed PDFs/contracts to flag upcoming due dates, approved payments still stuck waiting to pay out, or adjusted line items (e.g., removed fees) that still need a request update.
* **Keep Expenses and Revenue/Grants separate:** Never hide gross spending and ticket/grant inflows inside a single `"Net Spent"` number. Show **Expenses (Out)**, **Revenue & Grants (In)**, and **Net Spent** side by side.
* **Flag practical watchouts early:** Highlight Stripe/processor fees on ticket sales, `Unapproved` Stage 1/2 requests ahead of event dates, and expenses noted in docs that haven't been submitted to CalLink / Engage yet.
* **Check for open Excel files:** If a `~$*.xlsx` lock file exists, ask the user to close Excel before regenerating the workbook.
* **Verify every change:** After editing any spreadsheet or script, run `audit_ledger.py` and confirm `$0.00` unmapped discrepancy.

## 3. Communication & Wording
* **Write like a human finance lead, not an AI:** Keep replies short, direct, and easy to scan.
* **Skip unexplained jargon:** Use plain English alongside (or instead of) accounting/Engage terms:
  * Say **"money held for approved requests that haven't paid out yet"** (not just *"encumbered"*).
  * Say **"expenses minus ticket sales and grants"** (not just *"net outflow"*).
  * Say **"budget vs. actual spending"** (not *"BvA variance"*).
* **Be concrete:** Always show exact dollar amounts and clearly separate cash already in the bank from pending approvals or estimates.
