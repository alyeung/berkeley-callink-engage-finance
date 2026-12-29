# Berkeley CalLink & Engage Finance

[![Privacy & Skill Checks](https://github.com/alyeung/berkeley-callink-engage-finance/actions/workflows/ci.yml/badge.svg)](https://github.com/alyeung/berkeley-callink-engage-finance/actions/workflows/ci.yml)

Check how much cash your club really has left. Pre-fill CalLink Purchase Requests before you submit. Reconcile Excel budgets with `$0.00` unexplained gap.

Built for UC Berkeley CalLink and any campus on Anthology / CampusLabs Engage. Started by the Haas [Evening & Weekend MBA Association (EWMBAA)](https://haas.campusgroups.com/EWMBAA/about/).

For UC Berkeley Graduate Assembly (GA) grant proposals and 3-step student reimbursement prep, see [`berkeley-ga-funding-expenses`](https://github.com/alyeung/berkeley-ga-funding-expenses).

Works with **Claude Code**, **Antigravity**, **Gemini CLI**, **Codex**, **Cursor**, or plain Python.

## Try It Now

Drop in a screenshot, PDF, or CSV (no setup needed) and ask:

* *"How much cash is left after pending payments?"*
* *"Check this receipt PDF. Shrink it under 4 MB. Make a Purchase Request checklist."*
* *"Match these CalLink rows to my Excel budget. Show changes before you edit."*
* *"Add a $250 mixer expense to `skills/budget-reconcile/examples/sample_budget.xlsx`."*
* *"Find [name]'s reimbursement email in Gmail, confirm their UID in my logged-in browser, and prepare the CalLink Purchase Request."* *(uses optional Gmail + Chrome)*

---

## Sample Output ([`sample_budget.xlsx`](skills/budget-reconcile/examples/sample_budget.xlsx))

Money out and money in stay separate. Grants are never counted twice.

| Line Item | Approved (Net) | Expenses (Out) | Revenue & Grants (In) | Net Spent | Remaining | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **Social Events** | `$3,500.00` | `$2,850.00` | `$4,350.00` | `-$1,500.00` | `$5,000.00` | On Track |
| &nbsp;&nbsp;↳ *Spring Gala* | *`$3,000.00`* | *`$2,500.00`* | *`$4,350.00`* | *`-$1,850.00`* | *`$4,850.00`* | *On Track* |
| **Signature Events** | `$1,000.00` | `$1,200.00` | `$1,000.00` | `$200.00` | `$800.00` | On Track |
| **Campus Sponsor Grant** | `$0.00` | `$400.00` | `$0.00` | `$400.00` | `-$400.00` | Pending Reimb. |

---

## Install

Pick one tool:

```bash
# Works with Claude Code, Antigravity, Gemini CLI, Codex, and Cursor
npx skills add alyeung/berkeley-callink-engage-finance
```

* **Claude Code:** `/plugin marketplace add alyeung/berkeley-callink-engage-finance`
* **Antigravity:** `agy plugin install https://github.com/alyeung/berkeley-callink-engage-finance`
* **Gemini CLI:** `gemini extensions install https://github.com/alyeung/berkeley-callink-engage-finance`
* **Manual (no CLI):** Download the [latest release](https://github.com/alyeung/berkeley-callink-engage-finance/releases/latest) ZIP and copy `skills/` into `.agents/skills/`.

---

## What It Does

| Part | What it does |
| :--- | :--- |
| [`skills/callink-finance`](skills/callink-finance/SKILL.md) | Reads balances, holds, ticket sales, grants, and expenses from screenshots, CSVs, or Chrome. |
| [`skills/callink-purchase-request`](skills/callink-purchase-request/SKILL.md) | Checks receipts and fills the Purchase Request form. Stops before Submit. |
| [`skills/budget-reconcile`](skills/budget-reconcile/SKILL.md) | Maps rows to Excel categories and checks for a `$0.00` gap. |
| [`rules/AGENTS.md`](rules/AGENTS.md) | Safety rules: no passwords, confirm before editing, plain words. |

---

## Dependencies

No installs are needed for screenshots or CSVs. Install only what you use:

* **Excel scripts:** `pip install openpyxl`
* **Shrink PDFs under 4 MB:** `pip install pypdf`
* **Live Chrome tab:** `chrome-devtools-mcp` + Chrome `144+` (CalLink and UID lookup)
* **Gmail lookup:** Gmail plugin or MCP server
* **Contributors / CI:** `pip install pyyaml bandit`

---

## Safety & Privacy

* **You log in yourself.** These skills never ask for passwords, Duo codes, or cookies.
* **Keep real data private.** Put real budgets, receipts, and contracts in a **private** repo. Run `python3 scripts/check_privacy.py` before you push public edits. See [CONTRIBUTING.md](CONTRIBUTING.md).

<details>
<summary>Optional: Live Chrome tab &amp; Python scripts</summary>

**Live Chrome tab (`chrome-devtools-mcp`):** Add this to `.mcp.json`, `~/.claude.json`, or `~/.gemini/config/mcp_config.json`. Turn on **Remote debugging** in Chrome `144+` at `chrome://inspect/#remote-debugging`, then log into CalLink or Engage first.

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest", "--autoConnect"]
    }
  }
}
```

**Python scripts (`openpyxl` is needed for Excel):**

```bash
python3 skills/callink-finance/scripts/parse_callink_export.py export.csv --format markdown
python3 skills/budget-reconcile/scripts/generate_sample_workbook.py
python3 skills/budget-reconcile/scripts/audit_ledger.py
```

</details>
