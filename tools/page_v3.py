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
    h += '<link rel="stylesheet" href="/css/niche.css?v=2">\n<link rel="stylesheet" href="/css/pages.css?v=3">\n'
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


def vnedrenie(src):
    areas = [
        ("fa-solid fa-robot", "ИИ-агенты для клиентов", "Отвечают на сайте и в мессенджерах, квалифицируют заявки и передают их в CRM.", "ai-agent-dlya-biznesa.html"),
        ("fa-solid fa-handshake", "Продажи и CRM", "ИИ ведёт сделки в amoCRM и Битрикс24, напоминает менеджерам и дожимает клиентов.", "ii-agent-dlya-prodazh.html"),
        ("fa-brands fa-telegram", "Чат-боты", "Боты с ии для Телеграма, ВКонтакте, Max и сайта: заявки, запись, оплата.", "razrabotka-chat-botov.html"),
        ("fa-solid fa-hashtag", "Соцсети и контент", "Посты по контент-плану, автопостинг и ответы подписчикам.", "avtomatizaciya-socsetej.html"),
        ("fa-solid fa-file-invoice", "Документы и 1С", "Распознавание накладных и счетов, документы в 1С без ручного ввода.", "ii-dlya-1c.html"),
        ("fa-solid fa-diagram-project", "Процессы и отчёты", "Связываем сервисы на n8n: заявки, таблицы, отчёты и уведомления сами.", "avtomatizaciya-n8n.html"),
    ]
    cards = "".join(f'<a class="vn-card" href="/{u}"><i class="{ic}"></i><b>{html.escape(t)}</b><span>{html.escape(d)}</span></a>' for ic, t, d, u in areas)
    s1 = (f'<section class="s" id="chto"><div class="wrap">{sh(1, "Что мы внедряем", "Начинаем с задачи, которая быстрее всего окупится, и расширяем систему дальше.")}'
          f'<div class="vn-grid">{cards}</div></div></section>')
    steps = [("Разбор процессов", "Созваниваемся на 30 минут, смотрим, где теряются деньги и время, и выбираем задачи для ии.", "бесплатно"),
             ("План и смета", "Описываем решение, называем цену и срок. Они фиксируются и потом не меняются.", "цена до старта"),
             ("Разработка", "Собираем систему, подключаем ваши сервисы и тестируем на реальных данных.", "от 3 дней"),
             ("Запуск и обучение", "Запускаем, показываем команде, как пользоваться, и передаём управление.", "без простоя"),
             ("Гарантия и развитие", "30 дней исправляем ошибки бесплатно, дальше по желанию поддержка Raptor Guard.", "30 дней гарантии")]
    st = "".join(f'<li><span class="st-n">{i + 1:02d}</span><b>{html.escape(a)}</b><p>{html.escape(b)}</p><span class="st-t">{html.escape(c)}</span></li>' for i, (a, b, c) in enumerate(steps))
    s2 = (f'<section class="s s-2" id="how"><div class="wrap">{sh(2, "Как проходит внедрение ИИ", "Пять шагов от первого разговора до работающей системы.")}'
          f'<ol class="steps">{st}</ol></div></section>')
    s3 = V.renumber(V.section(src, "cases"), 3)
    s4 = (f'<section class="s s-2" id="price"><div class="wrap">{sh(4, "Сколько стоит внедрение ИИ", "Цена зависит от сложности задачи и фиксируется в смете до старта.")}'
          f'<div class="pg-tiers"><div class="pg-tier"><b>Lite</b><p class="pr">от 4 990 ₽</p><span>Одна задача по понятному сценарию: например, ИИ-агент в Телеграме.</span></div>'
          f'<div class="pg-tier hot"><b>Pro</b><p class="pr">от 25 000 ₽</p><span>Несколько связанных процессов: сайт, мессенджеры, CRM и ии-оценка заявок.</span></div>'
          f'<div class="pg-tier"><b>Business</b><p class="pr">от 50 000 ₽</p><span>Сложная логика, 1С и большие системы, расширенная защита данных.</span></div></div>'
          f'<p class="pg-more"><a href="/ceny.html">Подробнее о ценах и пример сметы →</a></p></div></section>')
    faq = [("С чего начать внедрение ИИ в бизнес?", "С одной задачи, которая отнимает больше всего времени или денег: обычно это ответы клиентам, обработка заявок или ручной ввод данных. Мы поможем её найти на бесплатном разборе."),
           ("Сколько времени занимает внедрение?", "Простые решения запускаем за 3-7 дней, комплексные проекты за 2-4 недели. Срок фиксируем в смете до старта."),
           ("Нужно ли менять наши программы?", "Нет. Ии подключается к тому, что у вас уже есть: CRM, 1С, таблицам, мессенджерам и сайту."),
           ("Это безопасно для данных?", "Мы запрашиваем только нужные доступы, подписываем NDA по запросу и можем развернуть систему на вашем сервере."),
           ("Когда окупится?", "Обычно первые результаты видны в первый месяц: меньше потерянных заявок и меньше ручной работы. Точнее посчитаем на разборе вашей задачи.")]
    s5 = (f'<section class="s" id="faq"><div class="wrap">{sh(5, "Частые вопросы", "Коротко о внедрении ИИ.")}'
          f'<div class="faq">{"".join(f"<details class=\"faq-item\"><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in faq)}</div></div></section>')
    ld = [{"@context": "https://schema.org", "@type": "Service", "name": "Внедрение ИИ в бизнес", "serviceType": "Внедрение искусственного интеллекта в бизнес",
           "url": SITE + "vnedrenie-ii-v-biznes.html", "provider": {"@id": SITE + "#organization"}, "areaServed": ["RU", "KZ"],
           "offers": {"@type": "Offer", "price": "4990", "priceCurrency": "RUB"}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    return shell(src, "vnedrenie-ii-v-biznes.html", "Внедрение ИИ в бизнес под ключ: с чего начать и сколько стоит | RaptorAI",
                 "Внедрение искусственного интеллекта в бизнес под ключ: ИИ-агенты, чат-боты, CRM, соцсети, 1С и отчёты. Бесплатный разбор, цена в смете до старта, запуск от 3 дней.",
                 "Внедрение ИИ в бизнес", "Внедрение ИИ в&nbsp;бизнес под&nbsp;ключ",
                 "Находим, где бизнес теряет время и деньги, и внедряем ии именно туда. Начинаем с одной задачи, которая окупится быстрее всего.",
                 [s1, s2, s3, s4, s5], ld)


def guard(src):
    feats = [("fa-solid fa-bell", "Сбои не проходят тихо", "Сервисы меняют API, токены истекают, сайты обновляются. Мы замечаем это раньше, чем вы потеряете заявки."),
             ("fa-solid fa-bolt", "Ответ в приоритете", "Ваши задачи идут вне очереди: пишете - мы берём в работу как можно скорее."),
             ("fa-solid fa-gauge-high", "Система становится лучше", "Оптимизируем промпты, сценарии и расходы на ии, чтобы она работала быстрее и дешевле."),
             ("fa-solid fa-screwdriver-wrench", "Доработки бесплатно", "Мелкие правки - всегда бесплатно. Новые доработки внутри проекта - из ежемесячного банка пакета.")]
    cards = "".join(f'<div class="vn-card"><i class="{ic}"></i><b>{html.escape(t)}</b><span>{html.escape(d)}</span></div>' for ic, t, d in feats)
    s1 = (f'<section class="s" id="chto"><div class="wrap">{sh(1, "Поддержка, которая не ждёт поломки", "Raptor Guard - ежемесячное сопровождение ИИ-агентов, ботов и автоматизаций, которые мы запустили.")}'
          f'<div class="vn-grid g2">{cards}</div></div></section>')
    tiers = [("Lite", "3 000", "2 100 ₽/мес · 25 200 ₽ за год вместо 36 000 ₽", False,
              ["Приоритетное обслуживание: ответ как можно скорее", "Контроль за системой каждую неделю", "Мелкие правки бесплатно", "Банк на доработки 5 000 ₽ в месяц"]),
             ("Pro", "6 000", "4 200 ₽/мес · 50 400 ₽ за год вместо 72 000 ₽", True,
              ["Приоритетное обслуживание: ответ как можно скорее", "Контроль за системой каждые 3 дня", "Регулярная оптимизация вашей системы",
               "Скидка 5% на следующие заказы", "Мелкие правки бесплатно", "Банк на доработки 9 000 ₽ в месяц"]),
             ("Business", "9 000", "6 300 ₽/мес · 75 600 ₽ за год вместо 108 000 ₽", False,
              ["Приоритетное обслуживание: ответ как можно скорее", "Контроль за системой каждый день", "Регулярная оптимизация вашей системы",
               "Дополнительная безопасность вашей системы", "Скидка 10% на следующие заказы", "Мелкие правки бесплатно",
               "Банк на доработки 15 000 ₽ в месяц", "Бот в Телеграме с регулярными отчётами"])]
    tw = "".join(
        f'<div class="pg-tier{" hot" if hot else ""}">{"<em class=\"pg-badge\">Популярный</em>" if hot else ""}<b>Raptor Guard {n}</b>'
        f'<p class="pr">{pr} ₽<small>/ мес</small></p><p class="pg-year">За год: {html.escape(y)}</p>'
        f'<ul class="pg-feat">{"".join(f"<li>{html.escape(x)}</li>" for x in li)}</ul>'
        f'<a href="#contact" class="btn {"btn-ink" if hot else "btn-line"}">Подключить {n}</a></div>' for n, pr, y, hot, li in tiers)
    s2 = (f'<section class="s s-2" id="pakety"><div class="wrap">{sh(2, "Выберите уровень защиты", "Оплата за год - скидка 30%, это почти 4 месяца сопровождения в подарок.")}'
          f'<div class="pg-tiers">{tw}</div></div></section>')
    s3 = (f'<section class="s" id="bank"><div class="wrap">{sh(3, "Как работает банк на доработки", "Ежемесячная сумма на новые доработки внутри вашего проекта.")}'
          f'<div class="pg-text"><p>Например, вы хотите обновить дизайн панели аналитики: оцениваем работу и покрываем её из банка. '
          f'Исправление ошибок и мелкие правки бесплатны и из банка не списываются.</p>'
          f'<p>Банк не копится: неиспользованный остаток сгорает и на следующий месяц не переносится. Новые отдельные проекты '
          f'(например, другой ИИ-агент, не связанный с текущей системой) в банк не входят - их считаем отдельно. '
          f'Если доработка дороже банка, называем цену заранее, до начала работы.</p>'
          f'<p>Если стоимость вашего проекта от 50 000 ₽, первый месяц Raptor Guard после сдачи - в подарок. Пакет можно сменить в любой момент.</p></div></div></section>')
    s4 = V.renumber(V.section(src, "testimonials"), 4)
    faq = json.loads((ROOT / "tools/core_faq.json").read_text(encoding="utf-8"))["raptor-guard.html"]
    s5 = (f'<section class="s s-2" id="faq"><div class="wrap">{sh(5, "Частые вопросы", "Коротко о сопровождении.")}'
          f'<div class="faq">{"".join(f"<details class=\"faq-item\"><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in faq)}</div></div></section>')
    ld = [json.loads((ROOT / "tools/guard_ld.json").read_text(encoding="utf-8")),
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    return shell(src, "raptor-guard.html", "Raptor Guard: сопровождение ИИ-агентов и автоматизаций | RaptorAI",
                 "Raptor Guard - сопровождение ИИ-агентов и автоматизаций после запуска: контроль, приоритетная поддержка, бесплатные доработки. От 3 000 ₽ в месяц, скидка 30% за год.",
                 "Raptor Guard", "Raptor Guard: ваша система всегда в&nbsp;строю",
                 "Следим за работой, чиним и улучшаем, пока вы занимаетесь бизнесом. От 3 000 ₽ в месяц, скидка 30% при оплате за год.",
                 [s1, s2, s3, s4, s5], ld)


def main():
    src = (PUB / "index.html").read_text(encoding="utf-8")
    src = re.sub(r"<!--fsvc-->.*?<!--/fsvc-->", "", src, flags=re.S)
    for slug, fn in (("kontakty.html", contacts), ("o-kompanii.html", about), ("ceny.html", prices), ("vnedrenie-ii-v-biznes.html", vnedrenie), ("raptor-guard.html", guard)):
        (PUB / slug).write_text(fn(src), encoding="utf-8")
        print("ok", slug)
    for slug, idx, title, desc, rel in CASES:
        (PUB / slug).write_text(case_page(src, slug, idx, title, desc, rel), encoding="utf-8")
        print("ok", slug)


if __name__ == "__main__":
    main()
