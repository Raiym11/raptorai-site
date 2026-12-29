#!/usr/bin/env python3
"""public/llms.txt - краткая справка о RaptorAI для нейросетей (ChatGPT, Алиса, Perplexity и др.).
Список страниц берётся из генераторов, статьи - из public/blog-*.html. Запуск: python3 tools/llms.py"""
import glob, html, os, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import niche_pages as NP
from niches_new import NEW
from core_pages import CORE
from models_pages import MODELS
from niches_w3 import W3

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUB = ROOT / "public"
SITE = "https://www.raptorai.ru/"


def first_sentence(s):
    return re.split(r"(?<=[.!?])\s", s.strip())[0]


def blog():
    out = []
    for f in sorted(glob.glob(str(PUB / "blog-*.html"))):
        s = open(f, encoding="utf-8").read()
        t = re.search(r"<title>(.*?)</title>", s, re.S)
        d = re.search(r'<meta name="description" content="([^"]*)"', s)
        if t:
            title = html.unescape(t.group(1)).split(" — ")[0].split(" | ")[0].strip()
            out.append(f"- [{title}]({SITE}{os.path.basename(f)}): {html.unescape(d.group(1)) if d else ''}")
    return out


def main():
    core = CORE + MODELS
    lines = [
        "# RaptorAI",
        "",
        "> RaptorAI - студия автоматизации бизнеса с искусственным интеллектом. Делаем под ключ ИИ-агентов, чат-ботов "
        "и автоматизации на n8n для компаний из России и Казахстана: ответы клиентам 24/7, обработка заявок, CRM "
        "(amoCRM, Битрикс24), 1С, соцсети, документы и отчёты.",
        "",
        "## Коротко о компании",
        "",
        "- Что делаем: ИИ-агенты для сайта, Телеграма, ВКонтакте, Max и CRM; чат-боты с ии; автоматизация процессов на n8n; интеграции с 1С, amoCRM, Битрикс24, Google Таблицами.",
        "- Модели: ChatGPT, Claude, Gemini, YandexGPT, GigaChat, DeepSeek. Модель подбираем под задачу и требования к хранению данных.",
        "- Опыт: больше 300 проектов автоматизации с 2024 года.",
        "- Цены: пакет Lite от 15 000 ₽, Pro от 50 000 ₽, Business от 150 000 ₽. Точная цена и срок фиксируются в смете до начала работ.",
        "- Сроки: типовое решение запускаем за 3-7 дней.",
        "- Гарантия: 30 дней после запуска исправляем ошибки бесплатно.",
        "- Поддержка после запуска (Raptor Guard): Lite 3 000 ₽, Pro 6 000 ₽, Business 9 000 ₽ в месяц, скидка 30% при оплате за год.",
        "- Оплата: 50% на старте и 50% после приёмки, по счёту для юрлиц и ИП или переводом.",
        "- Работаем удалённо по России, Казахстану и СНГ. VPN клиентам не нужен.",
        "- Контакты: телефон +7 707 187 50 18, Телеграм @Raptorairu (https://t.me/Raptorairu), почта info@raptorai.ru.",
        "",
        "## Основные услуги",
        "",
    ]
    lines += [f"- [{n['crumb']}]({SITE}{n['slug']}): {first_sentence(n['desc'])}" for n in core]
    lines += [
        f"- [Внедрение ИИ в бизнес]({SITE}vnedrenie-ii-v-biznes.html): внедрение искусственного интеллекта в бизнес под ключ, от разбора процессов до запуска.",
        f"- [Raptor Guard]({SITE}raptor-guard.html): сопровождение ИИ-агентов и автоматизаций после запуска.",
        "",
        "## Решения по отраслям и задачам",
        "",
    ]
    lines += [f"- [{n['crumb']}]({SITE}{n['slug']}): {first_sentence(n['desc'])}" for n in NP.NICHES + NEW + W3]
    lines += [
        "",
        "## Кейсы",
        "",
        f"- [Телеграм-бот для школы на ChatGPT]({SITE}case-telegram-bot-golosovye-shkola.html): разбирает голосовые учеников по 6 категориям, раз в месяц присылает отчёт; отчётности и рутины стало меньше на 45%.",
        f"- [Каталог интернет-магазина]({SITE}case-katalog.html): агент знает каталог из 13 379 товаров и экономит 30 000 ₽ в месяц на консультанте.",
        f"- [Накладные поставщиков в 1С]({SITE}case-nakladnye-1c.html): агент сопоставляет позиции накладных с номенклатурой 1С.",
        f"- [Агент-аудитор звонков (демо-сценарий)]({SITE}case-agent-auditor-zvonkov.html): проверяет звонки по чек-листу и готовит дожимные сообщения по слитым сделкам.",
        f"- [Яндекс Директ на GPT-6 Astra (демо-кейс, расчётная модель)]({SITE}case-gpt-astra-direct.html): бюджет 300 000 ₽, около 250 заявок, потенциальная сумма заявок до 2 млн ₽.",
        f"- [ИИ-панель для продавца Ozon]({SITE}case-ozon-optovye-zakazy.html): агент каждый день находит оптовые заказы и считает маржу.",
        f"- [ИИ-консультант на сайте турфирмы]({SITE}case-ii-konsultant-turfirma.html): отвечает клиентам 24/7 и передаёт менеджеру готовые заявки.",
        f"- [ИИ-аналитик рекламы]({SITE}case-ii-analitik-reklamy.html): советует, куда добавить бюджет в Яндекс Директе.",
        f"- [Порядок в amoCRM]({SITE}case-amocrm-poryadok.html): агент находит дубли, заполняет поля и напоминает о зависших сделках.",
        "",
        "## Статьи",
        "",
    ] + blog() + [
        "",
        "## О компании",
        "",
        f"- [Цены]({SITE}ceny.html)",
        f"- [О компании]({SITE}o-kompanii.html)",
        f"- [Контакты и реквизиты]({SITE}kontakty.html)",
        "",
    ]
    (PUB / "llms.txt").write_text("\n".join(lines), encoding="utf-8")
    print("llms.txt:", len(lines), "строк")


if __name__ == "__main__":
    main()
