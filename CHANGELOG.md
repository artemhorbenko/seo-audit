# Changelog

## 1.2.0 - 2026-11-29

- **Launch-readiness mode.** Before a domain, platform or language-URL switch the skill judges the candidate host against the live one: a URL-by-URL parity crawl of both hosts (`url-parity.csv`, listed as an attachment), a ready / not ready verdict strip under the headline with the blockers, and the same verdict as the first section of the brief. New example `assets/example-audit.launch.en.json`.
- **Three output files with one name set:** `report.html`, `handoff.md`, `tasks.json` (a task list shape shared by the audit family). Old names still work when passed explicitly.
- **Since the last audit.** Optional `prev` (every earlier finding as fixed / partial / open / new / na / decided), `decisions` (owner decisions, never re-proposed), `attachments`, `next_audit`, stable `ops[].key`; `scripts/diff_audit.py` compares two runs.
- **New scripts:** `site_facts.py` (page facts incl. language signal, polite resumable sitemap crawl that stops on 429/captcha, user-agent wall check for Googlebot and AI search bots), `claims.py` (fact-check checklist; unresolved claims cannot stay in the top 3).
- **Validator hook:** the plugin validates `audit.json` after every write or edit; it never blocks.
- **Correct, dated search rules:** AI crawler facts per user agent (OAI-SearchBot vs GPTBot, Claude-SearchBot vs ClaudeBot, Google-Extended does not affect Search or AI Overviews), checked against the vendors' pages; no FAQPage or HowTo recommendations (FAQ rich results gone since 2026-05-07); INP, never FID; check confirmed Google updates before blaming a deploy. The validator warns on retired advice.
- **New checks:** snippet language vs page language, language URL scheme changes, language switch and hreflang targets, raw shortcodes, security leftovers visible from outside, SERP page-type mismatch, brand regex across Latin and Cyrillic spellings.
- **Data sources:** read-only Search Console API, GA4 sessions by host name, `PSI_API_KEY` / `CRUX_API_KEY` or local Lighthouse (lab), SerpApi as a dated snapshot; sources take `id`, `url`, `date`, `period`, `via`. Credential-like URLs fail validation; stale sources and long notes warn.
- **Snippet copy as `{t, d, why}`** rendered as a small table; `watch` leading indicator per task; `depends` accepts task ids (`SEO-02`).
- **Report:** darker light-mode amber with glyphs or words on every status mark (readable without colour), wrapping source rows with period and method, percent rule (2 decimals under 1%, 1 under 10%), KPI words in the body font, Ukrainian plurals, glossary aliases. `check_report.py` names the widest element on sideways scroll. `validate_audit.py --top3`, ICE-tie warning at rank 3.
- **Stricter, safer validation:** an unsupported `lang`, a lens count other than 11, missing `kpis` or a missing leaks/funnel picture are now errors (they broke the page or failed `check_report.py`); a missing section heading only warns (the template drops it). Malformed containers, `null` items and impossible dates fail with an error instead of a traceback. `build_report.py` writes only a safe language tag into `<html lang>`, and an empty glossary no longer freezes the page.
- Plugin README and LICENSE, `claude plugin eval` cases, trigger prompts for the name clash with claude-seo's `seo-audit` skill.

## 1.1.0 - 2026-11-24

- **Hands-off brief for AI agents.** New `scripts/build_handoff.py` turns the same `audit.json` into `audit.handoff.md` (and `--json audit.handoff.json`): how to use, site context, constraints, decisions for a human, task table, tasks `SEO-01`... sorted by ICE with evidence, exact targets (URL, now, expected), steps, acceptance criteria, metric, threshold, effort, risk, rollback; measurement and open gaps. English and Ukrainian labels.
- Schema: optional `handoff` (context, period, constraints, decisions, measurement) and per-opportunity `owner`, `depends`, `targets`, `accept`, `human`, `rollback`. The HTML report ignores them.
- `validate_audit.py` checks the new fields (dependencies point to real opportunities, known owners, targets have values) and warns when a top-5 task has no acceptance criteria.
- The skill builds both outputs, asks who will implement the fixes, and fact-checks targets and acceptance criteria too. New `references/handoff-spec.md`.
- Examples carry hands-off fields.

## 1.0.0 - 2026-11-22

First public release. Built on the approach and report template of [product-lens-audit](https://github.com/artemhorbenko/product-lens-audit) 1.2.1.

- 11 SEO lenses in 4 groups: indexing and crawl, technical base, migration risk; clusters and cannibalization, content, internal links; CTR and snippets, structured data, AI search visibility; backlinks, brand vs non-brand. Search maturity stage (crawlable, indexed, ranking, clicked, converting).
- Data-source check (ok / demo / no) and up to 4 skippable start questions; owner claims are verified on a sample.
- Read-only rules: no indexing requests, sitemap submits or setting changes; stop at 429 or bot checks instead of bypassing them.
- Report template: leaks vs target as the header picture, new technical checklist section with ok / warn / bad / no-data marks, SEO lens icons, search path, matrix, ranked table, full plan, data and confidence. Same annual-report design, light and dark themes, tooltips, stacked phone tables, uk/en labels.
- Rates under 1% show two decimals (0.96% instead of 1%).
- `validate_audit.py`: every number in KPIs, leaks and checks must name a source that is not marked `no`; checks with no data carry no value; 11 unique lenses.
- `check_report.py`: fails on an empty technical checklist; screenshots the checklist.
- Examples: fictional store "Brightwell" in Ukrainian and English.
