#!/usr/bin/env python3
"""Broken audit.json inputs must fail cleanly: errors, never tracebacks.

Usage: python tests/test_broken_inputs.py   (standard library only; exit 1 on a failure)
"""
import copy
import json
import pathlib
import sys

S = pathlib.Path(__file__).resolve().parent.parent / "plugins/seo-audit/skills/seo-audit"
sys.path.insert(0, str(S / "scripts"))
from validate_audit import validate  # noqa: E402
from build_report import build  # noqa: E402

BASE = json.loads((S / "assets/example-audit.en.json").read_text(encoding="utf-8"))
TEMPLATE = (S / "assets/report-template.html").read_text(encoding="utf-8")


def mut(**kw):
    a = copy.deepcopy(BASE)
    for k, v in kw.items():
        if v is ...:
            a.pop(k, None)
        else:
            a[k] = v
    return a


CASES = {
    "lang injection": (mut(lang='en"><script>alert(1)</script>'), "lang"),
    "lang unsupported": (mut(lang="de"), "lang"),
    "lenses missing": (mut(lenses=...), "lenses"),
    "lenses empty": (mut(lenses=[]), "lenses"),
    "lenses [null]": (mut(lenses=[None]), "lenses[0]"),
    "ops [null]": (mut(ops=[None]), "ops[0]"),
    "sources [null]": (mut(sources=[None]), "sources[0]"),
    "kpis [null]": (mut(kpis=[None]), "kpis[0]"),
    "checks not a list": (mut(checks="x"), "checks"),
    "detail value null": (mut(detail={**BASE["detail"], "1": None}), "detail"),
    "glossary not an object": (mut(glossary=[1]), "glossary"),
    "glossary empty key": (mut(glossary={"": {"g": "x", "d": "y"}}), "glossary"),
    "text not an object": (mut(text=["x"]), "text"),
    "stage not an object": (mut(stage=3), "stage"),
    "bad audited date": (mut(audited="2026-99-99"), "audited"),
    "bad next_audit": (mut(next_audit="2026-99-99"), "next_audit"),
    "bad source date": (mut(sources=[{**BASE["sources"][0], "date": "2026-99-99"}] + BASE["sources"][1:]), "date"),
    "source id is a list": (mut(sources=[{**BASE["sources"][0], "id": ["a"]}] + BASE["sources"][1:]), "id"),
    "lens icon is a list": (mut(lenses=[{**BASE["lenses"][0], "i": ["idx"]}] + BASE["lenses"][1:]), "icon"),
    "kpis missing": (mut(kpis=...), "kpis"),
    "no leaks or funnel": (mut(leaks=..., funnel=...), "leaks"),
    "not an object": ([1, 2], "object"),
}

fails = 0
for name, (a, needle) in CASES.items():
    try:
        err, _ = validate(a)
    except Exception as e:  # a traceback is the bug
        print(f"FAIL {name}: {type(e).__name__}: {e}")
        fails += 1
        continue
    if not err or not any(needle in e for e in err):
        print(f"FAIL {name}: expected an error mentioning {needle!r}, got {err[:3]}")
        fails += 1

# Missing section headings only warn (the template drops the empty element).
err, warn = validate(mut(text={**BASE["text"], "matrixH": ""}))
if err or not any("matrixH" in w for w in warn):
    print(f"FAIL missing heading should warn, not error: {err[:3]}")
    fails += 1

# --force must not let lang reach the markup raw.
page = build(mut(lang='en"><script>alert(1)</script>'), TEMPLATE)
if 'lang="en\"><script>' in page or "alert(1)</script>" in page or '<html lang="en">' not in page:
    print("FAIL build_report puts an unsafe lang into <html lang>")
    fails += 1

print("OK" if not fails else f"{fails} failure(s)")
sys.exit(1 if fails else 0)
