#!/usr/bin/env python3
"""Блог в стиле главной: статьи (public/ и queue/) и список статей blog.html.
Шапка, подвал, форма заявки, чат и cookie берутся из public/index.html, текст статьи - из самой статьи.
Можно запускать сколько угодно раз: статья хранит свои данные в <!--post-meta ...--> и <!--body-->...<!--/body-->.
Порядок после правки index.html: ... python3 tools/blog_v3.py; python3 tools/related.py
Статьи из make_post.py (старый шаблон) переводятся этим же скриптом."""
import glob, html, json, os, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import niche_v3 as V

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUB, Q = ROOT / "public", ROOT / "queue"
SITE = "https://www.raptorai.ru/"
CSS = '<link rel="stylesheet" href="/css/niche.css?v=7">\n<link rel="stylesheet" href="/css/pages.css?v=10">\n<link rel="stylesheet" href="/css/blog.css?v=2">\n'


def g(p, s, default=""):
    m = re.search(p, s, re.S)
    return m.group(1) if m else default


def balanced_div(s, start):
    depth = 0
    for m in re.finditer(r"<(/?)div\b[^>]*>", s[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return start + m.end()
    raise ValueError("unbalanced div")


def parse(s, fn):
    """Достаёт данные статьи из старого или уже нового оформления."""
    meta = g(r"<!--post-meta (\{.*?\})-->", s)
    if meta:
        d = json.loads(meta)
        d["body"] = g(r"<!--body-->(.*?)<!--/body-->", s)
        return d
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    i = s.index('<div class="article-body">')
    end = balanced_div(s, i)
    body = s[i + len('<div class="article-body">'):end - len("</div>")]
    body = re.sub(r"<!--rel-->.*?<!--/rel-->", "", body, flags=re.S).strip()
    tagblock = g(r'<div class="article-tag">(.*?)</div>', s)
    spans = re.findall(r'<span><i class="fa-regular fa-(?:calendar|clock)"[^>]*></i>(.*?)</span>', g(r'<div class="article-meta">(.*?)</div>', s))
    return {
        "fn": fn,
        "title": html.unescape(re.sub(r"<[^>]+>", "", g(r"<h1[^>]*>(.*?)</h1>", s))).strip(),
        "head_title": html.unescape(g(r"<title>(.*?)</title>", s)).strip(),
        "desc": html.unescape(g(r'<meta name="description" content="([^"]*)"', s)),
        "pub": g(r'<meta property="article:published_time" content="([^"]*)"', s),
        "icon": g(r'fa-solid (fa-[a-z0-9-]+)', tagblock, "fa-newspaper"),
        "tag": html.unescape(re.sub(r"<[^>]+>", "", tagblock)).strip(),
        "date": html.unescape(spans[0]).strip() if spans else "",
        "mins": html.unescape(spans[1]).strip() if len(spans) > 1 else "",
        "ld": [json.loads(x) for x in lds],
        "body": body,
    }


def head(src, d):
    h = src[:src.index("</head>")]
    h = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", h, flags=re.S)
    h = re.sub(r"<!-- Schema.org structured data -->\s*", "", h)
    url = SITE + d["fn"]
    h = re.sub(r"<title>.*?</title>", f"<title>{html.escape(d['head_title'])}</title>", h, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{html.escape(d["desc"])}"', h)
    for p in ("og:title", "twitter:title"):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % p, r"\g<1>" + html.escape(d["title"]).replace("\\", "\\\\"), h)
    for p in ("og:description", "twitter:description"):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % p, r"\g<1>" + html.escape(d["desc"]).replace("\\", "\\\\"), h)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*', r"\g<1>" + url, h)
    h = re.sub(r'(<meta property="og:type" content=")[^"]*', r"\g<1>article", h)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', r"\g<1>" + url, h)
    if d.get("pub"):
        h += f'<meta property="article:published_time" content="{d["pub"]}">\n'
    h += "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in d.get("ld", []))
    meta = {k: v for k, v in d.items() if k != "body"}
    h += f"<!--post-meta {json.dumps(meta, ensure_ascii=False).replace('-->', '--&gt;')}-->\n" + CSS
    return h + "</head>"


def shell_parts(src):
    body_start = src[src.index("<body"):src.index('<main id="main">')]
    for a in ("services", "packages", "pain", "calc", "companies", "cases", "how", "testimonials", "faq"):
        body_start = body_start.replace(f'href="#{a}"', f'href="/#{a}"')
    tail = src[src.index("</main>"):]
    return body_start, tail


def contact(src, num):
    ct = V.section(src, "contact")
    return re.sub(r'(<div class="ct-info"><div class="sh-n">)\d+', r"\g<1>%02d" % num, ct)


def post_page(src, d):
    body_start, tail = shell_parts(src)
    meta_line = " · ".join(x for x in (d.get("date"), d.get("mins")) if x)
    hero = (f'<section class="hero pg-hero bl-hero" id="top-hero"><div class="wrap"><div class="hero-panel pg-panel">'
            f'<p class="hero-chip nx-crumb"><a href="/">RaptorAI</a> / <a href="/blog.html">Блог</a> / {html.escape(d["tag"])}</p>'
            f'<h1>{html.escape(d["title"])}</h1>'
            f'<p class="bl-meta"><i class="fa-solid {d["icon"]}"></i> {html.escape(d["tag"])}<span>{html.escape(meta_line)}</span></p>'
            f'</div></div></section>')
    art = (f'<section class="s bl-s" id="statya"><div class="wrap bl-wrap"><article class="bl-art">'
           f'<div class="article-body"><!--body-->{d["body"]}<!--/body--></div>'
           f'<div class="bl-cta"><b>Хотите так же у себя?</b><span>Расскажите о задаче, и мы назовём точную цену и срок до начала работы.</span>'
           f'<a href="#contact" class="btn btn-ink">Получить расчёт</a></div>'
           f'<p class="tg-cta"><i class="fa-brands fa-telegram"></i> Больше разборов и кейсов в нашем '
           f'<a href="https://t.me/raptorai_official" target="_blank" rel="noopener">Телеграм-канале</a>.</p>'
           f'<a href="/blog.html" class="bl-back">← Все статьи</a></article></div></section>')
    main = '<main id="main">\n' + "\n".join([hero, art, contact(src, 1)]) + "\n"
    return head(src, d) + "\n" + body_start + main + tail


def blog_index(src):
    p = PUB / "blog.html"
    old = p.read_text(encoding="utf-8")
    i = old.index('<div class="post-list">')
    cards = old[i + len('<div class="post-list">'):balanced_div(old, i) - len("</div>")]
    d = {"fn": "blog.html", "title": "Блог об ИИ-агентах и автоматизации бизнеса",
         "head_title": html.unescape(g(r"<title>(.*?)</title>", old)).strip(),
         "desc": html.unescape(g(r'<meta name="description" content="([^"]*)"', old)),
         "ld": [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', old, re.S)]}
    h = head(src, d)
    h = re.sub(r"<!--post-meta .*?-->\n", "", h, flags=re.S)
    h = h.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="website">')
    body_start, tail = shell_parts(src)
    hero = (f'<section class="hero pg-hero" id="top-hero"><div class="wrap"><div class="hero-panel pg-panel">'
            f'<p class="hero-chip nx-crumb"><a href="/">RaptorAI</a> / Блог</p>'
            f'<h1>Блог об ИИ-агентах и&nbsp;автоматизации бизнеса</h1>'
            f'<p class="hero-sub">Разборы, кейсы и практические гайды: что автоматизировать, сколько это стоит и как выбрать решение.</p>'
            f'</div></div></section>')
    lst = (f'<section class="s" id="stati"><div class="wrap bl-wrap-wide"><div class="post-list">{cards}</div></div></section>')
    main = '<main id="main">\n' + "\n".join([hero, lst, contact(src, 1)]) + "\n"
    p.write_text(h + "\n" + body_start + main + tail, encoding="utf-8")
    print("blog.html: карточек", cards.count('class="post-card"'))


def run(paths=None):
    src = (PUB / "index.html").read_text(encoding="utf-8")
    src = re.sub(r"<!--fsvc-->.*?<!--/fsvc-->", "", src, flags=re.S)
    files = paths or sorted(glob.glob(str(PUB / "blog-*.html")) + glob.glob(str(Q / "blog-*.html")))
    for f in files:
        s = open(f, encoding="utf-8").read()
        d = parse(s, os.path.basename(f))
        open(f, "w", encoding="utf-8").write(post_page(src, d))
    print("blog_v3: статей", len(files))
    if not paths:
        blog_index(src)


if __name__ == "__main__":
    run(sys.argv[1:] or None)
