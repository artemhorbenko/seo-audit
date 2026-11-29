# Evals

- `evals.json` - end-to-end scenarios: what the run must do (`expectations`) and must not do (`forbidden`). Run each in a fresh session with the plugin installed, then grade the result against the lists.
- `trigger-evals.json` - prompts that should and should not start the skill. With the skill-creator skill installed, ask it to run trigger evals on `plugins/seo-audit/skills/seo-audit` with this file.
- `results.md` - one row per run.

Every report must also pass the automatic checks:

```
python plugins/seo-audit/skills/seo-audit/scripts/validate_audit.py audit.json
python plugins/seo-audit/skills/seo-audit/scripts/check_report.py report.html
```

Real sites stay private: record the scenario and the scores here, not the site's name or data.

## Name clash with claude-seo

The claude-seo plugin also installs a skill named `seo-audit` ("Run a full-site SEO audit and return a scored, prioritized report"). The entries in `trigger-evals.json` with a `note` mentioning the clash check that our skill fires when the person wants Search Console evidence, a report plus `handoff.md` / `tasks.json`, launch readiness or a comparison with a previous `audit.json`, and stays out when they name the other plugin. Run them with both plugins installed.

## Plugin evals (`claude plugin eval`)

`plugins/seo-audit/evals/` holds three cases (no data connected, launch readiness, previous audit). Each grades that the skill fired, that the reply names the output files, and (LLM rubric) that no numbers were invented. Run from the repo root:

```
claude plugin eval plugins/seo-audit --allow-tools Write Edit Bash --runs 1
```

Results go to `plugins/seo-audit/evals/results/` (git-ignored).
