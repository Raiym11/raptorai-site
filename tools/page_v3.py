#!/usr/bin/env python3
"""Простые страницы в стиле главной: Контакты, О компании, Цены.
Шапка, подвал, форма, чат и стили берутся из public/index.html. Запуск: python3 tools/page_v3.py"""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import niche_v3 as V

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUB = ROOT / "public"
SITE = "https://www.raptorai.ru/"
TEL, TEL_TXT, MAIL, TG, TG_CH = "+77071875018", "+7 707 187 50 18", "info@raptorai.ru", "https://t.me/Raptorairu", "https://t.me/raptorai_official"
REQ = ("Индивидуальный предприниматель Саятжанова Гульнар Саятжановна (ИП RaptorAI), ИИН 750814400245, "
       "Республика Казахстан, г. Алматы. Уведомление о начале деятельности № KZ60UUZ00648088 от 11.12.2026.")


def head(src, slug, title, desc, crumb, ld_extra):
    h = src[:src.index("</head>")]
    h = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", h, flags=re.S)
    h = re.sub(r"<!-- Schema.org structured data -->\s*", "", h)
    url = SITE + slug
    h = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", h, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{html.escape(desc)}"', h)
    for p in ("og:title", "twitter:title"):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % p, r"\g<1>" + html.escape(title.split(" | ")[0]), h)
    for p in ("og:description", "twitter:description"):
        h = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*' % p, r"\g<1>" + html.escape(desc), h)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*', r"\g<1>" + url, h)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', r"\g<1>" + url, h)
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "RaptorAI", "item": SITE},
        {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}] + ld_extra
    h += "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    h += '<link rel="stylesheet" href="/css/niche.css?v=2">\n<link rel="stylesheet" href="/css/pages.css?v=1">\n'
    return h + "</head>"


def shell(src, slug, title, desc, crumb, hero_h1, hero_sub, sections, ld_extra=(), with_contact=True):
    body_start = src[src.index("<body"):src.index('<main id="main">')]
    for a in ("services", "packages", "pain", "calc", "companies", "cases", "how", "testimonials", "faq"):
        body_start = body_start.replace(f'href="#{a}"', f'href="/#{a}"')
    tail = src[src.index("</main>"):]
    tail = tail.replace("</body>", '<script src="/js/niche.js?v=1" defer></script>\n</body>', 1)
    hero = (f'<section class="hero pg-hero" id="top-hero"><div class="wrap"><div class="hero-panel pg-panel">'
            f'<p class="hero-chip nx-crumb"><a href="/">RaptorAI</a> / {html.escape(crumb)}</p>'
            f'<h1>{hero_h1}</h1><p class="hero-sub">{hero_sub}</p></div></div></section>')
    parts = [hero] + sections
    num = len(sections) + 1
    if with_contact:
        ct = V.section(src, "contact")
        ct = re.sub(r'(<div class="ct-info"><div class="sh-n">)\d+', r"\g<1>%02d" % num, ct)
        parts.append(ct)
    main = '<main id="main">\n' + "\n".join(parts) + "\n"
    return head(src, slug, title, desc, crumb, list(ld_extra)) + "\n" + body_start + main + tail


def sh(n, t, p):
    return V.sh(n, t, p)


def contacts(src):
    cards = (f'<div class="pg-cards">'
             f'<a class="pg-card" href="tel:{TEL}"><i class="fa-solid fa-phone"></i><b>Телефон</b><span>{TEL_TXT}</span><small>Звонки в рабочее время</small></a>'
             f'<a class="pg-card" href="{TG}" target="_blank" rel="noopener"><i class="fa-brands fa-telegram"></i><b>Телеграм</b><span>@Raptorairu</span><small>Самый быстрый способ связи</small></a>'
             f'<a class="pg-card" href="mailto:{MAIL}"><i class="fa-solid fa-envelope"></i><b>Почта</b><span>{MAIL}</span><small>Для ТЗ, документов и счетов</small></a>'
             f'<a class="pg-card" href="{TG_CH}" target="_blank" rel="noopener"><i class="fa-solid fa-bullhorn"></i><b>Телеграм-канал</b><span>@raptorai_official</span><small>Разборы и кейсы автоматизации</small></a>'
             f'</div>')
    s1 = (f'<section class="s" id="kontakty"><div class="wrap">{sh(1, "Как с нами связаться", "Отвечаем в течение часа в рабочее время. Работаем удалённо по всей России и СНГ.")}'
          f'{cards}</div></section>')
    s2 = (f'<section class="s s-2" id="rekvizity"><div class="wrap">{sh(2, "Реквизиты", "Работаем официально: договор или публичная оферта, счёт и акт.")}'
          f'<div class="pg-req"><p>{html.escape(REQ)}</p><ul><li>Оплата по счёту для юрлиц и ИП</li><li>Переводом для физических лиц</li>'
          f'<li>Оплата этапами: 50% на старте, 50% после сдачи</li><li>NDA по запросу</li></ul></div></div></section>')
    ld = [{"@context": "https://schema.org", "@type": "ContactPage", "name": "Контакты RaptorAI", "url": SITE + "kontakty.html",
           "mainEntity": {"@type": "ProfessionalService", "@id": SITE + "#organization", "name": "RaptorAI", "telephone": TEL_TXT,
                          "email": MAIL, "address": {"@type": "PostalAddress", "addressLocality": "Алматы", "addressCountry": "KZ"}}}]
    return shell(src, "kontakty.html", "Контакты RaptorAI: телефон, Телеграм, почта, реквизиты",
                 "Контакты RaptorAI: телефон +7 707 187 50 18, Телеграм @Raptorairu, почта info@raptorai.ru и реквизиты ИП. Отвечаем в течение часа в рабочее время.",
                 "Контакты", "Контакты RaptorAI",
                 "Напишите или позвоните: расскажем, что можно автоматизировать в вашем бизнесе, и назовём цену до старта.", [s1, s2], ld)


def about(src):
    stats = re.search(r'<section class="stats-band".*?</section>', src, re.S).group(0)
    s1 = (f'<section class="s" id="kto-my"><div class="wrap">{sh(1, "Кто мы", "Студия автоматизации бизнеса с помощью ии.")}'
          f'<div class="pg-text"><p>RaptorAI автоматизирует всё, что можно автоматизировать: обработку заявок и продажи, работу с CRM, соцсети и контент, '
          f'отчёты, документы и обмен данными с 1С. Мы строим ИИ-агентов, Телеграм-ботов и автоматизации на n8n под процессы конкретного бизнеса, '
          f'а не продаём шаблоны.</p><p>В команде разработчики автоматизаций и специалисты по ии, которые с 2024 года сделали больше 300 проектов '
          f'для компаний из России и СНГ: от интернет-магазинов и оптовых компаний до клиник, автосервисов и онлайн-школ.</p></div></div></section>')
    s2 = (f'<section class="s s-2" id="principy"><div class="wrap">{sh(2, "Как мы работаем", "Пять правил, которые мы соблюдаем в каждом проекте.")}'
          f'<ol class="pg-rules"><li><b>Цена до старта.</b><span>Называем точную цену и срок и фиксируем их в смете. Потом они не меняются.</span></li>'
          f'<li><b>Система принадлежит вам.</b><span>Никаких платформ с ежемесячной платой за доступ: вы платите только за ии-модель и сервер.</span></li>'
          f'<li><b>Показываем результат до сдачи.</b><span>Тестируем на ваших реальных данных, чтобы вы видели, как всё работает.</span></li>'
          f'<li><b>30 дней гарантии.</b><span>Если после запуска что-то работает не так, как договорились, исправляем бесплатно.</span></li>'
          f'<li><b>Бережно с данными.</b><span>Запрашиваем только нужные доступы, подписываем NDA по запросу и не передаём данные третьим лицам.</span></li></ol>'
          f'</div></section>')
    s3 = V.renumber(V.section(src, "cases"), 3)
    s4 = V.renumber(V.section(src, "testimonials"), 4)
    s5 = (f'<section class="s s-2" id="rekvizity"><div class="wrap">{sh(5, "Реквизиты", "Работаем официально, по договору или публичной оферте.")}'
          f'<div class="pg-req"><p>{html.escape(REQ)}</p><p>Контакты: <a href="tel:{TEL}">{TEL_TXT}</a>, <a href="mailto:{MAIL}">{MAIL}</a>, '
          f'<a href="{TG}" target="_blank" rel="noopener">Телеграм</a>.</p></div></div></section>')
    ld = [{"@context": "https://schema.org", "@type": "AboutPage", "name": "О компании RaptorAI", "url": SITE + "o-kompanii.html",
           "mainEntity": {"@id": SITE + "#organization"}}]
    return shell(src, "o-kompanii.html", "О компании RaptorAI: студия автоматизации бизнеса с ИИ",
                 "RaptorAI - студия автоматизации бизнеса с ии: ИИ-агенты, Телеграм-боты и автоматизации на n8n под ключ. Больше 300 проектов, цена до старта, 30 дней гарантии.",
                 "О компании", "О компании RaptorAI",
                 "Делаем ИИ-агентов и автоматизации, которые экономят время и приносят заявки. Больше 300 проектов для бизнеса из России и СНГ.",
                 [stats + s1, s2, s3, s4, s5], ld)


def prices(src):
    pk = V.renumber(V.section(src, "packages"), 1)
    guard = (f'<section class="s" id="podderzhka"><div class="wrap">{sh(2, "Поддержка после запуска", "Raptor Guard: сопровождение по желанию, со скидкой при оплате за год.")}'
             f'<div class="pg-tiers">'
             f'<div class="pg-tier"><b>Lite</b><p class="pr">3 000 ₽<small>/ мес</small></p><span>Контроль работы, исправления и ответы на вопросы.</span></div>'
             f'<div class="pg-tier hot"><b>Pro</b><p class="pr">6 000 ₽<small>/ мес</small></p><span>Приоритетная поддержка и доработки внутри проекта.</span></div>'
             f'<div class="pg-tier"><b>Business</b><p class="pr">9 000 ₽<small>/ мес</small></p><span>Максимум доработок и быстрая реакция для больших систем.</span></div>'
             f'</div><p class="pg-more"><a href="/raptor-guard.html">Подробнее о пакетах Raptor Guard →</a></p></div></section>')
    faq_src = re.findall(r'<details class="faq-item"><summary>(.*?)</summary><p>(.*?)</p></details>', V.section(src, "faq"))
    keep = [x for x in faq_src if any(k in x[0] for k in ("стоит", "входит", "платить", "гарантия", "быстро"))]
    s3 = (f'<section class="s s-2" id="faq"><div class="wrap">{sh(3, "Вопросы о цене", "Коротко о том, из чего складывается стоимость.")}'
          f'<div class="faq">{"".join(f"<details class=\"faq-item\"><summary>{q}</summary><p>{a}</p></details>" for q, a in keep)}</div></div></section>')
    ld = [{"@context": "https://schema.org", "@type": "OfferCatalog", "name": "Цены RaptorAI", "url": SITE + "ceny.html", "itemListElement": [
        {"@type": "Offer", "name": f"Пакет {n}", "price": p, "priceCurrency": "RUB", "url": SITE + "ceny.html"}
        for n, p in (("Lite", "4990"), ("Pro", "25000"), ("Business", "50000"))]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": html.unescape(q), "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub("<[^>]+>", "", a))}} for q, a in keep]}]
    return shell(src, "ceny.html", "Цены на ИИ-агентов и автоматизацию бизнеса от 4 990 ₽ | RaptorAI",
                 "Сколько стоит ИИ-агент и автоматизация бизнеса: пакеты Lite от 4 990 ₽, Pro от 25 000 ₽, Business от 50 000 ₽. Цена фиксируется в смете до старта.",
                 "Цены", "Цены на ИИ-агентов и&nbsp;автоматизацию",
                 "Три пакета под разную сложность задачи. Точную цену называем до старта и фиксируем в смете.", [pk, guard, s3], ld)


CASES = [
    ("case-ozon-optovye-zakazy.html", 0, "Кейс: ИИ-панель для продавца Ozon находит оптовые заказы | RaptorAI",
     "Кейс RaptorAI: ИИ-агент для продавца Ozon каждый день находит оптовые заказы и тендеры, сверяет их со складом, считает маржу и советует, за какие браться.",
     [("ii-agent-dlya-marketplejsov.html", "ИИ-агент для Ozon и Wildberries"), ("ii-agent-dlya-opta.html", "ИИ-агент для опта"), ("ai-agent-dlya-biznesa.html", "ИИ-агент для бизнеса")]),
    ("case-ii-konsultant-turfirma.html", 1, "Кейс: ИИ-консультант на сайте турфирмы отвечает 24/7 | RaptorAI",
     "Кейс RaptorAI: ИИ-консультант на сайте отвечает клиентам за секунды, уточняет даты и бюджет, подбирает варианты и передаёт менеджеру готовую заявку.",
     [("ii-konsultant-dlya-sajta.html", "ИИ-консультант для сайта"), ("telegram-bot-s-ii.html", "Телеграм-бот с ии"), ("ii-agent-dlya-prodazh.html", "ИИ-агент для продаж")]),
    ("case-ii-analitik-reklamy.html", 2, "Кейс: ИИ-аналитик подсказывает, куда вливать рекламу в Директе | RaptorAI",
     "Кейс RaptorAI: ИИ-агент каждый день собирает продажи, остатки и расходы на рекламу и советует, куда добавить бюджет в Яндекс Директе, а что остановить.",
     [("ai-agent-dlya-biznesa.html", "ИИ-агент для бизнеса"), ("avtomatizaciya-n8n.html", "Автоматизация на n8n"), ("ii-agent-dlya-internet-magazina.html", "ИИ-агент для интернет-магазина")]),
    ("case-amocrm-poryadok.html", 3, "Кейс: ИИ-агент наводит порядок в amoCRM | RaptorAI",
     "Кейс RaptorAI: ИИ-агент в amoCRM находит дубли, заполняет пустые поля, напоминает менеджерам о зависших сделках и присылает сводку руководителю.",
     [("ii-agent-dlya-amocrm.html", "ИИ-агент для amoCRM"), ("ii-agent-dlya-prodazh.html", "ИИ-агент для продаж"), ("ii-agent-dlya-bitrix24.html", "ИИ-агент для Битрикс24")]),
]


def case_page(src, slug, idx, title, desc, rel):
    arts = re.findall(r'<article class="case">(.*?)</article>', src, re.S)
    c = arts[idx]
    h = strip(re.search(r"<h3>(.*?)</h3>", c, re.S).group(1))
    lead = strip(re.search(r"</h3>\s*<p>(.*?)</p>", c, re.S).group(1))
    cover = re.search(r'<img class="cm-svg" src="([^"]+)"', c).group(1)
    det = re.search(r'<div class="case-det"[^>]*>(.*?)</div>\s*<button', c, re.S).group(1)
    det = re.sub(r'<p class="cd-note case-link-p">.*?</p>', "", det, flags=re.S)
    det = det.replace("<h4>", "<h2>").replace("</h4>", "</h2>")
    cover_html = f'<img class="pg-cover" src="{cover}" alt="{html.escape(h)}" width="840" height="380">'
    s1 = (f'<section class="s" id="case"><div class="wrap pg-case-wrap"><div class="pg-case">{cover_html}{det}</div></div></section>')
    s2 = (f'<section class="s s-2" id="related"><div class="wrap">{sh(1, "Похожие решения", "Такую же систему настроим под ваш бизнес.")}'
          f'<div class="nx-rel">{"".join(f"<a href=\"/{u}\">{html.escape(t)}</a>" for u, t in rel)}</div></div></section>')
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": h, "description": desc, "url": SITE + slug,
           "image": SITE + cover, "author": {"@type": "Organization", "name": "RaptorAI", "url": SITE},
           "publisher": {"@id": SITE + "#organization"}, "datePublished": "2026-12-25", "inLanguage": "ru"}]
    return shell(src, slug, title, desc, "Кейсы", html.escape(h), html.escape(lead), [s1, s2], ld)


def strip(x):
    return html.unescape(re.sub(r"<[^>]+>", "", x)).strip()


def main():
    src = (PUB / "index.html").read_text(encoding="utf-8")
    src = re.sub(r"<!--fsvc-->.*?<!--/fsvc-->", "", src, flags=re.S)
    for slug, fn in (("kontakty.html", contacts), ("o-kompanii.html", about), ("ceny.html", prices)):
        (PUB / slug).write_text(fn(src), encoding="utf-8")
        print("ok", slug)
    for slug, idx, title, desc, rel in CASES:
        (PUB / slug).write_text(case_page(src, slug, idx, title, desc, rel), encoding="utf-8")
        print("ok", slug)


if __name__ == "__main__":
    main()
