# Status

Living state of the work. Update at the end of every session. Public repo: no real site names, client data or private links here.

**Version:** 1.2.0 (2026-11-29, committed locally, not pushed)

## Done recently

- Review round 2 (local): validator type-checks nested `handoff` fields (context, period, constraints, measurement, decisions) and `build_handoff.py --force` renders on normalized data instead of crashing; every KPI needs a non-empty string label `l`, at most 4 KPIs (schema maxItems). Regression cases in `tests/test_broken_inputs.py`.
- Review round 2 (local): build_report embeds every `<` as `\u003c` (a `<!--` in audit text no longer blanks the page).
- Review round 3 (Codex, local): sources note/period/url must be strings (hand-off crash); shared core: site_facts refuses a redirect or sitemap entry from a public site into a local/private address; claims.py --check takes audit.json and fails when the top-3 header was edited; diff_audit gives a clean error on a non-object item; the hook validates a file whose unknown "skill" matches no schema (with a warning) instead of staying silent; NaN/Infinity rejected; source fields type-checked; credential URLs caught in userinfo and percent-encoded names.
- 1.2.0 (core v2 + skill items from two private test runs: a pre-switch migration and a multilingual B2B WordPress site): launch-readiness mode with a URL parity attachment; one output name set (report.html, handoff.md, tasks.json); prev / decisions / attachments / next_audit / ops key; shared core scripts (site_facts, claims, diff_audit) and the validator hook; AI crawler facts and dated search rules verified on vendor pages 2026-11-29; snippet language, language URL scheme, security leftovers, brand regex across scripts; GSC API, GA4 hostName, keyed PSI/CrUX or local Lighthouse, SerpApi snapshot; copy as {t, d, why}; amber contrast and glyph marks; plugin README/LICENSE; plugin eval cases and name-clash trigger prompts; launch example. All three examples validate, build (report, handoff, tasks, claims) and pass check_report; broken input fails; `claude plugin validate --strict` passes on the plugin and the root.

- 1.1.0: hands-off brief for AI agents (`build_handoff.py` → `audit.handoff.md` + optional JSON): context, constraints, human decisions, ICE-sorted tasks with exact targets, acceptance criteria, dependencies, rollback; alternatives and pre-mortem for the top 3.
- 1.0.0: 11 SEO lenses, search maturity stage, report template adapted from product-lens-audit (leaks vs target, technical checklist), validator that requires a source for every number, render check, fictional demo (uk + en).
- Test runs: B2B logistics site the day after a redesign; B2B SaaS with several subdomains (first hands-off run). Both found by the independent fact check to need fixes before delivery. See `evals/results.md`.
- Repo docs: CLAUDE.md and STATUS.md added.

## In progress

- Nothing open in this repo.

## Next

1. Maintainer: review and push 1.2.0; create tags v1.0.0, v1.1.0, v1.2.0 and a GitHub Release.
2. Run `claude plugin eval plugins/seo-audit --allow-tools Write Edit Bash --runs 1` and the trigger evals (incl. the claude-seo name clash) with skill-creator; log results in `evals/results.md`.
3. Test in Claude Code desktop and in the Claude app (upload the ZIP); rerun a real pre-switch audit in launch-readiness mode.
4. Not done in 1.2.0 (see ROADMAP): CrUX history and LCP subparts when an API key exists; optional `serpType` schema field for the page-type check; a Ukrainian launch example; Playwright lab-speed fallback script; an explicit `top3` override; parallel lens agents for big sites.
5. Add a check script for agents that runs the brief's `curl` acceptance criteria and marks them passed or failed (see ROADMAP.md).
6. Test on an e-commerce site and a site with several languages and markets.
7. Rerun the two test audits about 4 weeks after fixes, comparing against their saved `audit.json`.

## Open questions

- Which real site becomes the public case study (owner consent needed)?
- Move the shared report core into its own repo once 2–3 sibling skills exist?
- Should the validator fail (not warn) when a top-5 task has no acceptance criteria?

## Links

- Public demo (fictional store): EN https://claude.ai/artifact/WY6Vo8mEAYck5h31ha9LYh
- Example hands-off brief: `docs/example.handoff.md`
- Roadmap: `ROADMAP.md`
