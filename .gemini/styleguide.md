# Code Review Style Guide — berkeley-callink-engage-finance

This is a **public, reusable** plugin and skill repository for UC Berkeley CalLink / Anthology Engage finance workflows.

## Review Focus
Flag only real bugs, security/privacy risks, logic errors, or broken invariants:
- **Public-repo privacy (CRITICAL):** Flag any real student/member names, emails, UIDs, org-specific account numbers, private contracts, tokens, cookies, or session data. Everything here must remain generic and synthetic.
- **Finance & accounting correctness:** Flag double-counting between operating (`MISC`) and grant (`GRSO`) accounts, conflating gross expenses with revenue/grants/net spent, or broken Excel formulas and reconciliation checks (`$0.00` unmapped discrepancy).
- **Security & authentication safety:** Flag any code or instructions that ask for, save, log, or bypass campus SSO/CalNet credentials, 2FA codes, cookies, or session tokens.
- **Skill & manifest validity:** Flag broken `SKILL.md` frontmatter, invalid `plugin.json` / `gemini-extension.json` fields, or mismatches between docs and script CLI flags.
- **Python bugs & portability:** Flag logic errors, unhandled parsing edge cases in CalLink/Engage exports, or hardcoded local paths.

## Skip
- Do not comment on formatting, wording preferences, markdown whitespace, or minor style nitpicks.
- Do not suggest adding heavy dependencies or frameworks for simple scripts.
