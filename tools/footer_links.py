#!/usr/bin/env python3
"""Строка «Услуги / Кейсы» в подвале всех страниц, кроме главной и юр. страниц. Запуск: python3 tools/footer_links.py"""
import glob, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVC = [('avtomatizaciya-biznesa-pod-klyuch.html','Автоматизация бизнеса под ключ'),('vnedrenie-ii-v-biznes.html','Внедрение ИИ в бизнес'),('razrabotka-chat-botov.html','Разработка чат-ботов'),('avtomatizaciya-socsetej.html','Автоматизация соцсетей'),('ii-dlya-1c.html','ИИ для 1С'),('ai-agent-dlya-biznesa.html','ИИ-агент для бизнеса'),('telegram-bot-s-ii.html','Телеграм-бот с ии'),('avtomatizaciya-n8n.html','Автоматизация на n8n'),
 ('ii-agent-chatgpt.html','ИИ-агент на ChatGPT'),('ii-agent-claude.html','ИИ-агент на Claude'),('ii-agent-gemini.html','ИИ-агент на Gemini'),
 ('ii-agent-dlya-kliniki.html','ИИ-агент для клиники'),('ii-agent-dlya-avtoservisa.html','ИИ-агент для автосервиса'),('ii-agent-dlya-opta.html','ИИ-агент для опта'),('ii-agent-dlya-prodazh.html','ИИ-агент для продаж'),('ii-agent-dlya-internet-magazina.html','ИИ-агент для интернет-магазина'),('ii-agent-dlya-marketplejsov.html','ИИ-агент для Ozon и Wildberries'),('ii-konsultant-dlya-sajta.html','ИИ-консультант для сайта'),('ii-agent-dlya-amocrm.html','ИИ-агент для amoCRM'),('ii-agent-dlya-bitrix24.html','ИИ-агент для Битрикс24'),('ii-agent-dlya-nedvizhimosti.html','ИИ-агент для недвижимости'),('ii-agent-dlya-salona-krasoty.html','ИИ-агент для салона красоты'),('ii-agent-dlya-onlajn-shkoly.html','ИИ-агент для онлайн-школы'),('raptor-guard.html','Поддержка Raptor Guard')]
CASES = [('case-telegram-bot-golosovye-shkola.html','Телеграм-бот для школы'),('case-agent-auditor-zvonkov.html','Агент-аудитор звонков'),('case-gpt-astra-direct.html','Директ на GPT-6 Astra'),('case-ozon-optovye-zakazy.html','Кейс: ИИ-панель для Ozon'),('case-ii-konsultant-turfirma.html','Кейс: ИИ-консультант турфирмы'),('case-ii-analitik-reklamy.html','Кейс: ИИ-аналитик рекламы'),('case-amocrm-poryadok.html','Кейс: порядок в amoCRM'),('case-katalog.html','Кейс: агент по каталогу магазина'),('case-nakladnye-1c.html','Кейс: накладные в 1С'),('case-tehnostroy.html','Кейс: в 6 раз больше клиентов')]
STY = ('<style>.footer-svc{display:block;width:100%;max-width:1100px;flex:1 1 100%;box-sizing:border-box;margin:18px auto 0;padding:0 16px;font-size:13px;line-height:1.6;text-align:center;opacity:.8;overflow-wrap:anywhere}'
       '.footer-svc a{display:inline-block;color:inherit;margin:4px 9px}.footer-svc b{display:block;font-size:12px;letter-spacing:.08em;text-transform:uppercase;opacity:.7;margin-top:8px}</style>')
SKIP = ('index.html', 'privacy.html', 'consent.html', 'primery-claude.html')
def apply(files):
    n = 0
    for p in files:
        f = os.path.basename(p)
        if f in SKIP or f.startswith(('google', 'yandex_')): continue
        s = open(p, encoding='utf-8').read()
        s = re.sub(r'<!--fsvc-->.*?<!--/fsvc-->', '', s, flags=re.S)
        m = re.search(r'<div class="footer-links">.*?</div>', s, re.S)
        if not m: continue
        L = lambda xs: ''.join(f'<a href="/{u}">{t}</a>' for u, t in xs if u != f)
        blk = f'<!--fsvc-->{STY}<div class="footer-svc" role="navigation" aria-label="Услуги и кейсы"><b>Услуги</b>{L(SVC)}<b>Кейсы</b>{L(CASES)}<b>Компания</b><a href="/o-kompanii.html">О компании</a><a href="/ceny.html">Цены</a><a href="/skolko-stoit-ii-agent.html">Сколько стоит ИИ-агент</a><a href="/chatgpt-ili-claude.html">Какую нейросеть выбрать</a><a href="/kontakty.html">Контакты</a><a href="tel:+77071875018">+7 707 187 50 18</a><a href="mailto:info@raptorai.ru">info@raptorai.ru</a></div><!--/fsvc-->'
        open(p, 'w', encoding='utf-8').write(s[:m.end()] + blk + s[m.end():]); n += 1
    print('footer_links: страниц', n)
def run():
    apply(glob.glob(os.path.join(ROOT, 'public', '*.html')) + glob.glob(os.path.join(ROOT, 'queue', '*.html')) + [os.path.join(ROOT, 'tools', 'blog_tpl.html')])
if __name__ == '__main__': run()
