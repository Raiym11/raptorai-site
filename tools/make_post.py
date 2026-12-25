#!/usr/bin/env python3
"""Собирает статьи блога в queue/ из tools/posts_*.py (текст в упрощённой разметке) по шаблону tools/blog_tpl.html
и дописывает их в queue/schedule.json. Обложка: /assets/blog/<slug>-1.webp; пока её нет, publish.py уберёт картинку.
Разметка тела: абзацы через пустую строку, "## " заголовок, "- " пункт списка, "1. " нумерованный, [текст](/ссылка), **жирный**.
Запуск: python3 tools/make_post.py posts_jan"""
import html, importlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://www.raptorai.ru/"
MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', t)
    return t


def body_html(md, slug, title):
    out = [f'<figure><img src="/assets/blog/{slug}-1.webp" alt="{html.escape(title)}" width="1536" height="1024">'
           f'<figcaption>{html.escape(title)}</figcaption></figure>']
    for block in [b.strip() for b in md.strip().split("\n\n") if b.strip()]:
        lines = block.split("\n")
        if block.startswith("## "):
            out.append(f"<h2>{inline(block[3:])}</h2>")
        elif all(l.startswith("- ") for l in lines):
            out.append("<ul>" + "".join(f"<li>{inline(l[2:])}</li>" for l in lines) + "</ul>")
        elif all(re.match(r"\d+\. ", l) for l in lines):
            out.append("<ol>" + "".join(f"<li>{inline(re.sub(r'^\d+\. ', '', l))}</li>" for l in lines) + "</ol>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


def words(md):
    return len(re.sub(r"[#*\[\]()\-]", " ", md).split())


def main(mod_name):
    mod = importlib.import_module(mod_name)
    tpl = (ROOT / "tools/blog_tpl.html").read_text(encoding="utf-8")
    sched_p = ROOT / "queue/schedule.json"
    sched = json.loads(sched_p.read_text(encoding="utf-8"))
    have = {s["file"] for s in sched}
    for p in mod.POSTS:
        slug, fn = p["slug"], f'blog-{p["slug"]}.html'
        url = SITE + fn
        y, m, d = p["date"].split("-")
        mins = f'{max(4, round(words(p["body"]) / 170))} мин'
        ld1 = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "description": p["desc"],
               "datePublished": p["date"], "dateModified": p["date"], "image": f"{SITE}assets/og-image.png",
               "author": {"@type": "Organization", "name": "RaptorAI"}, "publisher": {"@type": "Organization", "name": "RaptorAI"},
               "mainEntityOfPage": url}
        ld2 = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "RaptorAI", "item": SITE},
            {"@type": "ListItem", "position": 2, "name": "Блог", "item": SITE + "blog.html"},
            {"@type": "ListItem", "position": 3, "name": p["title"], "item": url}]}
        rep = {"DESC": html.escape(p["desc"]), "TITLE": html.escape(p["title"]), "FN": fn, "PUB": p["date"],
               "LD1": json.dumps(ld1, ensure_ascii=False), "LD2": json.dumps(ld2, ensure_ascii=False),
               "ICON": p["icon"], "TAG": html.escape(p["tag"]), "DPUB": f"{int(d)} {MONTHS[int(m) - 1]} {y}",
               "MINS": mins, "BODY": body_html(p["body"], slug, p["title"])}
        out = tpl
        for k, v in rep.items():
            out = out.replace("{{" + k + "}}", v)
        assert "{{" not in out, fn
        (ROOT / "queue" / fn).write_text(out, encoding="utf-8")
        entry = {"date": p["date"], "file": fn, "title": p["title"], "tag": p["tag"], "icon": p["icon"], "card": p["card"], "mins": mins}
        sched = [s for s in sched if s["file"] != fn] + [entry]
        print("ok", fn, words(p["body"]), "слов", mins, "(новая)" if fn not in have else "(обновлена)")
    sched.sort(key=lambda s: s["date"])
    sched_p.write_text(json.dumps(sched, ensure_ascii=False, indent=1), encoding="utf-8")
    import blog_v3  # перевод в оформление сайта
    blog_v3.run([str(ROOT / "queue" / f'blog-{p["slug"]}.html') for p in mod.POSTS])


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "tools"))
    main(sys.argv[1] if len(sys.argv) > 1 else "posts_jan")
