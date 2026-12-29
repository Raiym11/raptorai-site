#!/usr/bin/env python3
"""Страницы услуг (ниши) в стиле главной.
Общие части (head, шапка, процесс, отзывы, форма, подвал, чат, cookie, скрипты) берутся из public/index.html,
тексты ниш - из tools/niche_pages.py (NICHES) и tools/niches_new.py (NEW).
Запуск: python3 tools/niche_v3.py [slug.html ...]   затем: python3 tools/footer_links.py
"""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import niche_pages as NP
from niches_new import NEW
from core_pages import CORE
from models_pages import MODELS
from kz_pages import KZ
from niches_w3 import W3

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUB = ROOT / "public"
SITE = "https://www.raptorai.ru/"
ALL = NP.NICHES + NEW + W3 + CORE + MODELS  # KZ (tools/kz_pages.py) - для будущего сайта на .kz, на raptorai.ru не публикуем
from ex4 import EX4
from page_cases import PAGE_CASES  # 4-й уникальный пример на каждую страницу
for _n in ALL:
    if _n["slug"] in EX4 and len(_n["panes"]) < 4:
        _t, _p = EX4[_n["slug"]]
        _n["tabs"] = list(_n["tabs"]) + [_t]
        _n["panes"] = list(_n["panes"]) + [_p]
PARENT = ("ai-agent-dlya-biznesa.html", "ИИ-агент для бизнеса")

TOP = [(n["slug"], n["crumb"]) for n in CORE + MODELS]
RELATED = TOP[:3] + [(n["slug"], n["crumb"]) for n in NP.NICHES + NEW + W3] + [
    ("vnedrenie-ii-v-biznes.html", "Внедрение ИИ в бизнес"), ("raptor-guard.html", "Raptor Guard")]


def hero_vis(n, hero_pane, who):
    """Картинка в hero, если файл уже лежит в public/assets/hero/<slug>.webp, иначе чат-карточка."""
    img = ROOT / "public/assets/hero" / n["slug"].replace(".html", ".webp")
    if img.exists():
        return (f'<div class="hero-vis nx-hero-img"><img src="assets/hero/{img.name}" alt="{html.escape(n["name"])} - RaptorAI" '
                f'width="1200" height="1200" fetchpriority="high" decoding="async"></div>')
    return f'<div class="hero-vis nx-anim nx-hero-chat">{chat_card(n["agent_name"], msgs_html(hero_pane["msgs"], who))}</div>'


def related_for(slug):
    pool = TOP + [("vnedrenie-ii-v-biznes.html", "Внедрение ИИ в бизнес")] if slug in dict(TOP) else RELATED
    return [r for r in pool if r[0] != slug][:9]


TOOLS = "".join(f'<img src="assets/logos/{f}" alt="{a}" title="{a}" width="28" height="28" loading="lazy">' for f, a in (
    ("telegram.png", "Телеграм"), ("max.webp", "Max"), ("n8n.png", "n8n"), ("chatgpt.png", "ChatGPT"), ("claude.png", "Claude"), ("gemini.png", "Gemini")))


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def section(src, sid):
    m = re.search(r'<section[^>]*\bid="%s"[^>]*>' % sid, src)
    assert m, sid
    end = src.index("</section>", m.end()) + len("</section>")
    return src[m.start():end]


def renumber(sec, n):
    return re.sub(r'<div class="sh-n">\d+</div>', f'<div class="sh-n">{n:02d}</div>', sec, count=1)


def sh(n, title, sub):
    return f'<header class="sh"><div class="sh-n">{n:02d}</div><h2>{title}</h2><p>{sub}</p></header>'


def msgs_html(msgs, who):
    out = []
    for role, text, voice in msgs:
        if voice:
            out.append(f'<div class="nx-m v"><i class="fa-solid fa-microphone"></i> Голосовое {voice}</div>'
                       f'<div class="nx-sys"><i class="fa-solid fa-wave-square"></i>{html.escape(text.strip("«»"))}</div>')
        else:
            out.append(f'<div class="nx-m {"u" if role == "u" else "b"}">{html.escape(text)}</div>')
    return "".join(out)


def chat_card(name, inner, attrs=""):
    return (f'<div class="nx-chat"{attrs}><div class="nx-chat-h"><img src="assets/logos/raptor-sq.webp" alt="" width="36" height="36">'
            f'<div><b>{html.escape(name)}</b><small>в работе</small></div></div><div class="nx-msgs">{inner}</div></div>')


def faqs(n):
    have = {q for q, _ in n["faq"]}
    return n["faq"] + [x for x in NP.FAQ_COMMON if x[0] not in have and not n.get("no_common")]


def parent(n):
    return n.get("parent", PARENT)


def crumbs(n, url):
    items = [("RaptorAI", SITE)] + ([(parent(n)[1], SITE + parent(n)[0])] if parent(n) else []) + [(n["crumb"], url)]
    return [{"@type": "ListItem", "position": i + 1, "name": a, "item": b} for i, (a, b) in enumerate(items)]


def head(src, n):
    h = src[:src.index("</head>")]
    h = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", h, flags=re.S)
    h = re.sub(r"<!-- Schema.org structured data -->\s*", "", h)
    url = SITE + n["slug"]
    title, desc = n["title"], n["desc"]
    h = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", h, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{html.escape(desc)}"', h)
    for p in ("og:title", "twitter:title"):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % p, r"\g<1>" + html.escape(title.split(" | ")[0]), h)
    for p in ("og:description", "twitter:description"):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % p, r"\g<1>" + html.escape(desc), h)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*', r"\g<1>" + url, h)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', r"\g<1>" + url, h)
    faq = faqs(n)
    ld = [
        {"@context": "https://schema.org", "@type": "Service", "name": n["name"], "serviceType": n["name"], "description": desc,
         "url": url, "provider": {"@type": "ProfessionalService", "@id": SITE + "#organization", "name": "RaptorAI", "url": SITE},
         "areaServed": n.get("area", ["RU", "KZ"]), "offers": {"@type": "Offer", "price": n.get("price_num", "15000"), "priceCurrency": n.get("currency", "RUB"), "url": url}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": crumbs(n, url)},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
    ]
    h += "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    h += '<link rel="stylesheet" href="/css/niche.css?v=7">\n'
    if n.get("showcase"):
        h += f'<link rel="stylesheet" href="{n["showcase"]["css"]}">\n'
    return h + "</head>"


DEFAULTS = {"ba_metric": ("Клиент ушёл", "не дождался ответа", "Заявка", "в CRM в том же диалоге"),
            "funnel": ("Все обращения", "Целевые", "Готовы купить", "Менеджер получает только готовых"),
            "night": "Отвечает, когда менеджеры спят"}


def crumb_html(n):
    if parent(n):
        return f'<a href="/{parent(n)[0]}">{parent(n)[1]}</a> / {html.escape(n["crumb"])}'
    return f'<a href="/">RaptorAI</a> / {html.escape(n["crumb"])}'


def build(n, src):
    n = {**n, **{k: v for k, v in DEFAULTS.items() if not n.get(k)}}
    body_start = src[src.index("<body"):src.index('<main id="main">')]
    # якоря главной, которых нет на этой странице, ведут на главную
    for a in ("services", "packages", "pain", "calc", "companies"):
        body_start = body_start.replace(f'href="#{a}"', f'href="/#{a}"')
    tail = src[src.index("</main>"):]
    tail = tail.replace("</body>", '<script src="/js/niche.js?v=2" defer></script>\n</body>', 1)
    if n.get("showcase", {}).get("js"):
        tail = tail.replace("</body>", f'<script src="{n["showcase"]["js"]}" defer></script>\n</body>', 1)

    who, staff = n["who"], n["staff"]
    h1 = strip_tags(n["h1"])
    hero_pane = n["panes"][0]
    hero = (f'<section class="hero" id="top-hero"><div class="wrap"><div class="hero-panel"><div class="hero-grid">'
            f'<div class="hero-txt"><p class="hero-chip nx-crumb">{crumb_html(n)}</p>'
            f'<h1>{html.escape(h1)}</h1><p class="hero-sub">{html.escape(n["sub"])}</p>'
            f'<div class="hero-btns"><a href="#contact" class="btn btn-ink">Получить расчёт за 1 минуту</a>'
            f'<a href="#examples" class="btn btn-line">{html.escape(n.get("btn2", "Примеры диалогов"))}</a></div>'
            f'<p class="hero-price"><b>{n.get("price_txt", "от 15 000 ₽")}</b><span>цена и срок до старта</span></p>'
            f'<div class="nx-tools"><span>Работаем с</span>{TOOLS}</div></div>'
            f'{hero_vis(n, hero_pane, who)}'
            f'</div></div></div>')
    facts = re.search(r'<div class="wrap"><ul class="facts">.*?</ul></div>', src, re.S).group(0)
    hero += facts + "</section>"
    stats = re.search(r'<section class="stats-band".*?</section>', src, re.S).group(0)
    stats_html = stats
    s_short = (f'<section class="nx-ans-s" aria-label="Коротко"><div class="wrap"><div class="nx-ans">'
               f'<p class="nx-ans-t"><b>Коротко:</b> {html.escape(n.get("answer") or n.get("short") or n["desc"])}</p>'
               f'<ul><li><span>Цена</span>{n.get("price_txt", "от 15 000 ₽")}</li><li><span>Запуск</span>3-7 дней</li>'
               f'<li><span>Гарантия</span>30 дней</li><li><span>Оплата</span>50% / 50%</li></ul></div></div></section>')
    hero += "\n" + s_short + "\n" + stats_html

    num = 1
    caps = "".join(
        f'<button type="button" class="nx-cap-i" data-s="{html.escape(scene)}" aria-pressed="false"><i class="{icon}"></i>'
        f'<b>{html.escape(name)}</b><span>{html.escape(text)}</span></button>' for icon, name, text, scene in n["shw"])
    s_caps = (f'<section class="s" id="features"><div class="wrap">'
              f'{sh(num, strip_tags(n["feat_h2"]), html.escape(n["feat_sub"]))}'
              f'<div class="nx-cap"><div class="nx-cap-list">{caps}</div>'
              f'<div class="nx-cap-demo nx-anim">{chat_card(n["agent_name"], "")}</div></div></div></section>')
    num += 1
    s_show = ""
    if n.get("showcase"):
        sc = n["showcase"]
        blk = (ROOT / "tools/blocks" / sc["file"]).read_text(encoding="utf-8")
        s_show = (f'<section class="s s-2" id="primery"><div class="wrap">{sh(num, html.escape(sc["h2"]), html.escape(sc["sub"]))}</div>'
                  f'<div class="wrap cl-wide">{blk}</div></section>')
        num += 1
    a, b, c, d = n["ba_metric"]
    s_ba = (f'<section class="s s-2" id="compare"><div class="wrap">'
            f'{sh(num, html.escape(n.get("ba_h2", "Один вопрос: бот с кнопками и ИИ-агент")), html.escape(n.get("ba_sub", "Обычный бот отвечает по шаблону и теряет клиента. ИИ-агент понимает вопрос своими словами и доводит до результата.")))}'
            f'<div class="nx-ba"><div class="nx-ba-c"><h3>{html.escape(n.get("ba_l0", "Бот с кнопками"))} <em>было</em></h3>'
            f'<div class="nx-chat"><div class="nx-msgs" data-nx-scene="{html.escape(n["ba_s0"])}"></div></div>'
            f'<p class="nx-ba-m"><b>{html.escape(a)}</b>{html.escape(b)}</p></div>'
            f'<div class="nx-ba-c ok"><h3>{html.escape(n.get("ba_l1", "ИИ-агент RaptorAI"))} <em>стало</em></h3>'
            f'<div class="nx-chat"><div class="nx-msgs" data-nx-scene="{html.escape(n["ba_s1"])}"></div></div>'
            f'<p class="nx-ba-m"><b>{html.escape(c)}</b>{html.escape(d)}</p></div></div></div></section>')
    num += 1
    cards = []
    for (icon, tname, tsmall), p in zip(n["tabs"], n["panes"]):
        lines = []
        for role, text, voice in p["msgs"]:
            sp = html.escape(p.get("who", who) if role == "u" else "Агент")
            if voice:
                lines.append(f'<p><b>{sp}:</b> <i class="fa-solid fa-microphone"></i> голосовое {voice}<small>{html.escape(text)}</small></p>')
            else:
                lines.append(f'<p><b>{sp}:</b> {html.escape(text)}</p>')
        fn = f'<p class="nx-ex-fn">{html.escape(p["fn"])}</p>' if p.get("fn") else ""
        cards.append(f'<article class="nx-ex-c"><div class="nx-ex-t"><i class="{icon}"></i>{html.escape(tname)} · {html.escape(tsmall)}</div>'
                     f'<h3>{html.escape(p["h3"])}</h3><div class="nx-ex-d">{"".join(lines)}</div>'
                     f'<div class="nx-ex-mgr"><b>{html.escape(staff)} получил:</b> {html.escape(p["mgr"])}</div>{fn}</article>')
    f1, f2, f3, f4 = n["funnel"]
    fun = (f'<div class="nx-fun"><div><b>100%</b>{html.escape(f1)}</div><div><b>→</b>{html.escape(f2)}</div>'
           f'<div><b>→</b>{html.escape(f3)}</div><div><b>{html.escape(n["night"])}</b>{html.escape(f4)}</div></div>')
    s_ex = (f'<section class="s s-ink" id="examples"><div class="wrap">'
            f'{sh(num, "Как это выглядит в работе", html.escape(n.get("ex_sub", "Примеры диалогов агента и то, что получает ваша команда. Переписка показана для примера, под ваш бизнес настраиваем отдельно.")))}'
            f'<div class="nx-ex">{"".join(cards)}</div>{fun}</div></section>')
    num += 1
    s_cases = renumber(section(src, "cases"), num)
    if n["slug"] in PAGE_CASES:
        pc = PAGE_CASES[n["slug"]]
        arts = re.findall(r'<article class="case".*?</article>', s_cases, re.S)
        own = pc["cards"]
        rest = [x for x in arts if not any(k in x for k in pc.get("drop", []))]
        new = own + rest[:max(0, 4 - len(own))]
        new = [re.sub(r'<span class="case-n">\d+</span>', f'<span class="case-n">{i+1:02d}</span>', x, count=1) for i, x in enumerate(new)]
        s_cases = s_cases.replace("".join(arts), "".join(new), 1)
        for _a, _b in pc.get("replace", []):
            s_cases = s_cases.replace(_a, _b)
        if pc.get("demo"):
            s_cases = s_cases.replace("<h2>Реальные результаты</h2>", "<h2>Примеры решений и демо-сценарии</h2>", 1)
            s_cases = s_cases.replace("Примеры систем, которые мы построили и которые работают прямо сейчас.",
                                      "Реальные проекты и демо-сценарии с расчётом: как это может работать в вашем бизнесе.", 1)
    num += 1
    s_how = renumber(section(src, "how"), num)
    num += 1
    s_price = (f'<section class="s s-2" id="price"><div class="wrap">'
               f'{sh(num, "Сколько стоит", "Цену и срок называем до начала работы и фиксируем в смете.")}'
               f'<div class="nx-price"><div><p class="p">{n.get("price_txt", "от 15 000 ₽")}<small>/ проект</small></p>'
               f'<p>{html.escape(n.get("start") or ("Стартовый вариант: " + n["name"] + " на одном канале с вашей базой знаний."))} '
               f'Когда увидите результат, расширим систему под остальные задачи.</p>'
               f'<div class="btns"><a href="#contact" class="btn btn-ink">Получить расчёт</a><a href="/#packages" class="btn btn-line">Все пакеты</a></div></div>'
               f'<ul><li>Запуск за 3-7 дней</li><li>Цена фиксируется в смете до старта</li><li>Работает без VPN, данные под защитой</li>'
               f'<li>30 дней гарантии после запуска</li><li>Поддержка Raptor Guard по желанию</li></ul></div></div></section>')
    num += 1
    s_rev = renumber(section(src, "testimonials"), num)
    num += 1
    faq = faqs(n)
    s_faq = (f'<section class="s" id="faq"><div class="wrap">'
             f'{sh(num, "Частые вопросы", "Коротко о том, что обычно спрашивают перед началом работы.")}'
             f'<div class="faq">{"".join(f"<details class=\"faq-item\"><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in faq)}</div>'
             f'</div></section>')
    num += 1
    rel = related_for(n["slug"])
    s_rel = (f'<section class="s s-2" id="related"><div class="wrap">'
             f'{sh(num, "Другие решения", "ИИ-агенты и автоматизация под другие задачи и отрасли.")}'
             f'<div class="nx-rel">{"".join(f"<a href=\"/{u}\">{html.escape(t)}</a>" for u, t in rel)}</div></div></section>')
    num += 1
    s_ct = renumber(section(src, "contact").replace('<div class="sh-n">', '<div class="sh-n">', 1), num)
    s_ct = re.sub(r'(<div class="ct-info"><div class="sh-n">)\d+', r"\g<1>%02d" % num, s_ct)

    main = '<main id="main">\n' + "\n".join([hero, s_caps, s_show, s_ba, s_ex, s_cases, s_how, s_price, s_rev, s_faq, s_rel, s_ct]) + "\n"
    return head(src, n) + "\n" + body_start + main + tail


def main():
    src = (PUB / "index.html").read_text(encoding="utf-8")
    src = re.sub(r"<!--fsvc-->.*?<!--/fsvc-->", "", src, flags=re.S)
    only = set(sys.argv[1:])
    for n in ALL:
        if only and n["slug"] not in only:
            continue
        (PUB / n["slug"]).write_text(build(n, src), encoding="utf-8")
        print("ok", n["slug"])


if __name__ == "__main__":
    main()
