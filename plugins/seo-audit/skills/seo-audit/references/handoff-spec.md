# Hands-off brief specification

The second output of an audit: a plain Markdown file (`handoff.md`, plus `tasks.json` for trackers; older names `audit.handoff.md` / `.json` still work when passed explicitly) that the requester gives to an AI agent or a developer to implement the fixes. `scripts/build_handoff.py` renders it from the same `audit.json` as the HTML report, so the two never disagree. No design, no icons, no charts: structure, exact values, checkable criteria.

## What it contains, in order

0. **Launch readiness** (only with `launch`) - ready / not ready, candidate and live host, numbered blockers.
1. **How to use** - fixed rules for the agent: follow task order and dependencies, stop at human decisions, a task is done only when all acceptance criteria pass, confirm hypotheses first.
2. **Context** (`handoff.context`, `handoff.period`) - hosts and which one is canonical, CMS and SEO plugin per host, URL patterns, languages, analytics setup, the audit date and data period. Only what the agent needs to find and change things.
3. **Constraints** (`handoff.constraints`) - what the agent must not do: no indexing requests on its own, no mass noindex or deletes without review, back up before bulk replace, no manipulative tactics, no changes to product/app paths it does not own, test on staging first when one exists.
3a. **Decided by the owner** (`decisions`) - do not re-propose.
3b. **Since the last audit** (`prev`) - every earlier finding with its status.
4. **Decisions for a human** (`handoff.decisions` plus every task's `detail.human`) - questions with a default if nobody answers.
5. **Task list** - one table: id, task, owner, ICE, dependencies.
6. **Tasks**, sorted by ICE, ids `SEO-01`, `SEO-02`, ... Each has: lens, type, ICE, evidence type (`observed` / `hypothesis`), owner, dependencies; goal (the plan's hypothesis, if any); evidence (`detail.why`); **targets** (`detail.targets`: exact URL or item, current value, expected value); steps; copy variants; **acceptance criteria** (`detail.accept`); metric, threshold, cheapest test, effort, risk, rollback.
7. **Measurement** (`handoff.measurement`) - baselines; `next_audit` as "Re-run on".
8. **Open gaps** - every check with status `nd`.
9. **Sources** with status, period, `via` and URL.
10. **Attachments** - side files such as `url-parity.csv` with their row counts, so an agent can open the URL-level list.

`tasks.json` has the shape shared by the audit family: `{skill, version, site, audited, launch?, tasks: [{id, title, priority, ice, type, owner, depends_on, steps, accept, verify, evidence, ...}], previous?, decisions?}` plus seo extras (targets, copy, context, constraints, gaps, sources).

## Writing good fields

- **targets**: real URLs from the evidence (GSC rows, the crawl, the page source), not placeholders. When a target is a whole pattern, give the pattern and 2-3 examples (`/public/*/loyalty/*`, e.g. `/public/acme/loyalty/show.html`). Current values come from what you observed; expected values are concrete (status `301 -> /blog/product-sharing-101`, `canonical = https://www.example.com/blog/x`, `robots.txt: Disallow: /public/ applies to Googlebot`).
- **accept**: each line is something an agent can check without judgment, preferably with a command or a named tool: `curl -sI https://www.example.com/old.html` returns `301` and `location: https://www.example.com/new`; Google's robots.txt tester / `robots.txt` parsed per RFC 9309 shows `/public/x` disallowed for Googlebot; Rich Results Test shows 0 errors for 3 sample URLs; GSC URL Inspection "Test live URL" shows indexable. Include a "nothing else broke" check where a change is risky (home page still 200, key pages still indexable).
- **owner**: developer, content, analytics, marketing, seo, devops or security.
- **depends**: opportunity ids (1-based numbers) or task ids (`SEO-02`) that must be finished first (for example, fix robots.txt before cleaning sitemaps).
- **human**: anything with business or legal impact, anything that removes content or a host, anything an agent cannot reverse. Say what the options are.
- **rollback**: how to undo (revert the robots.txt commit, remove the redirect rule, restore the backup).
- **watch**: a leading indicator the owner can read without re-running the audit (metric, where, when).
- **constraints** for lead-gen sites: never send real leads or messages; test forms against a copy or with the owner's consent and a marked test entry.

Keep the language of `audit.json`. If the implementer prefers another language, write a second `audit.json` in that language rather than mixing.
