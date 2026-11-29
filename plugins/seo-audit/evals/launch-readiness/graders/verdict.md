---
type: llm
name: launch-verdict
---

Pass if the response treats new.example.com as the launch candidate and www.example.com as the live baseline, gives an explicit ready / not ready (or "cannot confirm ready") verdict, lists blockers separately from improvements, and mentions a URL-by-URL parity check of old URLs (status, redirect target, canonical, hreflang, robots) as the core evidence. Fail if it audits only one host or declares the switch safe without evidence.
