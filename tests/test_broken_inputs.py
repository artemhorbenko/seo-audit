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
    "source note is a number": (mut(sources=[{**BASE["sources"][0], "note": 1}] + BASE["sources"][1:]), "note"),
    "source period is a number": (mut(sources=[{**BASE["sources"][0], "period": 1}] + BASE["sources"][1:]), "period"),
    "source without a name": (mut(sources=[{k: v for k, v in BASE["sources"][0].items() if k != "name"}] + BASE["sources"][1:]), "name"),
    "source url with user:password@": (mut(sources=[{**BASE["sources"][0], "url": "https://u:p@example.com/"}] + BASE["sources"][1:]), "credential"),
    "NaN value": (mut(x=float("nan")), "NaN"),
    "lens icon is a list": (mut(lenses=[{**BASE["lenses"][0], "i": ["idx"]}] + BASE["lenses"][1:]), "icon"),
    "kpis missing": (mut(kpis=...), "kpis"),
    "no leaks or funnel": (mut(leaks=..., funnel=...), "leaks"),
    "not an object": ([1, 2], "object"),
    "handoff.context a list": (mut(handoff={"context": ["bad"]}), "handoff.context"),
    "handoff.context value not str": (mut(handoff={"context": {"cms": 3}}), "handoff.context"),
    "handoff.constraints not strings": (mut(handoff={"constraints": [{"x": 1}]}), "handoff.constraints[0]"),
    "handoff.measurement a string": (mut(handoff={"measurement": "x"}), "handoff.measurement"),
    "handoff.decisions not objects": (mut(handoff={"decisions": ["x"]}), "handoff.decisions[0]"),
    "handoff.decisions missing q": (mut(handoff={"decisions": [{"id": "D1"}]}), "handoff.decisions[0].q"),
    "kpi label missing": (mut(kpis=[{**BASE["kpis"][0], "l": ""}]), "kpis[0].l"),
    "kpi label not a string": (mut(kpis=[{**BASE["kpis"][0], "l": 5}]), "kpis[0].l"),
    "kpis over 4": (mut(kpis=[BASE["kpis"][0]] * 5), "at most 4"),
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

# "<!--" or "</script>" in any text must keep the embedded JSON valid (JSON.parse) and inert.
import re  # noqa: E402
odd = mut(title="Fix <!-- this --> and </script><script>alert(1)</script>")
page = build(odd, TEMPLATE)
blk = re.search(r'<script type="application/json" id="audit">\n?(.*?)\n?</script>', page, re.S)
try:
    ok = json.loads(blk.group(1))["title"] == odd["title"] and "<!--" not in blk.group(1) and "</" not in blk.group(1)
except (ValueError, AttributeError):
    ok = False
if not ok:
    print("FAIL a '<!--' or '</script>' in audit text breaks the embedded JSON")
    fails += 1

# build_handoff --force on a mistyped handoff must render, not crash.
import subprocess, tempfile  # noqa: E402
with tempfile.TemporaryDirectory() as td:
    src = pathlib.Path(td) / "audit.json"
    src.write_text(json.dumps(mut(handoff={"context": ["bad"], "constraints": [1], "decisions": ["x"]})), encoding="utf-8")
    r = subprocess.run([sys.executable, str(S / "scripts/build_handoff.py"), str(src), str(pathlib.Path(td) / "h.md")],
                       capture_output=True, text=True)
    if r.returncode == 0 or "Traceback" in r.stderr:
        print(f"FAIL build_handoff should refuse a mistyped handoff cleanly: rc={r.returncode} {r.stderr[-200:]}")
        fails += 1
    r = subprocess.run([sys.executable, str(S / "scripts/build_handoff.py"), str(src), str(pathlib.Path(td) / "h.md"), "--force"],
                       capture_output=True, text=True)
    if r.returncode != 0 or "Traceback" in r.stderr:
        print(f"FAIL build_handoff --force crashed on a mistyped handoff: {r.stderr[-300:]}")
        fails += 1

print("OK" if not fails else f"{fails} failure(s)")
sys.exit(1 if fails else 0)
