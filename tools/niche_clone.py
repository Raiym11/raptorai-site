#!/usr/bin/env python3
"""Новые нишевые страницы на основе готовой страницы клиники (public/ii-agent-dlya-kliniki.html).
Тексты клиники из tools/niche_pages.py (NICHES[0]) заменяются на тексты новой ниши из tools/niches_new.py.
Запуск: python3 tools/niche_clone.py [slug.html ...]  затем  python3 tools/footer_links.py"""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import niche_pages as NP
from niches_new import NEW, LEFTOVER
ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = NP.NICHES[0]
assert BASE["slug"] == "ii-agent-dlya-kliniki.html"
SRC = ROOT / "public" / BASE["slug"]

def rep(t, old, new, need=True):
    if old == new: return t
    n = t.count(old)
    if need and n == 0: sys.exit(f"не нашёл в странице клиники: {old[:80]!r}")
    return t.replace(old, new)

def build(n):
    t = SRC.read_text(encoding="utf-8")
    t = re.sub(r"<!--fsvc-->.*?<!--/fsvc-->", "", t, flags=re.S)
    b = BASE
    for k in ("shw", "tabs", "panes", "faq", "benefits"):
        assert len(n[k]) == len(b[k]), f"{n['slug']}: {k} должно быть {len(b[k])} шт."
    # FAQ JSON-LD целиком
    faq_b, faq_n = b["faq"] + NP.FAQ_COMMON, n["faq"] + NP.FAQ_COMMON
    js = lambda f: json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in f]}, ensure_ascii=False)
    t = rep(t, js(faq_b), js(faq_n))
    # панели с перепиской: целые строки
    for pb, pn in zip(b["panes"], n["panes"]):
        t = rep(t, NP.pane_info(pb, b["who"], b["staff"]), NP.pane_info(pn, n["who"], n["staff"]))
    # вопросы
    for (qb, ab), (qn, an) in zip(b["faq"], n["faq"]):
        t = rep(t, f"<summary>{qb}</summary><p>{ab}</p>", f"<summary>{qn}</summary><p>{an}</p>")
    # сцены возможностей
    for (ib, nb, xb, sb), (i_n, nn, xn, sn) in zip(b["shw"], n["shw"]):
        t = rep(t, f'data-s="{sb}"', f'data-s="{sn}"')
        t = rep(t, f'<i class="{ib}"></i><b>{nb}</b><span>{xb}</span>', f'<i class="{i_n}"></i><b>{nn}</b><span>{xn}</span>')
    for (ib, nb, sb), (i_n, nn, sn) in zip(b["tabs"], n["tabs"]):
        t = rep(t, f'<i class="{ib}"></i><span><b>{nb}</b><small>{sb}</small></span>', f'<i class="{i_n}"></i><span><b>{nn}</b><small>{sn}</small></span>')
    t = rep(t, f'data-s0="{b["ba_s0"]}" data-s1="{b["ba_s1"]}"', f'data-s0="{n["ba_s0"]}" data-s1="{n["ba_s1"]}"')
    for x, y in zip(b["ba_metric"], n["ba_metric"]): t = rep(t, f"<b>{x}</b>" if x in (b["ba_metric"][0], b["ba_metric"][2]) else f"<span>{x}</span>", f"<b>{y}</b>" if x in (b["ba_metric"][0], b["ba_metric"][2]) else f"<span>{y}</span>")
    for x, y in zip(b["funnel"], n["funnel"]): t = rep(t, f"<span>{x}</span>", f"<span>{y}</span>", need=False)
    for x, y in zip(b["benefits"], n["benefits"]): t = rep(t, f"<span>{x}</span>", f"<span>{y}</span>")
    for key in ("title", "desc", "h1", "sub", "feat_h2", "feat_sub", "night", "agent_name"):
        t = rep(t, b[key], n[key])
    for key in ("crumb", "name"):  # короткие строки: могли уже замениться внутри title/desc
        t = rep(t, b[key], n[key], need=False)
    t = rep(t, "под процессы именно вашей клиники", "под процессы именно " + n.get("yours", "вашего бизнеса"))
    t = rep(t, b["slug"], n["slug"])
    left = [w for w in LEFTOVER if w.lower() in re.sub(r"<[^>]+>", " ", t).lower()]
    if left: sys.exit(f"{n['slug']}: остались слова от клиники: {left}")
    return t

def main():
    only = set(sys.argv[1:])
    for n in NEW:
        if only and n["slug"] not in only: continue
        (ROOT / "public" / n["slug"]).write_text(build(n), encoding="utf-8")
        print("ok", n["slug"])

if __name__ == "__main__":
    main()
