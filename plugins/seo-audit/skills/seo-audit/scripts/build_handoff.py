#!/usr/bin/env python3
"""Turn an audit.json into a hands-off brief for AI agents.

Usage: python build_handoff.py audit.json [handoff.md] [--json tasks.json] [--force]

Default output names (shared by every skill of this family): handoff.md and
tasks.json next to audit.json. Older names (audit.handoff.md / .json) still work
when given explicitly.

The brief is plain Markdown with no design: context, constraints, decisions a
human must make, then one task per opportunity sorted by ICE (ids SEO-01,
SEO-02, ...), each with evidence, exact targets, steps, acceptance criteria,
dependencies, owner, risk and rollback; then measurement and open gaps.
It is built from the same audit.json as the HTML report, so the two never
disagree. Validates first (validate_audit.py). Standard library only.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from validate_audit import validate, normalize, ice, ranked_ids, resolve_dep  # noqa: E402


def plural_uk(n, one, few, many):
    """Ukrainian plural form for n: 1 рядок, 2 рядки, 5 рядків, 11 рядків, 21 рядок."""
    n = abs(int(n))
    if 11 <= n % 100 <= 14:
        return many
    return one if n % 10 == 1 else few if 2 <= n % 10 <= 4 else many


def pct(r):
    """Percent with 2 decimals below 1 %, 1 decimal below 10 %, else whole (same rule as the report)."""
    if r < 1:
        x = f"{r:.2f}"
    elif r < 10:
        x = f"{r:.1f}"
    else:
        x = f"{r:.0f}"
    return (x.rstrip("0").rstrip(".") if "." in x else x) + "%"


def count(lang, n, en_one, en_many, uk_forms):
    return f"{n} {plural_uk(n, *uk_forms) if lang == 'uk' else (en_one if n == 1 else en_many)}"


def plugin_version():
    try:
        with open(os.path.join(HERE, "..", "..", "..", ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            return json.load(f).get("version", "")
    except (OSError, ValueError):
        return ""

L = {
    "en": {
        "title": "Hands-off brief", "for": "For an AI agent (or a developer) implementing the fixes. Generated from audit.json by seo-audit; the human-readable report is built from the same file.",
        "how": "How to use this brief", "howList": [
            "Work through the tasks in order unless a dependency says otherwise; each task has an id you can reference in commits and PRs.",
            "Before acting on a task listed under \"Decisions for a human\", stop and ask.",
            "A task is done only when every acceptance criterion passes. Report which ones you verified and how.",
            "Evidence marked `hypothesis` must be confirmed first; if it is wrong, skip the task and say why.",
        ],
        "context": "Context", "constraints": "Constraints", "decisions": "Decisions for a human (before you start)",
        "tasks": "Tasks", "summary": "Task list", "id": "ID", "task": "Task", "owner": "Owner", "ice": "ICE", "dep": "Depends on",
        "goal": "Goal", "evidence": "Evidence", "targets": "Targets", "url": "URL / item", "now": "Now", "want": "Expected",
        "steps": "Steps", "accept": "Acceptance criteria", "metric": "Metric", "effort": "Effort", "risk": "Risk", "rollback": "Rollback",
        "human": "Needs a human decision", "hyp": "Hypothesis to test", "test": "Cheapest test", "thr": "Success threshold",
        "measure": "Measurement", "gaps": "Open gaps (not checked)", "sources": "Sources", "status": "Status", "note": "Note",
        "lens": "Lens", "type": "Type", "alt": "Alternatives considered", "pm": "Pre-mortem", "default": "Default if no answer", "copy": "Copy", "opt": "optimize", "ex": "explore", "none": "none", "period": "Data period",
        "launch": "Launch readiness", "ready": "READY to switch", "notReady": "NOT READY to switch", "candidate": "Candidate", "baseline": "Live today",
        "blockers": "Blockers (fix before the switch)", "prev": "Since the last audit", "finding": "Finding", "now2": "Now",
        "decided": "Decided by the owner - do not re-propose", "cost": "cost", "attach": "Attachments", "rows": "rows", "rerun": "Re-run on",
        "watch": "Leading indicator", "why": "why",
        "st": {"fixed": "fixed", "partial": "partial", "open": "still open", "new": "new", "na": "no longer applies", "decided": "decided"},
    },
    "uk": {
        "title": "Hands-off бриф", "for": "Для AI-агента (або розробника), що впроваджує виправлення. Згенеровано з audit.json скілом seo-audit; звіт для людей зібрано з того самого файлу.",
        "how": "Як користуватися брифом", "howList": [
            "Виконуйте задачі по черзі, якщо залежності не кажуть інакше; у кожної задачі є ID для комітів і PR.",
            "Перед задачею з розділу «Рішення для людини» зупиніться й запитайте.",
            "Задача виконана, лише коли пройдено всі критерії приймання. Напишіть, які перевірили й як.",
            "Доказ із позначкою `hypothesis` спершу підтвердьте; якщо він хибний — пропустіть задачу й поясніть чому.",
        ],
        "context": "Контекст", "constraints": "Обмеження", "decisions": "Рішення для людини (до початку роботи)",
        "tasks": "Задачі", "summary": "Список задач", "id": "ID", "task": "Задача", "owner": "Виконавець", "ice": "ICE", "dep": "Залежить від",
        "goal": "Мета", "evidence": "Докази", "targets": "Цілі", "url": "URL / об'єкт", "now": "Зараз", "want": "Має бути",
        "steps": "Кроки", "accept": "Критерії приймання", "metric": "Метрика", "effort": "Зусилля", "risk": "Ризик", "rollback": "Відкат",
        "human": "Потрібне рішення людини", "hyp": "Гіпотеза", "test": "Найдешевша перевірка", "thr": "Поріг успіху",
        "measure": "Вимірювання", "gaps": "Відкриті прогалини (не перевірено)", "sources": "Джерела", "status": "Статус", "note": "Примітка",
        "lens": "Лінза", "type": "Тип", "alt": "Розглянуті альтернативи", "pm": "Pre-mortem", "default": "Якщо відповіді немає", "copy": "Тексти", "opt": "оптимізація", "ex": "дослідження", "none": "немає", "period": "Період даних",
        "launch": "Готовність до запуску", "ready": "ГОТОВО до перемикання", "notReady": "НЕ ГОТОВО до перемикання", "candidate": "Кандидат", "baseline": "Живий сайт",
        "blockers": "Блокери (виправити до перемикання)", "prev": "Що змінилося з минулого аудиту", "finding": "Знахідка", "now2": "Зараз",
        "decided": "Вирішено власником - не пропонувати знову", "cost": "ціна", "attach": "Додатки", "rows": "рядків", "rerun": "Повторний аудит",
        "watch": "Ранній індикатор", "why": "чому",
        "st": {"fixed": "виправлено", "partial": "частково", "open": "досі відкрито", "new": "нове", "na": "неактуально", "decided": "вирішено"},
    },
}


def cell(s):
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ")


def task_ids(audit):
    """Order opportunities by ICE (stable for ties) and give them SEO-01... ids."""
    order = [j - 1 for j in ranked_ids(audit)]
    return {i + 1: f"SEO-{rank + 1:02d}" for rank, i in enumerate(order)}, order


def deps(audit, d, ids):
    """depends items -> task ids. Ints and "3" / "SEO-02" are coerced; anything unknown is kept as text with a warning."""
    out = []
    for x in d.get("depends") or []:
        r = resolve_dep(x, audit)
        if r is None:
            print(f"[WARN]  depends item {x!r} matches no opportunity; kept as text")
            out.append(str(x))
        else:
            out.append(ids[r])
    return out


def copy_line(c, t):
    if isinstance(c, dict):
        s = f"**{c.get('t', '')}**"
        if c.get("d"):
            s += f" / {c['d']}"
        if c.get("why"):
            s += f" ({t['why']}: {c['why']})"
        return s
    return str(c)


def build_tasks(audit):
    ids, order = task_ids(audit)
    ops, det, plans = audit.get("ops") or [], audit.get("detail") or {}, audit.get("plans") or {}
    tasks = []
    for i in order:
        o, oid = ops[i], i + 1
        d = det.get(str(oid), {})
        p = plans.get(str(oid), {})
        tasks.append({
            "id": ids[oid], "op": oid, "title": o["t"], "lens": o.get("ln", o.get("l")), "type": o.get("x"),
            "evidence_type": "observed" if o.get("ev") == "obs" else "hypothesis",
            "ice": ice(o), "I": o.get("I"), "C": o.get("C"), "E": o.get("E"), "key": o.get("key", ""),
            "owner": d.get("owner", ""), "depends": deps(audit, d, ids), "watch": d.get("watch", ""),
            "human": d.get("human", ""), "goal": p.get("h", ""), "evidence": d.get("why", ""),
            "targets": d.get("targets", []), "steps": d.get("steps", []), "accept": d.get("accept", []),
            "metric": d.get("metric", p.get("m", "")), "effort": d.get("effort", ""), "risk": d.get("risk", ""),
            "rollback": d.get("rollback", ""), "test": p.get("t", ""), "threshold": d.get("thr", ""),
            "alternatives": d.get("alt", []), "premortem": d.get("pm", ""), "copy": d.get("copy", []),
        })
    return tasks


def render_md(audit):
    t = L.get(audit.get("lang"), L["en"])
    h = audit.get("handoff") or {}
    tasks = build_tasks(audit)
    lang = audit.get("lang")
    out = [f"# {t['title']}: {audit.get('title', '')}", "", f"> {t['for']}", ""]

    la = audit.get("launch")
    if isinstance(la, dict) and la.get("candidate"):
        bl = la.get("blockers") or []
        out += [f"## {t['launch']}: {t['ready'] if la.get('ready') else t['notReady']}", "",
                f"- **{t['candidate']}:** {la.get('candidate')}", f"- **{t['baseline']}:** {la.get('baseline')}", ""]
        if bl:
            out += [f"**{t['blockers']}** - {count(lang, len(bl), 'blocker', 'blockers', ('блокер', 'блокери', 'блокерів'))}:", ""]
            out += [f"{n}. {b}" for n, b in enumerate(bl, 1)] + [""]

    out += [f"## {t['how']}", ""] + [f"{n}. {x}" for n, x in enumerate(t["howList"], 1)] + [""]

    ctx = [f"- **{k}:** {v}" for k, v in (h.get("context") or {}).items()]
    if h.get("period"):
        ctx.append(f"- **{t['period']}:** {h['period']}")
    if ctx:
        out += [f"## {t['context']}", ""] + ctx + [""]

    if h.get("constraints"):
        out += [f"## {t['constraints']}", ""] + [f"- {c}" for c in h["constraints"]] + [""]

    decisions = [x for x in tasks if x["human"]]
    if h.get("decisions") or decisions:
        out += [f"## {t['decisions']}", ""]
        for dd in h.get("decisions") or []:
            out.append(f"- **{dd.get('id', '')}** {dd.get('q', '')}" + (f" {t['default']}: {dd['default']}" if dd.get("default") else ""))
        for x in decisions:
            out.append(f"- **{x['id']}:** {x['human']}")
        out.append("")

    dec = audit.get("decisions") or []
    if dec:
        out += [f"## {t['decided']}", ""]
        out += [f"- **{d.get('id', '')}** {d.get('what', '')}" + (f" ({t['cost']}: {d['cost']})" if d.get("cost") else "") for d in dec] + [""]

    prev = audit.get("prev") or []
    if prev:
        out += [f"## {t['prev']}", "", f"| {t['id']} | {t['finding']} | {t['now2']} | {t['note']} |", "|---|---|---|---|"]
        out += [f"| {cell(r.get('id', n))} | {cell(r.get('t'))} | {t['st'].get(r.get('st'), r.get('st'))} | {cell(r.get('note', ''))} |"
                for n, r in enumerate(prev, 1)] + [""]

    out += [f"## {t['summary']}", "", f"| {t['id']} | {t['task']} | {t['owner']} | {t['ice']} | {t['dep']} |", "|---|---|---|---|---|"]
    for x in tasks:
        out.append(f"| {x['id']} | {cell(x['title'])} | {cell(x['owner'])} | {x['ice']} | {cell(', '.join(x['depends']) or '-')} |")
    out.append("")

    out += [f"## {t['tasks']}", ""]
    for x in tasks:
        out += [f"### {x['id']} · {x['title']}", ""]
        meta = [f"{t['lens']}: {x['lens']}", f"{t['type']}: {t.get(x['type'], x['type'])}", f"ICE {x['ice']} = {x['I']}×{x['C']}×{x['E']}",
                f"evidence: `{x['evidence_type']}`"]
        if x["owner"]:
            meta.append(f"{t['owner']}: {x['owner']}")
        if x["depends"]:
            meta.append(f"{t['dep']}: {', '.join(x['depends'])}")
        out += ["- " + " · ".join(meta), ""]
        if x["human"]:
            out += [f"**{t['human']}:** {x['human']}", ""]
        if x["goal"]:
            out += [f"**{t['goal']}:** {x['goal']}", ""]
        if x["evidence"]:
            out += [f"**{t['evidence']}:** {x['evidence']}", ""]
        if x["targets"]:
            out += [f"**{t['targets']}:**", "", f"| {t['url']} | {t['now']} | {t['want']} |", "|---|---|---|"]
            out += [f"| `{cell(g.get('url', ''))}` | {cell(g.get('now', ''))} | {cell(g.get('want', ''))} |" for g in x["targets"]]
            out.append("")
        if x["steps"]:
            out += [f"**{t['steps']}:**", ""] + [f"{n}. {s}" for n, s in enumerate(x["steps"], 1)] + [""]
        if x["copy"]:
            out += [f"**{t['copy']}:**", ""] + [f"- {copy_line(c, t)}" for c in x["copy"]] + [""]
        if x["accept"]:
            out += [f"**{t['accept']}:**", ""] + [f"- [ ] {a}" for a in x["accept"]] + [""]
        if x["alternatives"]:
            out += [f"**{t['alt']}:**", ""] + [f"- {s}" for s in x["alternatives"]] + [""]
        if x["premortem"]:
            out += [f"**{t['pm']}:** {x['premortem']}", ""]
        rows = [(t["metric"], x["metric"]), (t["thr"], x["threshold"]), (t["watch"], x["watch"]), (t["test"], x["test"]), (t["effort"], x["effort"]),
                (t["risk"], x["risk"]), (t["rollback"], x["rollback"])]
        out += [f"- **{k}:** {v}" for k, v in rows if v] + [""]

    if h.get("measurement"):
        out += [f"## {t['measure']}", ""] + [f"- {m}" for m in h["measurement"]] + [""]

    if audit.get("next_audit"):
        out += [f"**{t['rerun']}:** {audit['next_audit']}", ""]

    gaps = [c for c in audit.get("checks") or [] if c.get("st") == "nd"]
    if gaps:
        out += [f"## {t['gaps']}", ""] + [f"- {c['t']}" + (f": {c['note']}" if c.get("note") else "") for c in gaps] + [""]

    out += [f"## {t['sources']}", "", f"| {t['sources']} | {t['status']} | {t['note']} |", "|---|---|---|"]
    def snote(s):
        bits = [s.get("note", ""), s.get("period", "") or s.get("date", ""), s.get("via", ""), s.get("url", "")]
        return " · ".join(str(b) for b in bits if b)
    out += [f"| {cell(s.get('name'))} | {s.get('status')} | {cell(snote(s))} |" for s in audit.get("sources") or []]
    out.append("")

    att = audit.get("attachments") or []
    if att:
        out += [f"## {t['attach']}", ""]
        for a in att:
            rows = f" - {count(lang, a['rows'], 'row', 'rows', ('рядок', 'рядки', 'рядків'))}" if isinstance(a.get("rows"), int) else ""
            out.append(f"- **{a.get('name', '')}**: `{a.get('path', '')}`{rows}" + (f" - {a['note']}" if a.get("note") else ""))
        out.append("")
    return "\n".join(out)


def render_json(audit):
    """tasks.json: the shape shared by every skill of the family, plus seo-specific extras."""
    h = audit.get("handoff") or {}
    tasks = []
    for rank, x in enumerate(build_tasks(audit), 1):
        verify = [v for v in (x["threshold"], x["watch"]) if v]
        tasks.append({"id": x["id"], "title": x["title"], "priority": rank, "ice": x["ice"], "type": x["type"], "owner": x["owner"],
                      "depends_on": x["depends"], "steps": x["steps"], "accept": x["accept"], "verify": verify,
                      "evidence": x["evidence"], **{k: v for k, v in x.items() if k not in ("id", "title", "ice", "type", "owner", "steps", "accept", "evidence")}})
    out = {"skill": "seo-audit", "version": plugin_version(), "site": audit.get("site") or audit.get("title"),
           "audited": audit.get("audited", ""), "title": audit.get("title"), "lang": audit.get("lang")}
    if audit.get("launch"):
        out["launch"] = audit["launch"]
    out["tasks"] = tasks
    if audit.get("prev"):
        out["previous"] = audit["prev"]
    if audit.get("decisions"):
        out["decisions"] = audit["decisions"]
    out.update({"questions": h.get("decisions", []), "context": h.get("context", {}), "period": h.get("period"),
                "constraints": h.get("constraints", []), "measurement": h.get("measurement", []),
                "gaps": [c for c in audit.get("checks") or [] if c.get("st") == "nd"],
                "sources": audit.get("sources", []), "attachments": audit.get("attachments", []), "next_audit": audit.get("next_audit")})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audit")
    ap.add_argument("out", nargs="?", help="Markdown brief (default: handoff.md next to audit.json)")
    ap.add_argument("--json", help="also write the task list to this path (convention: tasks.json)")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    with open(a.audit, encoding="utf-8") as f:
        try:
            audit = json.load(f)
        except json.JSONDecodeError as e:
            print(f"[ERROR] not valid JSON: {e}")
            return 1
    err, warn = validate(audit)
    for w in warn:
        print("[WARN] ", w)
    for e in err:
        print("[ERROR]", e)
    if not isinstance(audit, dict):
        return 1
    if err and not a.force:
        print(f"Not built: {len(err)} error(s). Fix them or pass --force.")
        return 1
    audit = normalize(audit, lambda _m: None)  # --force: drop mistyped parts instead of crashing
    if not a.out:
        a.out = os.path.join(os.path.dirname(os.path.abspath(a.audit)), "handoff.md")
    md = render_md(audit)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Written {a.out} ({len(md.splitlines())} lines, {len(build_tasks(audit))} tasks)")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(render_json(audit), f, ensure_ascii=False, indent=1)
        print(f"Written {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
