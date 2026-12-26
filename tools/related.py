#!/usr/bin/env python3
"""Блок «Читайте также» в статьях блога: 3 похожие опубликованные статьи + ссылки на услуги.
Пересобирается при каждой публикации (вызывается из publish.py) и вручную: python3 tools/related.py"""
import json, os, re, glob, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB, Q = os.path.join(ROOT, 'public'), os.path.join(ROOT, 'queue')

SERVICES = {
    'vnedrenie-ii-v-biznes.html': 'Внедрение ИИ в бизнес',
    'razrabotka-chat-botov.html': 'Разработка чат-ботов',
    'avtomatizaciya-socsetej.html': 'Автоматизация соцсетей',
    'ii-dlya-1c.html': 'ИИ для 1С',
    'ai-agent-dlya-biznesa.html': 'ИИ-агент для бизнеса',
    'avtomatizaciya-n8n.html': 'Автоматизация на n8n',
    'avtomatizaciya-biznesa-pod-klyuch.html': 'Автоматизация бизнеса под ключ',
    'telegram-bot-s-ii.html': 'Телеграм-бот с ии',
    'ii-agent-chatgpt.html': 'ИИ-агент на ChatGPT',
    'ii-agent-claude.html': 'ИИ-агент на Claude',
    'ii-agent-gemini.html': 'ИИ-агент на Gemini',
    'ii-agent-dlya-kliniki.html': 'ИИ-агент для клиники',
    'ii-agent-dlya-avtoservisa.html': 'ИИ-агент для автосервиса',
    'ii-agent-dlya-opta.html': 'ИИ-агент для оптовой компании',
    'ii-agent-dlya-prodazh.html': 'ИИ-агент для продаж',
    'ii-agent-dlya-internet-magazina.html': 'ИИ-агент для интернет-магазина',
    'ii-agent-dlya-marketplejsov.html': 'ИИ-агент для Ozon и Wildberries',
    'ii-konsultant-dlya-sajta.html': 'ИИ-консультант для сайта',
    'ii-agent-dlya-amocrm.html': 'ИИ-агент для amoCRM',
    'ii-agent-dlya-bitrix24.html': 'ИИ-агент для Битрикс24',
    'ii-agent-dlya-nedvizhimosti.html': 'ИИ-агент для недвижимости',
    'ii-agent-dlya-salona-krasoty.html': 'ИИ-агент для салона красоты',
    'ii-agent-dlya-onlajn-shkoly.html': 'ИИ-агент для онлайн-школы',
    'ii-agent-yandexgpt.html': 'ИИ-агент на YandexGPT',
    'ii-agent-gigachat.html': 'ИИ-агент на GigaChat',
    'ii-agent-deepseek.html': 'ИИ-агент на DeepSeek',
    'bot-dlya-avito.html': 'Бот для Авито',
    'ii-agent-dlya-stroitelstva.html': 'ИИ-агент для стройки',
    'ii-agent-dlya-restorana.html': 'ИИ-агент для ресторана',
    'ii-agent-dlya-yuristov.html': 'ИИ-агент для юристов',
    'ii-agent-dlya-logistiki.html': 'ИИ-агент для логистики',
    'skolko-stoit-ii-agent.html': 'Сколько стоит ИИ-агент',
    'raptor-guard.html': 'Поддержка Raptor Guard',
}
# ключевое слово в имени файла -> услуги (по порядку важности)
RULES = [
    ('yandexgpt', ['ii-agent-yandexgpt.html', 'ii-agent-gigachat.html']),
    ('gigachat', ['ii-agent-gigachat.html', 'ii-agent-yandexgpt.html']),
    ('deepseek', ['ii-agent-deepseek.html', 'ii-agent-chatgpt.html']),
    ('1c', ['ii-dlya-1c.html', 'avtomatizaciya-n8n.html']),
    ('avito', ['bot-dlya-avito.html', 'ii-agent-dlya-nedvizhimosti.html']),
    ('avtoposting', ['avtomatizaciya-socsetej.html', 'avtomatizaciya-n8n.html']),
    ('vkontakte', ['razrabotka-chat-botov.html', 'telegram-bot-s-ii.html']),
    ('okupaemost', ['skolko-stoit-ii-agent.html', 'ai-agent-dlya-biznesa.html']),
    ('hranit-dannye', ['raptor-guard.html', 'ii-agent-yandexgpt.html']),
    ('skolko-stoit-avtomatizaciya', ['avtomatizaciya-biznesa-pod-klyuch.html', 'skolko-stoit-ii-agent.html']),
    ('s-chego-nachat', ['vnedrenie-ii-v-biznes.html', 'ai-agent-dlya-biznesa.html']),
    ('chat-bot', ['razrabotka-chat-botov.html', 'ii-konsultant-dlya-sajta.html']),
    ('kliniki', ['ii-agent-dlya-kliniki.html', 'ai-agent-dlya-biznesa.html']),
    ('telegram', ['telegram-bot-s-ii.html', 'avtomatizaciya-n8n.html']),
    ('n8n', ['avtomatizaciya-n8n.html', 'ii-agent-dlya-amocrm.html']),
    ('amocrm', ['ii-agent-dlya-amocrm.html', 'avtomatizaciya-n8n.html']),
    ('bitrix', ['ii-agent-dlya-bitrix24.html', 'avtomatizaciya-n8n.html']),
    ('llm', ['ii-agent-chatgpt.html', 'ii-agent-claude.html', 'ii-agent-gemini.html']),
    ('marketplejs', ['ii-agent-dlya-marketplejsov.html', 'ii-agent-dlya-internet-magazina.html']),
    ('magazina', ['ii-agent-dlya-internet-magazina.html', 'ii-konsultant-dlya-sajta.html']),
    ('konsultant', ['ii-konsultant-dlya-sajta.html', 'ai-agent-dlya-biznesa.html']),
    ('chat-bot', ['ii-konsultant-dlya-sajta.html', 'telegram-bot-s-ii.html']),
    ('podderzhk', ['ii-konsultant-dlya-sajta.html', 'telegram-bot-s-ii.html']),
    ('skolko-stoit', ['ai-agent-dlya-biznesa.html', 'raptor-guard.html']),
    ('prodazh', ['ii-agent-dlya-prodazh.html', 'ai-agent-dlya-biznesa.html']),
    ('zayavok', ['ii-konsultant-dlya-sajta.html', 'ii-agent-dlya-prodazh.html']),
    ('rag', ['ai-agent-dlya-biznesa.html', 'ii-agent-chatgpt.html']),
    ('hr', ['ai-agent-dlya-biznesa.html', 'telegram-bot-s-ii.html']),
]
DEFAULT_SVC = ['vnedrenie-ii-v-biznes.html', 'ai-agent-dlya-biznesa.html']
CASES = {
    'case-agent-auditor-zvonkov.html': 'Агент-аудитор звонков возвращает слитые сделки (демо)',
    'case-telegram-bot-golosovye-shkola.html': 'Телеграм-бот для школы: голосовые и −45% отчётности',
    'case-gpt-astra-direct.html': 'Яндекс Директ на GPT-6 Astra (демо-расчёт)',
    'case-katalog.html': 'Агент по каталогу из 13 379 товаров',
    'case-nakladnye-1c.html': 'Накладные поставщиков в 1С',
    'case-ozon-optovye-zakazy.html': 'ИИ-панель для продавца Ozon',
    'case-amocrm-poryadok.html': 'Порядок в amoCRM',
    'case-ii-konsultant-turfirma.html': 'ИИ-консультант для турфирмы',
}
CASE_RULES = [
    ('prodazh', ['case-agent-auditor-zvonkov.html', 'case-amocrm-poryadok.html']),
    ('amocrm', ['case-amocrm-poryadok.html', 'case-agent-auditor-zvonkov.html']),
    ('bitrix', ['case-agent-auditor-zvonkov.html', 'case-amocrm-poryadok.html']),
    ('telegram', ['case-telegram-bot-golosovye-shkola.html', 'case-ii-konsultant-turfirma.html']),
    ('hr', ['case-telegram-bot-golosovye-shkola.html', 'case-agent-auditor-zvonkov.html']),
    ('1c', ['case-nakladnye-1c.html', 'case-katalog.html']),
    ('marketplejs', ['case-ozon-optovye-zakazy.html', 'case-katalog.html']),
    ('magazina', ['case-katalog.html', 'case-ii-konsultant-turfirma.html']),
    ('konsultant', ['case-ii-konsultant-turfirma.html', 'case-katalog.html']),
    ('podderzhk', ['case-ii-konsultant-turfirma.html', 'case-telegram-bot-golosovye-shkola.html']),
    ('zayavok', ['case-gpt-astra-direct.html', 'case-agent-auditor-zvonkov.html']),
    ('okupaemost', ['case-gpt-astra-direct.html', 'case-telegram-bot-golosovye-shkola.html']),
    ('skolko-stoit', ['case-gpt-astra-direct.html', 'case-telegram-bot-golosovye-shkola.html']),
    ('rag', ['case-katalog.html', 'case-ii-konsultant-turfirma.html']),
]
DEFAULT_CASES = ['case-telegram-bot-golosovye-shkola.html', 'case-agent-auditor-zvonkov.html']
STYLE = ('<style>.post-rel{margin:40px 0 0}.post-rel h2{font-size:22px;margin:0 0 14px}'
         '.post-rel-list{display:grid;gap:10px;margin:0 0 18px;padding:0;list-style:none}'
         '.post-rel-list a{display:block;padding:14px 16px;border:1px solid rgba(255,255,255,.12);border-radius:14px;color:inherit;text-decoration:none;font-weight:600;line-height:1.4}'
         '.post-rel-list a:hover{border-color:#00D4FF}.post-rel-svc{font-size:15px;line-height:1.7;color:var(--gray,#9aa7b4)}'
         '.post-rel-svc a{color:#00D4FF}</style>')

def title_of(path):
    s = open(path, encoding='utf-8').read()
    m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    t = re.sub(r'<[^>]+>', '', m.group(1)) if m else re.search(r'<title>(.*?)</title>', s, re.S).group(1).split('|')[0]
    return html.unescape(' '.join(t.split()))

def topic_words(f):
    return set(w for w in f[5:-5].split('-') if len(w) > 2)

def rebuild():
    posts = sorted(os.path.basename(p) for p in glob.glob(os.path.join(PUB, 'blog-*.html')))
    titles = {p: title_of(os.path.join(PUB, p)) for p in posts}
    tags = {}
    try:
        for s in json.load(open(os.path.join(Q, 'schedule.json'), encoding='utf-8')): tags[s['file']] = s['tag']
    except Exception: pass
    for p in posts:
        svc = next((v for k, v in RULES if k in p), DEFAULT_SVC)
        def score(o):
            sc = len(topic_words(p) & topic_words(o)) * 2
            if tags.get(o) and tags.get(o) == tags.get(p): sc += 2
            if set(next((v for k, v in RULES if k in o), DEFAULT_SVC)) & set(svc): sc += 1
            return sc
        others = sorted((o for o in posts if o != p), key=lambda o: (-score(o), o))[:3]
        block = (f'<!--rel-->{STYLE}<section class="post-rel"><h2>Читайте также</h2><ul class="post-rel-list">'
                 + ''.join(f'<li><a href="/{o}">{html.escape(titles[o])}</a></li>' for o in others)
                 + '</ul><p class="post-rel-svc">Услуги по теме: '
                 + ', '.join(f'<a href="/{s}">{SERVICES[s]}</a>' for s in svc)
                 + '.</p><p class="post-rel-svc">Кейсы по теме: '
                 + ', '.join(f'<a href="/{c}">{CASES[c]}</a>' for c in next((v for k, v in CASE_RULES if k in p), DEFAULT_CASES))
                 + '.</p></section><!--/rel-->')
        path = os.path.join(PUB, p)
        s = open(path, encoding='utf-8').read()
        s = re.sub(r'<!--rel-->.*?<!--/rel-->', '', s, flags=re.S)
        anchor = '<p class="tg-cta">' if '<p class="tg-cta">' in s else '</main>'
        s = s.replace(anchor, block + '\n  ' + anchor, 1)
        open(path, 'w', encoding='utf-8').write(s)
    print('related: обновлено статей', len(posts))

if __name__ == '__main__':
    rebuild()
