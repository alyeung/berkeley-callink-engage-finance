# Contributing & Public Repo Privacy

## Keep Real Club Data in a Private Repo
* Never commit real organization names, CalLink/Engage slugs, account IDs, chartstrings, student/vendor names, emails, or real `.xlsx`/`.pdf` files into this public repository.
* Store real spreadsheets, contracts, and local overrides in a **private** repository's `.agents/skills/` directory.

## Pre-Commit Checks
Run the privacy check and workbook verification before opening a PR:

```bash
python3 scripts/check_privacy.py
printf "Date,Request #,Payee,Description,Status,Amount\n2026-11-05,1234567,Example Caterer,Deposit,Approved,-500.00\n" \
  | python3 skills/callink-finance/scripts/parse_callink_export.py --format json
python3 skills/budget-reconcile/scripts/generate_sample_workbook.py
python3 skills/budget-reconcile/scripts/audit_ledger.py
```

If you have the Antigravity CLI installed, also validate the plugin bundle:

```bash
agy plugin validate --strict .
```
