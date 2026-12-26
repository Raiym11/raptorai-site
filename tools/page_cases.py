"""Свои кейсы для отдельных страниц услуг: карточка встаёт первой в блоке кейсов.
demo=True - демо-кейс/расчётная модель: бейдж, сноска, секция называется «Примеры решений и демо-сценарии»."""
import html
from pathlib import Path
PLAYER_SHKOLA = (Path(__file__).parent / "blocks/player_shkola.html").read_text(encoding="utf-8")

NOTE = "Демонстрационный пример и расчётная модель для данной ниши. Итоговые показатели зависят от продукта, региона и воронки продаж."

def card(img, title, text, task, how, result, link, demo=False, video=None):
    badge = '<span class="case-badge">Демо-кейс · расчётная модель</span>' if demo else ''
    note = f'<p class="case-note">{html.escape(NOTE)}</p>' if demo else ''
    det = (f'<div class="case-det" hidden data-wide>{badge}<h4>Задача</h4><p>{html.escape(task)}</p>'
           f'<h4>Как работает</h4><p>{html.escape(how)}</p>{video or ""}<h4>{"Расчёт" if demo else "Результат"}</h4><p>{html.escape(result)}</p>{note}'
           f'<p class="case-link-p"><a href="/{link}">Открыть кейс отдельной страницей →</a></p></div>')
    return (f'<article class="case{" case-demo" if demo else ""}"><div class="cm" aria-hidden="true"><img class="cm-svg" src="assets/{img}" width="420" height="190" alt="" loading="lazy"></div>'
            f'<span class="case-n">01</span>{badge}<h3>{html.escape(title)}</h3><p>{html.escape(text)}</p>{note}{det}'
            f'<button type="button" class="btn btn-line case-more" data-case>Подробнее</button></article>')

PAGE_CASES = {
    "ii-agent-chatgpt.html": {"demo": True, "cards": [card(
        "case-gpt-astra-direct.webp",
        "Яндекс Директ на GPT‑6 Astra: сценарий для образовательной компании",
        "При бюджете 300 000 ₽ расчётный объём заявок - до 2 млн ₽ (расчётная окупаемость x6,7).",
        "Образовательной компании нужны заявки из Яндекс Директа, а ручная настройка рекламы отнимает много времени.",
        "ИИ-агент на модели GPT-6 Astra от OpenAI подбирает семантику, пишет объявления и считает экономику кампании: сколько стоит заявка и сколько заявок даст бюджет.",
        "Бюджет 300 000 ₽ при цене заявки около 1 200 ₽ даёт около 250 заявок. Потенциальная сумма этих заявок - до 2 млн ₽, расчётный ROAS 670%.",
        "case-gpt-astra-direct.html", demo=True),
      card(
        "case-gpt-shkola-voice.webp",
        "Телеграм-бот для школы: разбирает голосовые и распределяет по 6 категориям",
        "Бот на ChatGPT разбирает голосовые учеников по 6 категориям и раз в месяц присылает отчёт. Отчётности и рутины стало меньше на 45%.",
        "Школе нужно было собирать ответы учеников и распределять их по 6 категориям, а ответы должны оставаться закрытыми.",
        "Телеграм-бот принимает голосовое, распознаёт речь, ChatGPT анализирует ответ и определяет категорию. В конце месяца бот сам собирает итоги.",
        "Ответы сортируются сами и попадают в закрытую таблицу, посторонние их не видят. Раз в месяц бот присылает готовый отчёт-вердикт. Отчётности и ручной рутины стало меньше на 45%.",
        "case-telegram-bot-golosovye-shkola.html", video=PLAYER_SHKOLA)],
      "drop": ["Ozon"],
      "replace": [("ИИ-консультант на сайте отвечает клиентам 24/7", "ИИ-консультант на базе ChatGPT отвечает клиентам 24/7"),
                  ("Показываем на примере турфирмы: агент отвечает", "Показываем на примере турфирмы: агент на базе ChatGPT отвечает"),
                  ("Агент отвечает за секунды по вашему прайсу", "Агент на базе ChatGPT отвечает за секунды по вашему прайсу"),
                  ("Виджет на сайте, Telegram, ваша CRM,", "ChatGPT, виджет на сайте, Telegram, ваша CRM,")]},
}
