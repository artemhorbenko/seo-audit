# The 11 SEO lenses

Each lens is one question about how the site wins search traffic. For each, write 1-3 findings tied to something you actually saw: a Search Console row, a URL and its status code, a tag in the page source, a PageSpeed number. If a lens has no data at all, score it on what you could see, say so in one line, and lower the confidence of its findings.

Scores 0-100 say how much of the lens's potential the site already uses: below 40 = big leak or untapped potential, 40-60 = partial, above 60 = solid. Base every score on findings and keep the scale consistent. In `audit.json` each lens has an icon id `i` and a group `g`:

| Lens | `i` | `g` |
|---|---|---|
| Indexing and crawl | idx | access |
| Technical base | tech | access |
| Migration and redesign risk | mig | access |
| Query and page clusters, cannibalization | clus | match |
| Content depth and freshness | cont | match |
| Internal links | link | match |
| CTR vs position and snippets | ctr | serp |
| Structured data | schema | serp |
| AI search visibility | ai | serp |
| Backlinks and authority | auth | trust |
| Brand vs non-brand demand | brand | trust |

## Access for search (can Google reach and keep the pages?)

- **Indexing and crawl** - How many URLs are submitted, indexed and not indexed, and why (GSC Pages report reasons: crawled - not indexed, duplicate, noindex, 404, redirect)? Does the sitemap list only canonical 200 URLs? Crawl stats: response codes, average response time, host problems. Large "crawled - currently not indexed" = Google sees the pages but finds them not worth indexing: usually a content or duplication problem, not a technical one.
- **Technical base** - Status codes (200/301/302/404/410/5xx/429), redirect chains and loops, canonical tags (self-referencing, pointing to 200 pages), hreflang (reciprocal, pointing to 200 canonical URLs, x-default), robots.txt (no accidental blocks, sitemap line), meta robots, HTTPS and www/non-www consolidation, Core Web Vitals (field data from CrUX first; lab data from PageSpeed Insights only as a hint, labelled as lab). Bot protection or rate limits that could answer Googlebot with 429/403 (`site_facts.py ua-check` compares user agents). **Security leftovers visible from outside** (after a hack or a cleanup): outbound links to spam keywords or TLDs (match whole words: a naive `cialis` matches "specialists"), sitemaps or URL patterns the owner does not recognise, odd URLs among 404s and in GSC Pages, GSC Security issues and Manual actions. Report what is visible; never probe beyond public pages.
- **Migration and redesign risk** - Only when URLs, templates, CMS, domain or languages changed recently. Is every old URL 301-redirected one-to-one to its closest new equivalent (not to the home page)? Do hreflang, canonicals, sitemaps and internal links already use the new URLs? Are old URLs still in the sitemap? How much traffic did the old URLs carry (GSC pages, last 3 months), so you know what is at stake? Was analytics still recording after the deploy (GA4 sessions by `hostName` and date)? Compare before and after by date when enough days have passed; on day 1-3 say it is too early and set a check date. **Before blaming a deploy, list confirmed Google updates in the same window** (Google Search Status Dashboard, https://status.search.google.com, ranking incident history): a drop that overlaps a core update stays a `hypothesis`.
  - **Language URL scheme changed** (`?lang=xx` -> `/xx/` -> subdomain, or a language plugin swap): compare the GSC Pages share per pattern for the last 3 months vs the last 28 days; follow a sample of old-pattern URLs (one 301 hop to the same page in the same language, not the language home); hreflang targets and per-language child sitemaps must list only new-pattern 200 URLs.
  - **Before a switch (launch-readiness mode):** the candidate host is judged against the live one. Join both hosts by path into a URL parity table (`url-parity.csv`, see data-sources.md): status, redirect target, title, description, canonical, H1, robots, hreflang, JSON-LD types. Blockers are what would lose traffic on switch day: missing pages without a 301 plan, noindex or robots blocks left from staging, canonicals or hreflang pointing at the old or temporary host, lost structured data, analytics missing on the candidate. Everything else is an improvement, ranked by ICE as usual.

## Match the query (does the right page answer the right query?)

- **Query and page clusters, cannibalization** - Group queries by intent (service, route, product, informational, brand) and map each group to the page that ranks. Cannibalization = one query group split between two or more URLs of the same language, each ranking worse than one strong page would. Separate it from legitimate language versions. Note clusters with demand but no dedicated page. When a SERP source is `ok` (SerpApi, DataForSEO), check the page type Google shows for the 3-5 biggest non-brand clusters: a guide ranking where the results are category or product pages (or the reverse) is a page-type mismatch; cite the 10 result types with their date.
- **Content depth and freshness** - Does the ranking page answer the query fully (prices or price factors, timing, steps, documents, FAQ) for its intent? Thin, outdated (old dates, past-year rules), or machine-translated pages; language versions that are much thinner than the main one. Pages with impressions but low positions (11-30) are content candidates.
- **Internal links** - Do the money pages get links from the menu, home page and related articles with descriptive anchors? Orphan pages (in the sitemap, no internal links), links that still point to old URLs (redirects inside the site), breadcrumbs.

## Chosen in the results (do people pick the snippet?)

- **CTR vs position and snippets** - CTR by position band (1-3, 4-10, 11-20, 21+), brand and non-brand separately. Queries and pages with many impressions at positions 1-10 and almost no clicks: check the title (length, query words, the offer), description, language of the snippet versus the query, and what else is on that results page (ads, maps, marketplaces, AI overview). **Snippet language must match the page**: title and description in the language of `<html lang>` and of the URL (`/en/` page, English title); `site_facts.py page` reports a script signal (Ukrainian і/ї/є/ґ vs Russian ы/э/ъ/ё vs Latin) for the visible text and the title. Snippet copy goes into `detail.copy` as `{t, d, why}`, using only facts the page states. Targets in this lens are suggested benchmarks, not industry standards; say so.
- **Structured data** - Organization, BreadcrumbList, Article, Service or Product, LocalBusiness for offices. Valid in GSC Enhancements; language of names matches the page language. Existing FAQPage markup is harmless (note it as info), but do not recommend FAQPage or HowTo for a results-page benefit (see Dated search rules).
- **AI search visibility** - Can AI search crawlers reach the site? Check robots.txt and CDN/WAF rules per user agent and name the exact agent and what it governs (table in data-sources.md, "AI crawlers"): search crawlers (OAI-SearchBot, Claude-SearchBot, PerplexityBot) decide whether the site can be cited; training crawlers (GPTBot, ClaudeBot) and the Google-Extended token are a separate content-use decision. Google AI Overviews and AI Mode come from the normal Googlebot index and obey Googlebot rules and `nosnippet` / `max-snippet`, not Google-Extended. User-triggered fetchers (ChatGPT-User, Perplexity-User) may not follow robots.txt. AI Assistant sessions in GA4, GSC's AI features report if present. Are the key facts (services, routes, contacts, prices) stated in plain text that an answer engine can quote? Never claim a ranking in an AI answer you did not see.

## Authority and demand (does the web trust the site, and do people look for it?)

- **Backlinks and authority** - Referring domains, their relevance and trend, lost links, links to pages that now redirect or 404. Only with a backlink source (GSC Links report, Ahrefs, DataForSEO); without one, mark the source `no` and keep findings as hypotheses.
- **Brand vs non-brand demand** - Share of clicks and impressions from brand queries (company name, misspellings, transliterations) versus non-brand. A site that lives on brand clicks is invisible for new customers; a sudden brand drop is a business signal, not an SEO one. Write the brand regex you used into the report's "how" section. Cover every script and parent brand people type: Latin, Ukrainian and Russian spellings, transliterations and common misspellings, e.g. `(?i)acme|акме|akme|acme group` for a brand "Acme" with a parent "Acme Group".

## Multilingual and WordPress sites

- `<html lang>`, the URL language and the snippet language agree on every language version.
- The language switch keeps the current page (not the language home page); hreflang targets answer 200 and `x-default` is present.
- Every language has the same forms, phone and messenger links and calls to action.
- Rendered text has no raw shortcodes: grep for `\[[a-z_]+[^\]]*\]`.
- To claim that a page or topic is missing, grep the page sitemap (all languages) for its key nouns and say so.

## Dated search rules (checked 2026-11-29; re-check on each release)

- **FAQ rich results** are no longer shown in Google Search from 2026-05-07 (since 2023 they were limited to well-known government and health sites). Do not recommend FAQPage markup for a results-page benefit. Source: https://developers.google.com/search/updates (entries of 2026-05-08 and 2026-06-15).
- **HowTo rich results** are deprecated (2023). Do not recommend HowTo markup. Source: https://developers.google.com/search/blog/2023/08/howto-faq-changes
- **INP replaced FID** as a Core Web Vital on 2024-03-12. Use LCP, INP and CLS; never FID. Source: https://developers.google.com/search/blog/2023/05/introducing-inp
- **Google-Extended** controls Gemini training and grounding only; it does not affect Google Search inclusion or ranking, and AI Overviews follow Googlebot and snippet controls. Sources: https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers, https://developers.google.com/search/docs/appearance/ai-features
- **Confirmed Google updates**: check the Search Status Dashboard for the analysis window before attributing a drop to a site change.

`validate_audit.py` warns when a finding recommends FAQPage or HowTo or names FID.

## Search maturity stage (header strip)

Name the stage from evidence: 0 **Crawlable** (pages reachable, but not reliably indexed) -> 1 **Indexed** (pages in the index, few rankings) -> 2 **Ranking** (positions for non-brand queries, few clicks) -> 3 **Clicked** (non-brand clicks arrive, conversions unknown or low) -> 4 **Converting** (organic traffic brings tracked leads or sales). Weight the lenses by it: at stages 0-1 access lenses dominate; at 2 content, clusters and links; at 3 CTR and conversion tracking; at 4 authority and AI visibility. Work on a later stage than the evidence supports (link building while key pages are not indexed) is itself a finding.

## Where SEO ends

This skill stays on search. Pricing, positioning, funnels after the landing page, sales and retention belong to a product audit (the `product-lens-audit` skill): mention it as the next step in one line instead of auditing them here. Conversion tracking from organic traffic is in scope, because without it the stage cannot pass "Clicked".
