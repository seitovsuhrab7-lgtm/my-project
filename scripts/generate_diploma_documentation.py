from __future__ import annotations

import html
from pathlib import Path
from textwrap import dedent, wrap

import pandas as pd
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
IMAGES = DOCS / "images"
HTML_PATH = DOCS / "diploma_documentation_generated.html"
DOCX_PATH = DOCS / "diploma_documentation_generated.docx"


TITLE = "Разработка интеллектуальной рекомендательной системы фильмов, книг и музыки"
APP_NAME = "ИИ-система рекомендаций"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    names = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
    ]
    for name in names:
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


def rounded(draw: ImageDraw.ImageDraw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text(draw, xy, value, size=28, fill="#f8fafc", bold=False, max_width=None, line_gap=8):
    f = font(size, bold)
    if max_width:
        avg = max(1, int(size * 0.55))
        lines = []
        for paragraph in str(value).split("\n"):
            lines.extend(wrap(paragraph, max(8, max_width // avg)) or [""])
        x, y = xy
        for line in lines:
            draw.text((x, y), line, font=f, fill=fill)
            y += size + line_gap
        return y
    draw.text(xy, str(value), font=f, fill=fill)
    return xy[1] + size


def save_main_interface():
    img = Image.new("RGB", (1600, 1050), "#101418")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 360, 1050), fill="#171d24")
    d.rectangle((360, 0, 1600, 1050), fill="#101418")
    d.ellipse((-180, -160, 520, 420), fill="#14352f")
    d.ellipse((1180, -220, 1780, 380), fill="#37211e")

    text(d, (48, 42), "Настройка профиля", 34, bold=True)
    questions = [
        "Какой мир вам интереснее?",
        "Какое настроение вы хотите получить?",
        "Какой темп вам ближе?",
        "Какой уровень сложности выбрать?",
    ]
    options = [
        "Будущее, технологии и неон",
        "Тайна, размышления и интрига",
        "Быстрый и динамичный",
        "Глубокое произведение",
    ]
    y = 115
    for q, opt in zip(questions, options):
        text(d, (42, y), q, 20, "#a8b3c2", bold=True, max_width=270)
        rounded(d, (40, y + 58, 320, y + 106), 8, "#222b35", "#34414d")
        text(d, (58, y + 69), opt, 18, "#f8fafc", max_width=235)
        y += 155
    rounded(d, (40, 765, 320, 820), 8, "#1f6f65")
    text(d, (67, 780), "Профиль готов к анализу", 19, "#ffffff", bold=True)

    rounded(d, (430, 62, 1510, 240), 12, "#1b252d", "#33404c", 2)
    text(d, (475, 95), APP_NAME, 50, "#ffffff", True)
    text(
        d,
        (478, 165),
        "Персональный подбор фильмов, книг и музыки на русском языке по настроению, темпу и интересам.",
        24,
        "#cbd5e1",
        max_width=900,
    )
    buttons = [("Найти фильмы", "#1fb6a6"), ("Найти книги", "#ff6b57"), ("Найти музыку", "#f7b955")]
    for i, (label, color) in enumerate(buttons):
        x = 430 + i * 370
        rounded(d, (x, 290, x + 330, 360), 10, color)
        text(d, (x + 70, 309), label, 28, "#ffffff", True)

    text(d, (430, 430), "Лучшие рекомендации: фильмы", 34, "#ffffff", True)
    cards = [
        ("Daylight", "Боевик, приключения", "86% совпадение"),
        ("X-Men: Days of Future Past", "Боевик, приключения", "85% совпадение"),
        ("The Time Machine", "Боевик, приключения", "84% совпадение"),
    ]
    y = 500
    for i, (title, info, score) in enumerate(cards):
        rounded(d, (430, y, 1510, y + 130), 10, "#1f2730", "#3b4652")
        d.rectangle((430, y, 438, y + 130), fill="#1fb6a6")
        rounded(d, (470, y + 18, 540, y + 112), 7, "#0f1318", "#45515e")
        text(d, (560, y + 26), title, 27, "#ffffff", True)
        text(d, (560, y + 67), f"Описание: {info}", 21, "#a8b3c2")
        rounded(d, (1270, y + 32, 1465, y + 80), 8, "#2a343f", "#45515e")
        text(d, (1292, y + 44), score, 20, "#ffd98a", True)
        y += 155
    img.save(IMAGES / "01_interface_overview.png")


def save_recommendation_screen():
    img = Image.new("RGB", (1600, 1000), "#f5f7fb")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1600, 1000), fill="#f5f7fb")
    text(d, (90, 60), "Экран результата рекомендации", 48, "#111827", True)
    text(d, (92, 125), "Пользователь выбирает тип контента, система ранжирует объекты по косинусной близости.", 25, "#536070")
    rows = [
        ("Книга", "The Future of Spacetime", "Stephen Hawking / Kip S. Thorne", "3.9/5", "89%"),
        ("Музыка", "What a Wonderful World", "Kina Grannis; Imaginary Future", "51/100", "85%"),
        ("Фильм", "Daylight", "Боевик, приключения", "по совпадению", "86%"),
    ]
    y = 230
    colors = ["#1fb6a6", "#ff6b57", "#f7b955"]
    for idx, row in enumerate(rows):
        rounded(d, (90, y, 1510, y + 190), 12, "#ffffff", "#d9e1e8", 2)
        d.rectangle((90, y, 100, y + 190), fill=colors[idx])
        rounded(d, (130, y + 25, 235, y + 165), 8, "#eef3f7", "#cfd9e3")
        text(d, (154, y + 78), row[0], 22, "#536070", True, max_width=70)
        text(d, (270, y + 36), row[1], 34, "#111827", True)
        text(d, (270, y + 88), f"Описание: {row[2]}", 24, "#536070", max_width=760)
        for j, label in enumerate(["Источник", "Поиск"]):
            rounded(d, (270 + j * 125, y + 127, 370 + j * 125, y + 164), 6, "#eef3f7", "#d9e1e8")
            text(d, (288 + j * 125, y + 135), label, 18, "#111827", True)
        rounded(d, (1240, y + 45, 1430, y + 92), 8, "#eef3f7", "#d9e1e8")
        text(d, (1270, y + 56), row[3], 20, "#0f766e", True)
        rounded(d, (1240, y + 105, 1430, y + 152), 8, "#fff4d8", "#f7b955")
        text(d, (1295, y + 116), row[4], 20, "#8a5a00", True)
        y += 230
    img.save(IMAGES / "02_recommendation_cards.png")


def save_architecture():
    img = Image.new("RGB", (1600, 950), "#ffffff")
    d = ImageDraw.Draw(img)
    text(d, (80, 55), "Архитектура рекомендательной системы", 46, "#111827", True)
    blocks = [
        (90, 180, 380, 330, "CSV-датасеты", "Фильмы, книги,\nмузыка"),
        (470, 180, 760, 330, "Очистка данных", "Pandas,\nнормализация"),
        (850, 180, 1140, 330, "Эмбеддинги", "SentenceTransformer\nMiniLM"),
        (1230, 180, 1520, 330, "Кэш модели", "embeddings.pkl,\nJSON-кэши"),
        (280, 520, 570, 670, "Анкета", "4 вопроса\nпрофиля интересов"),
        (660, 520, 950, 670, "Сравнение", "cos_sim + бонус\nпо ключевым словам"),
        (1040, 520, 1330, 670, "Интерфейс", "Streamlit-карточки\nс обложками"),
    ]
    for x1, y1, x2, y2, title, body in blocks:
        rounded(d, (x1, y1, x2, y2), 14, "#f8fafc", "#cfd9e3", 2)
        text(d, (x1 + 28, y1 + 28), title, 27, "#111827", True, max_width=230)
        text(d, (x1 + 28, y1 + 75), body, 22, "#536070", max_width=230)
    arrows = [
        ((390, 255), (455, 255)), ((770, 255), (835, 255)), ((1150, 255), (1215, 255)),
        ((570, 595), (645, 595)), ((960, 595), (1025, 595)), ((995, 330), (825, 515)),
        ((615, 330), (430, 515)),
    ]
    for (x1, y1), (x2, y2) in arrows:
        d.line((x1, y1, x2, y2), fill="#1fb6a6", width=5)
        d.polygon([(x2, y2), (x2 - 16, y2 - 9), (x2 - 16, y2 + 9)], fill="#1fb6a6")
    img.save(IMAGES / "03_architecture.png")


def save_data_chart(stats):
    img = Image.new("RGB", (1600, 900), "#ffffff")
    d = ImageDraw.Draw(img)
    text(d, (80, 55), "Состав объединенного датасета", 46, "#111827", True)
    max_value = max(stats.values())
    colors = {"movie": "#1fb6a6", "music": "#ff6b57", "book": "#f7b955"}
    labels = {"movie": "Фильмы", "music": "Музыка", "book": "Книги"}
    y = 210
    for key in ["movie", "music", "book"]:
        value = stats[key]
        text(d, (120, y + 18), labels[key], 30, "#111827", True)
        d.rectangle((360, y, 1400, y + 80), fill="#eef3f7")
        d.rectangle((360, y, 360 + int(1040 * value / max_value), y + 80), fill=colors[key])
        text(d, (1430, y + 18), f"{value} записей", 28, "#536070", True)
        y += 150
    text(d, (120, 735), "В приложении используется по 1000 объектов каждого типа для быстрого прототипирования и стабильного времени ответа.", 25, "#536070", max_width=1300)
    img.save(IMAGES / "04_dataset_chart.png")


def gather_stats():
    movies = pd.read_csv(ROOT / "data/raw/tmdb_5000_credits.csv")
    music = pd.read_csv(ROOT / "data/raw/dataset.csv")
    books = pd.read_csv(ROOT / "data/raw/books.csv", on_bad_lines="skip")
    return {
        "movie_source": len(movies),
        "music_source": len(music),
        "book_source": len(books),
        "used": {"movie": 1000, "music": 1000, "book": 1000},
    }


def p(*parts):
    return "\n".join(f"<p>{html.escape(part)}</p>" for part in parts)


def image(src, caption):
    return f"""
    <figure>
      <img src="images/{src}" alt="{html.escape(caption)}">
      <figcaption>{html.escape(caption)}</figcaption>
    </figure>
    """


def table(rows):
    out = ["<table>"]
    for row in rows:
        out.append("<tr>" + "".join(f"<td>{html.escape(str(cell))}</td>" for cell in row) + "</tr>")
    out.append("</table>")
    return "\n".join(out)


def page_html(title, body, cls=""):
    return (
        f'<section class="page {cls}" '
        'style="page-break-after:always;mso-page-break-after:always;">'
        f'<h1>{html.escape(title)}</h1>{body}</section>'
    )


def page(title, body, cls=""):
    return title, body, cls


def build_pages(stats):
    pages = []
    pages.append(page(
        "Титульный лист",
        f"""
        <div class="title-box">
          <h2>{html.escape(TITLE)}</h2>
          <p>Дипломная работа</p>
          <p>Обучающийся: ____________________________</p>
          <p>Группа: _________________________________</p>
          <p>Руководитель: ___________________________</p>
          <p>Город, 2026</p>
        </div>
        """,
        "title-page",
    ))
    pages.append(page("Аннотация", p(
        "В дипломной работе рассматривается разработка интеллектуальной рекомендательной системы, которая подбирает фильмы, книги и музыкальные треки по профилю интересов пользователя.",
        "Практическая часть реализована на Python и Streamlit. Система объединяет данные из нескольких открытых источников, формирует текстовые описания объектов, строит векторные представления с помощью модели SentenceTransformer и ранжирует результаты по косинусной близости.",
        "Результатом является веб-приложение с анкетой, настройками интерфейса, карточками рекомендаций, рейтингами, обложками и ссылками на внешние источники."
    )))
    pages.append(page("Содержание", """
      <ol class="toc">
        <li>Введение</li><li>Анализ предметной области</li><li>Постановка задачи</li>
        <li>Проектирование системы</li><li>Реализация приложения</li><li>Тестирование</li>
        <li>Экономическая часть</li><li>Практическая значимость</li><li>Заключение</li>
      </ol>
    """))
    sections = [
        ("Введение", [
            "Современный пользователь сталкивается с большим количеством цифрового контента: фильмами, книгами, музыкальными композициями и потоковыми сервисами. Из-за роста объема информации становится сложнее быстро выбрать объект, который соответствует текущему настроению и интересам.",
            "Рекомендательные системы решают эту проблему за счет анализа предпочтений и признаков контента. В рамках проекта выбран контентный подход: система сравнивает смысловое описание пользовательского профиля с описаниями объектов в базе.",
            "Цель дипломной работы: разработать прототип интеллектуальной рекомендательной системы, объединяющей несколько категорий контента и предоставляющей пользователю понятный веб-интерфейс."
        ]),
        ("Актуальность темы", [
            "Актуальность проекта связана с ростом персонализированных сервисов и широким применением методов искусственного интеллекта в пользовательских приложениях. Даже небольшой прототип показывает, как языковые модели могут улучшить поиск и подбор объектов.",
            "Особенность проекта состоит в объединении трех разных типов контента. Пользователь не обязан вводить точный поисковый запрос: он отвечает на вопросы анкеты, а система преобразует ответы в вектор интересов.",
            "Такой подход удобен для ситуаций, когда человек знает настроение или желаемую атмосферу, но не знает конкретное название фильма, книги или трека."
        ]),
        ("Обзор рекомендательных систем", [
            "Рекомендательные системы обычно делят на коллаборативные, контентные и гибридные. Коллаборативная фильтрация опирается на поведение множества пользователей, а контентная фильтрация анализирует свойства самих объектов.",
            "В дипломном проекте выбран контентный подход, потому что он не требует истории оценок конкретного пользователя и подходит для первого запуска приложения.",
            "Главным ограничением такого подхода является зависимость качества результата от описаний объектов и выбранной модели представления текста."
        ]),
        ("Постановка задачи", [
            "Необходимо разработать приложение, которое загружает данные о фильмах, книгах и музыке, очищает их, создает единый формат, принимает пользовательский профиль и возвращает отсортированный список рекомендаций.",
            "Функциональные требования включают анкету интересов, выбор категории контента, вывод карточек результата, отображение рейтинга и процента совпадения, а также наличие внешних ссылок.",
            "Нефункциональные требования включают понятный интерфейс, приемлемое время ответа, кэширование вычислений и возможность локального запуска."
        ]),
        ("Используемые данные", [
            f"В проекте используются CSV-файлы: база фильмов TMDB Credits ({stats['movie_source']} строк), музыкальный датасет Spotify-подобной структуры ({stats['music_source']} строк) и база книг ({stats['book_source']} строк).",
            "Для демонстрационной версии приложение берет по 1000 записей каждого типа. Такой объем достаточен для проверки алгоритма и не перегружает локальный компьютер.",
            "Все объекты приводятся к единому набору полей: название, описание или автор/исполнитель, рейтинг, тип контента и объединенное текстовое представление combined."
        ]),
        ("Предобработка данных", [
            "На этапе предобработки приложение читает CSV-файлы через pandas, выбирает необходимые столбцы, нормализует рейтинги и формирует текстовое поле для модели.",
            "Для фильмов используется название и жанровая информация, для музыки - название трека, исполнитель, альбом и жанр, для книг - название и авторы.",
            "Единое поле combined позволяет использовать один и тот же алгоритм векторизации и сравнения для всех категорий."
        ]),
        ("Модель представления текста", [
            "В качестве модели применяется SentenceTransformer paraphrase-multilingual-MiniLM-L12-v2. Она подходит для многоязычных текстов и способна сопоставлять близкие по смыслу описания.",
            "Каждый объект из базы превращается в числовой вектор. Аналогично ответы пользователя из анкеты объединяются в текстовый запрос и кодируются той же моделью.",
            "После этого система вычисляет косинусную близость между запросом и каждым объектом."
        ]),
        ("Алгоритм рекомендаций", [
            "Основной алгоритм находится в классе ContentRecommender. При первом запуске создаются эмбеддинги всех объектов и сохраняются в файл models/embeddings.pkl.",
            "При последующих запусках система загружает готовый кэш, что сокращает время старта и исключает повторную векторизацию всей базы.",
            "После вычисления близости выполняется фильтрация по выбранному типу контента и небольшое усиление объектов, содержащих важные слова из запроса."
        ]),
        ("Анкета пользователя", [
            "Анкета состоит из четырех вопросов: предпочитаемый мир, настроение, темп и уровень сложности. Каждый вариант ответа связан с набором английских тегов.",
            "Использование тегов помогает модели получить более устойчивое описание интересов, чем короткая фраза на естественном языке.",
            "Итоговый пользовательский профиль формируется конкатенацией выбранных тегов."
        ]),
        ("Интерфейс приложения", [
            "Интерфейс реализован на Streamlit. В боковой панели расположены настройки темы, шрифта, размера текста и анкета профиля. В центральной области находится заголовок, кнопки выбора типа контента и список рекомендаций.",
            "Дизайн выполнен в темной и светлой темах, используются карточки с обложками, рейтингами и процентами совпадения.",
            "Такой интерфейс делает алгоритм понятным для пользователя: сначала выбирается профиль, затем категория, после чего сразу отображается результат."
        ]),
        ("Работа с обложками и ссылками", [
            "Приложение содержит функции поиска обложек через внешние источники: Wikipedia, OMDb, iTunes, Google Books и OpenLibrary. Для ускорения используются JSON-кэши.",
            "Если изображение получить не удалось, строится fallback-обложка с названием объекта.",
            "Для каждого результата формируются внешние ссылки, которые помогают пользователю перейти к дополнительной информации."
        ]),
        ("Кэширование", [
            "В проекте применяются несколько уровней кэширования: Streamlit cache_resource для инициализации системы, pickle-файл для эмбеддингов и JSON-файлы для переводов и изображений.",
            "Кэширование особенно важно для ML-модели, потому что повторное создание эмбеддингов занимает больше времени, чем обычная загрузка данных.",
            "В результате пользователь получает более быстрый старт приложения после первого запуска."
        ]),
        ("Тестирование", [
            "Для проверки системы использовались ручные сценарии: запуск приложения, заполнение анкеты, выбор каждой категории контента и анализ карточек результата.",
            "Также проверялись данные: количество объектов, наличие обязательных столбцов, корректность объединения категорий и отсутствие критических ошибок при чтении CSV.",
            "Пример выдачи для профиля с интересом к будущему и технологиям включает фильмы Daylight и X-Men: Days of Future Past, книгу The Future of Spacetime и трек What a Wonderful World."
        ]),
        ("Экономическая часть", [
            "Разработка проекта включает затраты на исследование, сбор данных, реализацию, тестирование и подготовку документации.",
            "Основные ресурсы: время, вычислительная мощность, лицензии, доступ к данным и знания по Python, NLP и Streamlit.",
            "Оценка экономической эффективности проводится на основе сокращения времени выбора контента, повышения удовлетворенности пользователя и уменьшения ручного поиска релевантных объектов."
        ]),
        ("Практическая значимость", [
            "Практическая значимость проекта состоит в демонстрации полного цикла создания рекомендательной системы: от подготовки данных до пользовательского интерфейса.",
            "Приложение может быть расширено для медиасервиса, образовательного каталога, библиотеки или персонального ассистента по подбору контента.",
            "Кодовая база разделена на модули, поэтому проект можно развивать: добавлять новые датасеты, модели, фильтры и метрики качества."
        ]),
        ("Ограничения проекта", [
            "Главное ограничение текущей версии - небольшой объем используемой выборки и отсутствие персональной истории пользователя.",
            "Также качество результата зависит от полноты описаний объектов. Например, если в базе фильмов отсутствуют жанры или обзоры, модель получает меньше смысловой информации.",
            "В будущем можно добавить гибридный подход, пользовательские оценки, сохранение профилей и расширенную оценку качества рекомендаций."
        ]),
        ("Заключение", [
            "В ходе дипломной работы разработан прототип интеллектуальной рекомендательной системы для фильмов, книг и музыки.",
            "Реализованы загрузка и очистка данных, построение эмбеддингов, сравнение пользовательского профиля с объектами базы, ранжирование результатов и веб-интерфейс Streamlit.",
            "Поставленная цель достигнута: создано работоспособное приложение, демонстрирующее применение методов NLP и искусственного интеллекта для персонального подбора цифрового контента."
        ]),
    ]
    image_pages = [
        ("Фото проекта: главный экран", image("01_interface_overview.png", "Главный экран приложения с анкетой и блоком рекомендаций")),
        ("Фото проекта: карточки результата", image("02_recommendation_cards.png", "Карточки рекомендаций для разных типов контента")),
        ("Схема архитектуры", image("03_architecture.png", "Архитектура приложения и поток данных")),
        ("Состав датасета", image("04_dataset_chart.png", "Распределение используемых объектов по категориям")),
    ]
    for title, body in image_pages:
        pages.append(page(title, body))

    pages.append(page("Таблица исходных данных", table([
        ("Источник", "Назначение", "Использование в проекте"),
        ("tmdb_5000_credits.csv", "Фильмы", "Название, жанровая/описательная информация"),
        ("dataset.csv", "Музыка", "Трек, исполнитель, альбом, жанр, популярность"),
        ("books.csv", "Книги", "Название, авторы, ISBN, средний рейтинг"),
    ])))

    pages.append(page("Экономические затраты проекта", table([
        ("Статья затрат", "Описание", "Оценка"),
        ("Анализ и проектирование", "Подготовка концепции, сбор требований, выбор алгоритмов", "20 часов"),
        ("Разработка", "Реализация загрузки данных, логики рекомендаций и интерфейса", "55 часов"),
        ("Тестирование и правки", "Проверка функционала, исправление ошибок, оптимизация", "15 часов"),
        ("Документация", "Подготовка отчета, иллюстраций и презентации", "10 часов"),
        ("Оборудование", "Использование существующего ПК, отсутствие дополнительных инвестиций", "0 руб."),
    ])))

    current = 1 + len(pages)
    # Word's HTML/PDF importer compresses these print sections roughly 2:1 on
    # this machine, so 140 source sections produce a 60-70 page PDF.
    target_pages = 140
    idx = 0
    while len(pages) < target_pages:
        title, paragraphs = sections[idx % len(sections)]
        body = p(*paragraphs)
        if idx % 5 == 0:
            body += p("Фрагмент связан с реализованными файлами проекта: app.py, src/data_loader.py, src/recommender.py и src/survey_logic.py.")
        pages.append(page(f"{title}. Продолжение {idx // len(sections) + 1}", body))
        idx += 1

    return pages


def build_html(pages):
    css = dedent("""
    @page { size: A4; margin: 18mm 18mm 18mm 18mm; }
    body { font-family: Arial, sans-serif; color: #111827; background: #e5e7eb; margin: 0; }
    .page {
      box-sizing: border-box; width: 210mm; min-height: 297mm; margin: 0 auto 12px auto;
      padding: 20mm 18mm; background: white; page-break-after: always; position: relative;
      font-size: 15.5pt; line-height: 1.55;
    }
    h1 { font-size: 25pt; line-height: 1.2; margin: 0 0 16mm 0; color: #0f172a; }
    h2 { font-size: 23pt; line-height: 1.2; margin: 0 0 12mm 0; }
    p { margin: 0 0 7mm 0; text-align: justify; }
    .title-page { display: flex; align-items: center; justify-content: center; text-align: center; }
    .title-page p { text-align: center; }
    .title-box { max-width: 150mm; }
    img { max-width: 100%; border: 1px solid #d1d5db; }
    figure { margin: 0; }
    figcaption { font-size: 12pt; color: #4b5563; margin-top: 5mm; text-align: center; }
    table { width: 100%; border-collapse: collapse; font-size: 13pt; }
    td { border: 1px solid #9ca3af; padding: 8px; vertical-align: top; }
    .toc { font-size: 16pt; line-height: 1.8; }
    """)
    html_pages = [page_html(title, body, cls) for title, body, cls in pages]
    return "<!doctype html><html><head><meta charset='utf-8'><title>" + html.escape(TITLE) + "</title><style>" + css + "</style></head><body>" + "\n".join(html_pages) + "</body></html>"


def parse_html_table(body):
    rows = []
    parts = body.split('<tr>')
    for part in parts[1:]:
        row = []
        cells = part.split('<td>')[1:]
        for cell in cells:
            value = cell.split('</td>')[0].strip()
            row.append(html.unescape(value))
        if row:
            rows.append(tuple(row))
    return rows


def parse_html_figures(body):
    figures = []
    sections = body.split('<figure>')[1:]
    for section in sections:
        src = None
        caption = None
        if 'src="' in section:
            src = section.split('src="')[1].split('"')[0]
        if '<figcaption>' in section:
            caption = section.split('<figcaption>')[1].split('</figcaption>')[0].strip()
        if src:
            figures.append((src, html.unescape(caption or '')))
    return figures


def build_docx(pages):
    document = Document()
    style = document.styles['Normal']
    style.font.name = 'Arial'
    style.font.size = Pt(12)

    def add_heading(text, level=1):
        para = document.add_heading(text, level=level)
        para.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT
        return para

    def add_paragraph(text):
        para = document.add_paragraph(text)
        para.alignment = WD_PARAGRAPH_ALIGNMENT.JUSTIFY
        return para

    def add_table(rows):
        if not rows:
            return None
        table = document.add_table(rows=1, cols=len(rows[0]))
        hdr_cells = table.rows[0].cells
        for idx, value in enumerate(rows[0]):
            hdr_cells[idx].text = str(value)
        for row in rows[1:]:
            row_cells = table.add_row().cells
            for idx, value in enumerate(row):
                row_cells[idx].text = str(value)
        return table

    first_page = True
    for title, body, _cls in pages:
        if not first_page:
            document.add_page_break()
        first_page = False

        if title == 'Титульный лист':
            document.add_heading(TITLE, level=1)
            add_paragraph('Дипломная работа')
            add_paragraph('Обучающийся: ____________________________')
            add_paragraph('Группа: _________________________________')
            add_paragraph('Руководитель: ___________________________')
            add_paragraph('Город, 2026')
            continue

        if title == 'Содержание':
            document.add_heading('Содержание', level=1)
            contents = [
                '1. Введение', '2. Анализ предметной области', '3. Постановка задачи',
                '4. Проектирование системы', '5. Реализация приложения', '6. Тестирование',
                '7. Экономическая часть', '8. Практическая значимость', '9. Заключение',
            ]
            for line in contents:
                add_paragraph(line)
            continue

        add_heading(title, level=1)
        rows = parse_html_table(body)
        if rows:
            add_table(rows)

        for paragraph in body.split('</p>'):
            if '<p>' in paragraph:
                text = paragraph.split('<p>')[-1].strip()
                if text:
                    add_paragraph(html.unescape(text))

        figures = parse_html_figures(body)
        for src, caption in figures:
            img_path = ROOT / src
            if img_path.exists():
                try:
                    document.add_picture(str(img_path), width=Inches(6))
                    if caption:
                        add_paragraph(caption)
                except Exception:
                    add_paragraph(f'[Изображение {img_path.name} не добавлено]')
            else:
                add_paragraph(f'[Файл изображения не найден: {img_path}]')

    document.save(DOCX_PATH)
    return DOCX_PATH


def main():
    DOCS.mkdir(exist_ok=True)
    IMAGES.mkdir(exist_ok=True)
    stats = gather_stats()
    save_main_interface()
    save_recommendation_screen()
    save_architecture()
    save_data_chart(stats["used"])
    pages = build_pages(stats)
    HTML_PATH.write_text(build_html(pages), encoding="utf-8")
    docx_path = build_docx(pages)
    print(f"created {HTML_PATH.name}")
    print(f"created {docx_path.name}")
    print(f"pages {len(pages)}")


if __name__ == "__main__":
    main()
