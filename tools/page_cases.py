"""Свои кейсы для отдельных страниц услуг: карточка встаёт первой в блоке «Реальные результаты»."""
import html

def card(img, title, text, task, how, result, link):
    det = (f'<div class="case-det" hidden data-wide><h4>Задача</h4><p>{html.escape(task)}</p>'
           f'<h4>Как работает</h4><p>{html.escape(how)}</p><h4>Результат</h4><p>{html.escape(result)}</p>'
           f'<p class="case-link-p"><a href="/{link}">Открыть кейс отдельной страницей →</a></p></div>')
    return (f'<article class="case"><div class="cm" aria-hidden="true"><img class="cm-svg" src="assets/{img}" width="420" height="190" alt="" loading="lazy"></div>'
            f'<span class="case-n">01</span><h3>{html.escape(title)}</h3><p>{html.escape(text)}</p>{det}'
            f'<button type="button" class="btn btn-line case-more" data-case>Подробнее</button></article>')

PAGE_CASES = {
    "ii-agent-chatgpt.html": [card(
        "case-gpt-astra-direct.webp",
        "GPT-6 Astra настроила Яндекс Директ: заявки на 2 млн ₽",
        "Агент на GPT-6 Astra настроил рекламу для образовательной компании. Бюджет 300 000 ₽, сумма заявок 2 млн ₽.",
        "Образовательной компании нужны были заявки из Яндекс Директа, а ручная настройка рекламы отнимала много времени.",
        "ИИ-агент на модели GPT-6 Astra от OpenAI настроил кампанию в Яндекс Директе: подобрал запросы, по которым ищут обучение, и написал объявления.",
        "Реклама за 300 000 ₽ принесла заявки на общую сумму 2 млн ₽, это в 6,7 раза больше бюджета.",
        "case-gpt-astra-direct.html")],
}
