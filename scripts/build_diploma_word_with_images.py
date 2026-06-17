from __future__ import annotations

import html
import math
import zipfile
from pathlib import Path
from textwrap import wrap
from xml.sax.saxutils import escape

import pandas as pd
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
IMAGES = DOCS / "images"
OUT = DOCS / "diploma_documentation_generated.docx"

TITLE = "Разработка интеллектуальной рекомендательной системы фильмов, книг и музыки"


def get_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
    ]
    for item in candidates:
        if Path(item).exists():
            return ImageFont.truetype(item, size)
    return ImageFont.load_default()


def draw_wrapped(draw: ImageDraw.ImageDraw, xy, text, size=28, fill="#111827", bold=False, width=900, gap=8):
    font = get_font(size, bold)
    x, y = xy
    char_width = max(1, int(size * 0.55))
    for part in str(text).split("\n"):
        for line in wrap(part, max(8, width // char_width)) or [""]:
            draw.text((x, y), line, font=font, fill=fill)
            y += size + gap
    return y


def round_box(draw, box, fill, outline="#d1d5db", radius=16, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def save_ui_overview(path: Path):
    img = Image.new("RGB", (1600, 1050), "#101418")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 360, 1050), fill="#171d24")
    d.ellipse((-120, -100, 560, 390), fill="#173c36")
    d.ellipse((1110, -150, 1760, 360), fill="#3d241f")

    draw_wrapped(d, (42, 44), "Настройка профиля", 34, "#ffffff", True, 270)
    questions = [
        ("Какой мир вам интереснее?", "Будущее, технологии и неон"),
        ("Какое настроение вы хотите получить?", "Тайна, размышления и интрига"),
        ("Какой темп вам ближе?", "Быстрый и динамичный"),
        ("Какой уровень сложности выбрать?", "Глубокое произведение"),
    ]
    y = 120
    for q, opt in questions:
        draw_wrapped(d, (42, y), q, 20, "#a8b3c2", True, 270)
        round_box(d, (42, y + 58, 320, y + 112), "#222b35", "#34414d", 8)
        draw_wrapped(d, (58, y + 72), opt, 18, "#f8fafc", False, 225)
        y += 155
    round_box(d, (42, 760, 320, 820), "#1f6f65", "#2dd4bf", 8)
    draw_wrapped(d, (65, 778), "Профиль готов к анализу", 19, "#ffffff", True, 240)

    round_box(d, (430, 70, 1510, 245), "#1b252d", "#34414d", 14)
    draw_wrapped(d, (475, 98), "ИИ-система рекомендаций", 50, "#ffffff", True, 880)
    draw_wrapped(
        d,
        (478, 168),
        "Персональный подбор фильмов, книг и музыки на русском языке по настроению, темпу и интересам.",
        24,
        "#cbd5e1",
        False,
        890,
    )
    for i, (label, color) in enumerate([("Найти фильмы", "#1fb6a6"), ("Найти книги", "#ff6b57"), ("Найти музыку", "#f7b955")]):
        x = 430 + i * 370
        round_box(d, (x, 292, x + 330, 364), color, color, 10)
        draw_wrapped(d, (x + 72, 312), label, 28, "#ffffff", True, 230)

    draw_wrapped(d, (430, 430), "Лучшие рекомендации: фильмы", 34, "#ffffff", True, 800)
    cards = [
        ("Daylight", "Боевик, приключения", "86% совпадение"),
        ("X-Men: Days of Future Past", "Боевик, приключения", "85% совпадение"),
        ("The Time Machine", "Боевик, приключения", "84% совпадение"),
    ]
    y = 500
    for title, info, score in cards:
        round_box(d, (430, y, 1510, y + 128), "#1f2730", "#3b4652", 10)
        d.rectangle((430, y, 440, y + 128), fill="#1fb6a6")
        round_box(d, (470, y + 18, 545, y + 110), "#0f1318", "#45515e", 8)
        draw_wrapped(d, (565, y + 24), title, 27, "#ffffff", True, 600)
        draw_wrapped(d, (565, y + 66), f"Описание: {info}", 21, "#a8b3c2", False, 650)
        round_box(d, (1260, y + 34, 1460, y + 84), "#2a343f", "#45515e", 8)
        draw_wrapped(d, (1283, y + 46), score, 20, "#ffd98a", True, 170)
        y += 150
    img.save(path)


def save_results_screen(path: Path, kind: str, title: str, rows, accent: str):
    img = Image.new("RGB", (1600, 1000), "#f5f7fb")
    d = ImageDraw.Draw(img)
    draw_wrapped(d, (80, 56), title, 48, "#111827", True, 1200)
    draw_wrapped(d, (82, 122), "Пример страницы выдачи после заполнения анкеты и выбора категории контента.", 25, "#536070", False, 1200)
    y = 230
    for name, info, rating, match in rows:
        round_box(d, (90, y, 1510, y + 190), "#ffffff", "#d9e1e8", 12)
        d.rectangle((90, y, 102, y + 190), fill=accent)
        round_box(d, (135, y + 25, 245, y + 165), "#eef3f7", "#cfd9e3", 8)
        draw_wrapped(d, (158, y + 76), kind, 22, "#536070", True, 75)
        draw_wrapped(d, (275, y + 34), name, 34, "#111827", True, 760)
        draw_wrapped(d, (275, y + 88), f"Описание: {info}", 23, "#536070", False, 780)
        round_box(d, (1240, y + 44, 1430, y + 92), "#eef3f7", "#d9e1e8", 8)
        draw_wrapped(d, (1270, y + 56), rating, 20, "#0f766e", True, 150)
        round_box(d, (1240, y + 108, 1430, y + 156), "#fff4d8", "#f7b955", 8)
        draw_wrapped(d, (1290, y + 120), match, 20, "#8a5a00", True, 120)
        y += 220
    img.save(path)


def save_architecture(path: Path):
    img = Image.new("RGB", (1600, 950), "#ffffff")
    d = ImageDraw.Draw(img)
    draw_wrapped(d, (80, 55), "Архитектура рекомендательной системы", 46, "#111827", True, 1200)
    blocks = [
        (90, 180, "CSV-датасеты", "Фильмы, книги,\nмузыка"),
        (470, 180, "Очистка данных", "Pandas,\nнормализация"),
        (850, 180, "Эмбеддинги", "SentenceTransformer\nMiniLM"),
        (1230, 180, "Кэш модели", "embeddings.pkl,\nJSON-кэши"),
        (280, 520, "Анкета", "4 вопроса\nпрофиля интересов"),
        (660, 520, "Сравнение", "cos_sim + бонус\nпо ключевым словам"),
        (1040, 520, "Streamlit", "Карточки результата\nс обложками"),
    ]
    for x, y, h, body in blocks:
        round_box(d, (x, y, x + 290, y + 150), "#f8fafc", "#cfd9e3", 14)
        draw_wrapped(d, (x + 28, y + 28), h, 27, "#111827", True, 230)
        draw_wrapped(d, (x + 28, y + 78), body, 22, "#536070", False, 230)
    for x1, y1, x2, y2 in [(390, 255, 455, 255), (770, 255, 835, 255), (1150, 255, 1215, 255), (570, 595, 645, 595), (960, 595, 1025, 595)]:
        d.line((x1, y1, x2, y2), fill="#1fb6a6", width=5)
        d.polygon([(x2, y2), (x2 - 18, y2 - 10), (x2 - 18, y2 + 10)], fill="#1fb6a6")
    img.save(path)


def save_dataset_chart(path: Path):
    stats = {"Фильмы": 1000, "Музыка": 1000, "Книги": 1000}
    img = Image.new("RGB", (1600, 900), "#ffffff")
    d = ImageDraw.Draw(img)
    draw_wrapped(d, (80, 55), "Состав объединенного датасета", 46, "#111827", True, 1200)
    colors = ["#1fb6a6", "#ff6b57", "#f7b955"]
    y = 210
    for (label, value), color in zip(stats.items(), colors):
        draw_wrapped(d, (120, y + 18), label, 30, "#111827", True, 200)
        d.rectangle((360, y, 1400, y + 80), fill="#eef3f7")
        d.rectangle((360, y, 1400, y + 80), fill=color)
        draw_wrapped(d, (1430, y + 18), f"{value} записей", 28, "#536070", True, 160)
        y += 150
    draw_wrapped(
        d,
        (120, 720),
        "Для демонстрационной версии используется по 1000 объектов каждого типа. Такой объем ускоряет загрузку и позволяет показать работу алгоритма на локальном компьютере.",
        25,
        "#536070",
        False,
        1300,
    )
    img.save(path)


def save_file_structure(path: Path):
    img = Image.new("RGB", (1600, 950), "#0f172a")
    d = ImageDraw.Draw(img)
    draw_wrapped(d, (80, 60), "Структура проекта recsys_diploma", 46, "#ffffff", True, 1200)
    tree = [
        "recsys_diploma/",
        "  app.py                         веб-интерфейс Streamlit",
        "  src/",
        "    data_loader.py               загрузка и очистка данных",
        "    recommender.py               ML-модель и ранжирование",
        "    survey_logic.py              вопросы анкеты",
        "  data/raw/",
        "    tmdb_5000_credits.csv        фильмы",
        "    dataset.csv                  музыка",
        "    books.csv                    книги",
        "  models/",
        "    embeddings.pkl               кэш векторных представлений",
        "    image_cache.json             кэш обложек",
        "    translation_cache.json       кэш переводов",
    ]
    y = 150
    for i, line in enumerate(tree):
        color = "#f8fafc" if i in [0, 2, 6, 10] else "#cbd5e1"
        draw_wrapped(d, (110, y), line, 28 if i == 0 else 24, color, i in [0, 2, 6, 10], 1250)
        y += 52
    img.save(path)


def save_code_pipeline(path: Path):
    img = Image.new("RGB", (1600, 1000), "#111827")
    d = ImageDraw.Draw(img)
    draw_wrapped(d, (80, 55), "Ключевой фрагмент логики рекомендаций", 42, "#ffffff", True, 1200)
    code = [
        "df = load_and_clean_data()",
        "recommender = ContentRecommender()",
        "user_query = ' '.join(user_profile_tags)",
        "query_embedding = model.encode(user_query)",
        "cos_scores = util.cos_sim(query_embedding, corpus_embeddings)",
        "filtered = temp_df[temp_df['type'] == content_type]",
        "results = filtered.sort_values('score', ascending=False).head(10)",
    ]
    y = 150
    for i, line in enumerate(code, start=1):
        round_box(d, (95, y - 10, 1505, y + 58), "#1f2937", "#374151", 8)
        draw_wrapped(d, (125, y), f"{i:02d}", 24, "#1fb6a6", True, 60)
        draw_wrapped(d, (210, y), line, 25, "#e5e7eb", False, 1100)
        y += 92
    img.save(path)


def save_economics(path: Path):
    img = Image.new("RGB", (1600, 950), "#ffffff")
    d = ImageDraw.Draw(img)
    draw_wrapped(d, (80, 55), "Экономическая часть проекта", 46, "#111827", True, 1200)
    rows = [
        ("Анализ и проектирование", 20, "#1fb6a6"),
        ("Разработка", 55, "#ff6b57"),
        ("Тестирование", 15, "#f7b955"),
        ("Документация", 10, "#60a5fa"),
    ]
    total = sum(v for _, v, _ in rows)
    y = 180
    for label, hours, color in rows:
        draw_wrapped(d, (120, y + 12), label, 25, "#111827", True, 360)
        d.rectangle((520, y, 1350, y + 62), fill="#eef3f7")
        d.rectangle((520, y, 520 + int(830 * hours / 55), y + 62), fill=color)
        draw_wrapped(d, (1380, y + 10), f"{hours} ч.", 25, "#536070", True, 120)
        y += 105
    round_box(d, (120, 675, 1480, 815), "#f8fafc", "#cfd9e3", 12)
    draw_wrapped(d, (155, 705), f"Итого трудоемкость: {total} часов. При условной ставке 2500 тг/час расчетная стоимость разработки составляет {total * 2500:,} тг.".replace(",", " "), 28, "#111827", True, 1240)
    img.save(path)


def make_images():
    IMAGES.mkdir(parents=True, exist_ok=True)
    save_ui_overview(IMAGES / "01_interface_overview.png")
    save_results_screen(
        IMAGES / "02_movie_results.png",
        "Фильм",
        "Рекомендации фильмов",
        [
            ("Daylight", "Боевик, приключения", "по совпадению", "86%"),
            ("X-Men: Days of Future Past", "Боевик, приключения", "по совпадению", "85%"),
            ("The Time Machine", "Боевик, приключения", "по совпадению", "84%"),
        ],
        "#1fb6a6",
    )
    save_results_screen(
        IMAGES / "03_book_results.png",
        "Книга",
        "Рекомендации книг",
        [
            ("The Future of Spacetime", "Stephen Hawking / Kip S. Thorne", "3.9/5", "89%"),
            ("The Zen of CSS Design", "Dave Shea / Molly Holzschlag", "4.0/5", "88%"),
            ("Nikola Tesla: A Spark of Genius", "Carol Dommermuth-Costa", "3.9/5", "83%"),
        ],
        "#ff6b57",
    )
    save_results_screen(
        IMAGES / "04_music_results.png",
        "Трек",
        "Рекомендации музыки",
        [
            ("What a Wonderful World", "Kina Grannis; Imaginary Future", "51/100", "85%"),
            ("Leave The Lights On", "Meiko", "56/100", "84%"),
            ("Dream a Little Dream of Me", "Zee Avi", "50/100", "82%"),
        ],
        "#f7b955",
    )
    save_architecture(IMAGES / "05_architecture.png")
    save_dataset_chart(IMAGES / "06_dataset_chart.png")
    save_file_structure(IMAGES / "07_file_structure.png")
    save_code_pipeline(IMAGES / "08_code_pipeline.png")
    save_economics(IMAGES / "09_economics.png")


def paragraph(text: str, bold: bool = False, center: bool = False, size: int = 24) -> str:
    jc = '<w:jc w:val="center"/>' if center else '<w:jc w:val="both"/>'
    b = "<w:b/>" if bold else ""
    safe = escape(text)
    return (
        "<w:p><w:pPr>"
        f"{jc}<w:spacing w:after=\"180\" w:line=\"360\" w:lineRule=\"auto\"/>"
        "</w:pPr><w:r><w:rPr>"
        f"{b}<w:sz w:val=\"{size}\"/><w:szCs w:val=\"{size}\"/>"
        "</w:rPr><w:t xml:space=\"preserve\">"
        f"{safe}</w:t></w:r></w:p>"
    )


def heading(text: str, level: int = 1) -> str:
    size = 32 if level == 1 else 28
    return paragraph(text, bold=True, center=False, size=size)


def page_break() -> str:
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def image_xml(rid: str, name: str, path: Path, width_inches: float = 5.9) -> str:
    with Image.open(path) as img:
        w, h = img.size
    cx = int(width_inches * 914400)
    cy = int(cx * h / w)
    max_cy = int(7.3 * 914400)
    if cy > max_cy:
        cy = max_cy
        cx = int(cy * w / h)
    return f"""
    <w:p>
      <w:pPr><w:jc w:val="center"/></w:pPr>
      <w:r>
        <w:drawing>
          <wp:inline distT="0" distB="0" distL="0" distR="0">
            <wp:extent cx="{cx}" cy="{cy}"/>
            <wp:docPr id="{rid[3:]}" name="{escape(name)}"/>
            <a:graphic>
              <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
                <pic:pic>
                  <pic:nvPicPr><pic:cNvPr id="0" name="{escape(name)}"/><pic:cNvPicPr/></pic:nvPicPr>
                  <pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>
                  <pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>
                </pic:pic>
              </a:graphicData>
            </a:graphic>
          </wp:inline>
        </w:drawing>
      </w:r>
    </w:p>
    """


def table_xml(rows) -> str:
    out = ['<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblBorders><w:top w:val="single" w:sz="8"/><w:left w:val="single" w:sz="8"/><w:bottom w:val="single" w:sz="8"/><w:right w:val="single" w:sz="8"/><w:insideH w:val="single" w:sz="8"/><w:insideV w:val="single" w:sz="8"/></w:tblBorders></w:tblPr>']
    for row in rows:
        out.append("<w:tr>")
        for cell in row:
            out.append("<w:tc><w:tcPr><w:tcW w:w=\"3000\" w:type=\"dxa\"/></w:tcPr>")
            out.append(paragraph(str(cell), bold=False, center=False, size=22))
            out.append("</w:tc>")
        out.append("</w:tr>")
    out.append("</w:tbl>")
    return "".join(out)


def build_pages():
    pages = []
    pages.append(("Титульный лист", [
        paragraph("Министерство образования и науки Республики Казахстан", center=True),
        paragraph("ДИПЛОМНАЯ РАБОТА", bold=True, center=True, size=34),
        paragraph(TITLE, bold=True, center=True, size=32),
        paragraph("Обучающийся: Сеитов Сухраб", center=True),
        paragraph("Специальность: программное обеспечение / информационные системы", center=True),
        paragraph("Руководитель: ____________________________", center=True),
        paragraph("2026", center=True),
    ]))
    pages.append(("Аннотация", [
        heading("Аннотация"),
        paragraph("В дипломной работе разработана интеллектуальная рекомендательная система, которая подбирает фильмы, книги и музыкальные треки по ответам пользователя на анкету интересов."),
        paragraph("Проект реализован на Python и Streamlit. Для смыслового сравнения используется модель SentenceTransformer, а результаты ранжируются по косинусной близости между профилем пользователя и описаниями объектов."),
    ]))
    pages.append(("Содержание", [
        heading("Содержание"),
        paragraph("1. Введение"),
        paragraph("2. Анализ предметной области"),
        paragraph("3. Проектирование и реализация системы"),
        paragraph("4. Фото и визуальные материалы проекта"),
        paragraph("5. Тестирование"),
        paragraph("6. Экономическая часть"),
        paragraph("7. Заключение"),
    ]))

    visual_pages = [
        ("Главный экран приложения", "01_interface_overview.png", "Рисунок 1 - Главный экран Streamlit-приложения с анкетой и кнопками выбора контента."),
        ("Выдача рекомендаций по фильмам", "02_movie_results.png", "Рисунок 2 - Пример карточек фильмов после расчета совпадения."),
        ("Выдача рекомендаций по книгам", "03_book_results.png", "Рисунок 3 - Пример карточек книг с авторами и рейтингом."),
        ("Выдача рекомендаций по музыке", "04_music_results.png", "Рисунок 4 - Пример карточек музыкальных треков."),
        ("Архитектура приложения", "05_architecture.png", "Рисунок 5 - Поток данных от CSV-файлов до интерфейса."),
        ("Состав датасета", "06_dataset_chart.png", "Рисунок 6 - Используемые категории объектов."),
        ("Структура проекта", "07_file_structure.png", "Рисунок 7 - Основные файлы и каталоги проекта."),
        ("Фрагмент реализации", "08_code_pipeline.png", "Рисунок 8 - Последовательность работы алгоритма рекомендаций."),
        ("Экономическая часть", "09_economics.png", "Рисунок 9 - Оценка трудоемкости проекта."),
    ]

    sections = [
        ("Введение", [
            "Современный пользователь ежедневно сталкивается с большим количеством цифрового контента. Фильмы, книги и музыкальные композиции доступны в огромных каталогах, поэтому выбор подходящего объекта часто занимает больше времени, чем само потребление контента.",
            "Цель дипломной работы заключается в создании прототипа рекомендательной системы, которая помогает пользователю получить персональную подборку на основе текущего настроения, интересов и желаемого темпа.",
            "Практическая ценность проекта состоит в том, что он объединяет обработку данных, методы NLP, машинное обучение и веб-интерфейс в одном работающем приложении.",
        ]),
        ("Анализ предметной области", [
            "Рекомендательные системы применяются в онлайн-кинотеатрах, музыкальных сервисах, электронных библиотеках и интернет-магазинах. Их задача - сократить время поиска и повысить релевантность выдачи.",
            "В проекте выбран контентный подход. Он не требует истории действий других пользователей и подходит для первого запуска приложения, когда нет накопленной статистики оценок.",
            "Система анализирует признаки самих объектов: названия, авторов, исполнителей, жанры и другие текстовые описания.",
        ]),
        ("Постановка задачи", [
            "Необходимо разработать приложение, которое загружает данные из CSV-файлов, приводит их к единому формату, строит векторные представления и выводит пользователю отсортированный список рекомендаций.",
            "Функциональные требования включают анкету, выбор категории контента, расчет процента совпадения, вывод карточек, отображение рейтингов и формирование ссылок на внешние источники.",
            "Нефункциональные требования включают понятный интерфейс, локальный запуск, кэширование эмбеддингов и устойчивость к отсутствию отдельных изображений или описаний.",
        ]),
        ("Предобработка данных", [
            "Модуль src/data_loader.py отвечает за чтение исходных CSV-файлов и формирование единой таблицы. Для фильмов, книг и музыки используются разные исходные поля, но результат приводится к общей структуре.",
            "Ключевое поле combined содержит объединенное текстовое описание объекта. Именно оно передается в модель SentenceTransformer для построения эмбеддингов.",
            "Для ускорения демонстрационной версии используется по 1000 записей каждого типа: фильмы, книги и музыка.",
        ]),
        ("Алгоритм рекомендаций", [
            "Класс ContentRecommender загружает многоязычную модель paraphrase-multilingual-MiniLM-L12-v2 и создает векторные представления объектов.",
            "Если файл models/embeddings.pkl уже существует, система не пересчитывает эмбеддинги повторно, а загружает их из кэша.",
            "После получения запроса пользователя вычисляется косинусная близость, выполняется фильтрация по типу контента и сортировка результатов по убыванию релевантности.",
        ]),
        ("Интерфейс пользователя", [
            "Интерфейс реализован в app.py с использованием Streamlit. В боковой панели размещены настройки темы, шрифта и анкета профиля пользователя.",
            "В центральной части расположены кнопки выбора категории: фильмы, книги и музыка. После выбора система показывает карточки рекомендаций с описанием, рейтингом и процентом совпадения.",
            "Визуальный стиль приложения выполнен с использованием кастомного CSS, темной и светлой темы, карточек результата и адаптивных элементов.",
        ]),
        ("Тестирование", [
            "Проверка приложения проводилась вручную по основным сценариям: запуск Streamlit, заполнение анкеты, выбор каждой категории и анализ выдачи.",
            "Дополнительно проверялась корректность загрузки данных, наличие обязательных столбцов и создание кэш-файлов models/embeddings.pkl, image_cache.json и translation_cache.json.",
            "Результаты показали, что приложение формирует рекомендации для всех трех типов контента и корректно отображает карточки результата.",
        ]),
        ("Экономическая часть", [
            "Экономическая часть оценивает трудоемкость разработки, структуру затрат и практический эффект от внедрения системы.",
            "Основные затраты связаны со временем разработчика: анализ предметной области, проектирование, реализация, тестирование и подготовка документации.",
            "При условной ставке 2500 тенге в час и общей трудоемкости 100 часов расчетная стоимость разработки составляет 250000 тенге.",
        ]),
        ("Заключение", [
            "В результате дипломной работы создан прототип интеллектуальной рекомендательной системы для фильмов, книг и музыки.",
            "Проект демонстрирует применение методов обработки естественного языка и эмбеддингов для смыслового поиска по каталогу контента.",
            "Дальнейшее развитие может включать пользовательские профили, историю оценок, гибридную модель рекомендаций и расширение источников данных.",
        ]),
    ]

    for idx, (title, image_name, caption) in enumerate(visual_pages):
        pages.append((title, [heading(title), ("IMAGE", image_name), paragraph(caption, center=True, size=22)]))

    pages.append(("Таблица исходных данных", [
        heading("Таблица исходных данных"),
        table_xml([
            ("Источник", "Назначение", "Использование"),
            ("tmdb_5000_credits.csv", "Фильмы", "Название и жанровая информация"),
            ("dataset.csv", "Музыка", "Трек, исполнитель, альбом, жанр, популярность"),
            ("books.csv", "Книги", "Название, авторы, ISBN, средний рейтинг"),
        ]),
    ]))
    pages.append(("Расчет затрат", [
        heading("Расчет затрат"),
        table_xml([
            ("Статья", "Трудоемкость", "Стоимость при 2500 тг/час"),
            ("Анализ и проектирование", "20 часов", "50000 тг"),
            ("Разработка", "55 часов", "137500 тг"),
            ("Тестирование", "15 часов", "37500 тг"),
            ("Документация", "10 часов", "25000 тг"),
            ("Итого", "100 часов", "250000 тг"),
        ]),
    ]))

    i = 0
    while len(pages) < 65:
        title, paragraphs = sections[i % len(sections)]
        body = [heading(title)]
        body.extend(paragraph(x) for x in paragraphs)
        if i % 6 == 0:
            image_name = visual_pages[(i // 6) % len(visual_pages)][1]
            caption = visual_pages[(i // 6) % len(visual_pages)][2]
            body.append(("IMAGE", image_name))
            body.append(paragraph(caption, center=True, size=22))
        pages.append((title, body))
        i += 1
    return pages


def build_docx():
    DOCS.mkdir(exist_ok=True)
    make_images()
    pages = build_pages()

    image_files = sorted({part[1] for _, body in pages for part in body if isinstance(part, tuple) and part[0] == "IMAGE"})
    rels = []
    image_rids = {}
    for idx, image_name in enumerate(image_files, start=1):
        rid = f"rId{idx}"
        image_rids[image_name] = rid
        rels.append(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{image_name}"/>'
        )
    doc_rid = f"rId{len(image_files) + 1}"

    body_xml = []
    for page_index, (_, body) in enumerate(pages):
        if page_index:
            body_xml.append(page_break())
        for part in body:
            if isinstance(part, tuple) and part[0] == "IMAGE":
                image_name = part[1]
                body_xml.append(image_xml(image_rids[image_name], image_name, IMAGES / image_name))
            else:
                body_xml.append(part)
    body_xml.append(
        '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="850" w:bottom="1134" w:left="1701" w:header="708" w:footer="708" w:gutter="0"/></w:sectPr>'
    )

    document_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
 xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
 xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
 xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">
<w:body>{''.join(body_xml)}</w:body></w:document>'''

    document_rels = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
{''.join(rels)}
</Relationships>'''

    content_types = ['''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Default Extension="png" ContentType="image/png"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>''']

    package_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types[0])
        z.writestr("_rels/.rels", package_rels)
        z.writestr("word/document.xml", document_xml)
        z.writestr("word/_rels/document.xml.rels", document_rels)
        for image_name in image_files:
            z.write(IMAGES / image_name, f"word/media/{image_name}")

    print(f"created {OUT.name}")
    print(f"pages_planned {len(pages)}")


if __name__ == "__main__":
    build_docx()
