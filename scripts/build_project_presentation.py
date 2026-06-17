from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "docs"
IMAGES_DIR = DOCS_DIR / "images"
OUTPUT_PATH = DOCS_DIR / "recsys_diploma_presentation.pptx"

ACCENT = RGBColor(31, 182, 166)
ACCENT_ALT = RGBColor(255, 107, 87)
TEXT = RGBColor(17, 24, 39)
MUTED = RGBColor(84, 96, 112)
BG = RGBColor(245, 247, 251)
WHITE = RGBColor(255, 255, 255)


def count_rows() -> dict[str, int]:
    raw_dir = BASE_DIR / "data" / "raw"
    counts = {}
    counts["movies"] = len(pd.read_csv(raw_dir / "tmdb_5000_credits.csv"))
    counts["music"] = len(pd.read_csv(raw_dir / "dataset.csv"))
    counts["books"] = len(
        pd.read_csv(
            raw_dir / "books.csv",
            dtype={"isbn": str, "isbn13": str},
            on_bad_lines="skip",
        )
    )
    return counts


def set_background(slide):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG


def add_header(slide, title: str, subtitle: str | None = None):
    bar = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        Inches(0),
        Inches(0),
        Inches(13.333),
        Inches(0.8),
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.16), Inches(8.8), Inches(0.35))
    title_frame = title_box.text_frame
    title_frame.clear()
    p = title_frame.paragraphs[0]
    p.text = title
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = WHITE

    if subtitle:
        subtitle_box = slide.shapes.add_textbox(Inches(0.7), Inches(0.95), Inches(11.8), Inches(0.45))
        subtitle_frame = subtitle_box.text_frame
        subtitle_frame.clear()
        p = subtitle_frame.paragraphs[0]
        p.text = subtitle
        p.font.size = Pt(14)
        p.font.color.rgb = MUTED


def add_footer(slide, page_number: int):
    line = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        Inches(0.65),
        Inches(7.0),
        Inches(12.0),
        Inches(0.02),
    )
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT_ALT
    line.line.fill.background()

    footer_box = slide.shapes.add_textbox(Inches(0.7), Inches(7.05), Inches(11.8), Inches(0.25))
    footer_frame = footer_box.text_frame
    footer_frame.clear()
    p = footer_frame.paragraphs[0]
    p.text = f"Дипломный проект • ИИ-рекомендательная система • {page_number}"
    p.font.size = Pt(10)
    p.font.color.rgb = MUTED
    p.alignment = PP_ALIGN.RIGHT


def add_bullets(slide, items: list[str], left: float, top: float, width: float, height: float):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    frame.clear()

    for index, item in enumerate(items):
        p = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(20)
        p.font.color.rgb = TEXT
        p.space_after = Pt(9)
        p.bullet = True


def add_text_block(slide, text: str, left: float, top: float, width: float, height: float, size: int = 20):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    frame.clear()
    p = frame.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.color.rgb = TEXT


def add_image(slide, image_name: str, left: float, top: float, width: float, height: float):
    slide.shapes.add_picture(str(IMAGES_DIR / image_name), Inches(left), Inches(top), width=Inches(width), height=Inches(height))


def add_two_column_slide(slide, title: str, bullets: list[str], image_name: str, subtitle: str | None, page: int):
    set_background(slide)
    add_header(slide, title, subtitle)
    add_bullets(slide, bullets, left=0.7, top=1.55, width=5.7, height=4.9)
    add_image(slide, image_name, left=7.0, top=1.55, width=5.6, height=4.5)
    add_footer(slide, page)


def build_presentation():
    counts = count_rows()
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # 1. Title
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)

    hero = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(0.7),
        Inches(0.8),
        Inches(11.9),
        Inches(5.8),
    )
    hero.fill.solid()
    hero.fill.fore_color.rgb = WHITE
    hero.line.color.rgb = ACCENT

    title_box = slide.shapes.add_textbox(Inches(1.1), Inches(1.35), Inches(7.0), Inches(1.8))
    tf = title_box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = "Разработка интеллектуальной\nрекомендательной системы\nфильмов, книг и музыки"
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = TEXT

    sub_box = slide.shapes.add_textbox(Inches(1.15), Inches(3.6), Inches(5.8), Inches(1.0))
    tf = sub_box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = "Дипломный проект на Python, Streamlit и SentenceTransformer"
    p.font.size = Pt(18)
    p.font.color.rgb = MUTED

    add_image(slide, "01_interface_overview.png", left=8.0, top=1.45, width=3.9, height=3.9)
    add_footer(slide, 1)

    # 2. Relevance
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_two_column_slide(
        slide,
        "Актуальность проекта",
        [
            "Пользователь сталкивается с перегрузкой контентом и тратит много времени на выбор.",
            "Фильмы, книги и музыка обычно находятся на разных платформах и подбираются разрозненно.",
            "Персонализация по настроению и интересам делает поиск контента быстрее и удобнее.",
        ],
        "02_recommendation_cards.png",
        "Почему задача рекомендаций остается востребованной",
        2,
    )

    # 3. Goal and tasks
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_two_column_slide(
        slide,
        "Цель и задачи",
        [
            "Цель: разработать интеллектуальную систему персональных рекомендаций мультимедийного контента.",
            "Подготовить и унифицировать данные по фильмам, книгам и музыке.",
            "Реализовать семантический поиск на основе эмбеддингов.",
            "Создать удобный веб-интерфейс и сценарий работы с результатами.",
        ],
        "07_file_structure.png",
        "От постановки задачи до рабочего прототипа",
        3,
    )

    # 4. Stack
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, "Технологический стек", "Ключевые инструменты реализации")
    add_bullets(
        slide,
        [
            "Python - основной язык разработки.",
            "Streamlit - веб-интерфейс и интерактивный сценарий.",
            "pandas - загрузка и подготовка данных.",
            "sentence-transformers / transformers / torch - модель эмбеддингов.",
            "CSV и JSON - локальное хранение датасетов и кэшей.",
        ],
        left=0.8,
        top=1.6,
        width=5.8,
        height=4.8,
    )
    add_image(slide, "08_code_pipeline.png", left=7.0, top=1.65, width=5.5, height=4.35)
    add_footer(slide, 4)

    # 5. Architecture
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_two_column_slide(
        slide,
        "Архитектура системы",
        [
            "`app.py` отвечает за интерфейс, карточки рекомендаций и сценарии пользователя.",
            "`data_loader.py` загружает и нормализует данные в единый формат.",
            "`recommender.py` строит эмбеддинги и вычисляет рекомендации.",
            "`survey_logic.py` формирует профиль интересов через анкету.",
        ],
        "03_architecture.png",
        "Разделение проекта на модули упрощает развитие и поддержку",
        5,
    )

    # 6. Data
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, "Используемые данные", "Локальные датасеты и единая структура контента")
    add_bullets(
        slide,
        [
            f"Фильмы: `tmdb_5000_credits.csv` - {counts['movies']} записей.",
            f"Музыка: `dataset.csv` - {counts['music']} записей.",
            f"Книги: `books.csv` - {counts['books']} записей.",
            "В прототипе используется по 1000 объектов из каждой категории для ускорения работы.",
            "Каждый объект приводится к полям: title, info, rating, rating_label, combined, type.",
        ],
        left=0.8,
        top=1.55,
        width=6.0,
        height=4.9,
    )
    add_image(slide, "04_dataset_chart.png", left=7.1, top=1.7, width=5.2, height=4.2)
    add_footer(slide, 6)

    # 7. Algorithm
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_two_column_slide(
        slide,
        "Алгоритм рекомендаций",
        [
            "Пользователь отвечает на вопросы анкеты о мире, настроении, темпе и сложности контента.",
            "Ответы преобразуются в теги и объединяются в текстовый профиль `user_query`.",
            "Модель `paraphrase-multilingual-MiniLM-L12-v2` строит эмбеддинги профиля и объектов базы.",
            "Рекомендации ранжируются по косинусному сходству, затем выводятся лучшие результаты.",
        ],
        "08_code_pipeline.png",
        "Семантический подход вместо простого поиска по ключевым словам",
        7,
    )

    # 8. Interface
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_two_column_slide(
        slide,
        "Пользовательский интерфейс",
        [
            "Боковая панель содержит язык, тему, шрифт и размер текста.",
            "Анкета формирует профиль интересов пользователя.",
            "Отдельные кнопки запускают подбор фильмов, книг или музыки.",
            "Карточки показывают описание, рейтинг, совпадение и внешние ссылки.",
        ],
        "01_interface_overview.png",
        "Интерфейс создан в Streamlit и ориентирован на быстрый пользовательский сценарий",
        8,
    )

    # 9. Results
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, "Примеры результатов", "Система выдает рекомендации для трех категорий контента")
    add_image(slide, "02_movie_results.png", left=0.7, top=1.55, width=3.9, height=2.2)
    add_image(slide, "03_book_results.png", left=4.75, top=1.55, width=3.9, height=2.2)
    add_image(slide, "04_music_results.png", left=8.8, top=1.55, width=3.9, height=2.2)
    add_text_block(
        slide,
        "Пользователь получает готовые карточки с обложкой, рейтингом, процентом совпадения и ссылками на внешние платформы. "
        "Это делает рекомендации не только точными, но и удобными для дальнейшего использования.",
        left=0.9,
        top=4.35,
        width=11.8,
        height=1.4,
        size=18,
    )
    add_footer(slide, 9)

    # 10. Extra features
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_two_column_slide(
        slide,
        "Функциональные особенности",
        [
            "Эмбеддинги кэшируются в `models/embeddings.pkl` и не пересчитываются каждый раз.",
            "Изображения и переводы сохраняются в отдельных JSON-кэшах.",
            "Интерфейс поддерживает русский и английский языки.",
            "Реализован раздел `Избранное` для сохранения результатов в текущей сессии.",
        ],
        "02_recommendation_cards.png",
        "Улучшение скорости и пользовательского опыта",
        10,
    )

    # 11. Limitations
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, "Ограничения и перспективы", "Что можно улучшить в следующих версиях")
    add_bullets(
        slide,
        [
            "Избранное хранится только в рамках текущей пользовательской сессии.",
            "Используются локальные датасеты и ограниченная выборка в прототипе.",
            "Нет авторизации, истории взаимодействий и долговременного профиля пользователя.",
            "Дальнейшее развитие: БД, API, мобильный клиент, фильтры и более точная персонализация.",
        ],
        left=0.8,
        top=1.6,
        width=6.1,
        height=4.8,
    )
    add_image(slide, "09_economics.png", left=7.3, top=1.75, width=4.9, height=3.9)
    add_footer(slide, 11)

    # 12. Conclusion
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, "Заключение", "Основные итоги дипломного проекта")
    add_text_block(
        slide,
        "В результате разработан рабочий прототип интеллектуальной рекомендательной системы, "
        "который объединяет фильмы, книги и музыку в одном интерфейсе. "
        "Проект показывает практическое применение эмбеддингов и семантического поиска "
        "для персонального подбора мультимедийного контента и может быть расширен до полноценного продукта.",
        left=0.9,
        top=1.75,
        width=7.0,
        height=2.6,
        size=22,
    )
    add_image(slide, "05_architecture.png", left=8.2, top=1.7, width=4.2, height=3.6)
    thanks_box = slide.shapes.add_textbox(Inches(0.95), Inches(5.25), Inches(5.5), Inches(0.7))
    tf = thanks_box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = "Спасибо за внимание"
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = ACCENT_ALT
    add_footer(slide, 12)

    prs.save(OUTPUT_PATH)
    print(f"Saved presentation to {OUTPUT_PATH.name}")


if __name__ == "__main__":
    build_presentation()
