# seo-audit (Claude Code plugin)

Audits a website's search performance through 11 SEO lenses (indexing and crawl, technical base, migration risk, clusters and cannibalization, content, internal links, CTR and snippets, structured data, AI search visibility, backlinks, brand vs non-brand) and writes three files next to `audit.json`: `report.html` (a visual report for people), `handoff.md` (a hands-off brief for AI agents with exact targets and acceptance criteria) and `tasks.json` (the same tasks for trackers). Before a domain or platform switch it runs in launch-readiness mode and says ready or not ready, with the blockers listed separately.

## Install

```
/plugin marketplace add artemhorbenko/seo-audit
/plugin install seo-audit@seo-audit
```

Then ask: "Run an SEO audit of example.com and give me the report and the hands-off brief."

## What it includes

- `skills/seo-audit/` - the skill, its references, the report template, examples and scripts (`validate_audit.py`, `build_report.py`, `build_handoff.py`, `check_report.py`, `site_facts.py`, `claims.py`, `diff_audit.py`).
- `hooks/` - a PostToolUse hook that runs `validate_audit.py` whenever Claude writes or edits an `audit.json`. It never blocks and exits quietly when Python is missing.
- `evals/` - `claude plugin eval` cases.

## Privacy

Every data source is used read-only: no indexing requests, sitemap submits, setting changes or form submits, and no bypassing of CAPTCHAs or bot protection. The scripts use only the Python standard library (the render check uses Playwright), need no credentials, and send nothing anywhere; API keys are read from environment variables and never written into any file. Real audits stay on your machine or in private artifacts.

MIT license.
