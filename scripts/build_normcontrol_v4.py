from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SRC = DOCS / "v3_review_copy.docx"
OUT = DOCS / "diploma_documentation_v4.docx"


SECTION_HEADINGS = {
    "СОДЕРЖАНИЕ",
    "ВВЕДЕНИЕ",
    "1 ОБЩАЯ ЧАСТЬ",
    "2 СПЕЦИАЛЬНАЯ ЧАСТЬ",
    "3 ЭКОНОМИЧЕСКАЯ ЧАСТЬ",
    "4 ОХРАНА ТРУДА И ТЕХНИКА БЕЗОПАСНОСТИ",
    "ЗАКЛЮЧЕНИЕ",
    "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ",
    "ЛИСТИНГ ПРОГРАММЫ",
}


def set_run_font(run, name="Times New Roman", size=12, bold=None):
    run.font.name = name
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def format_paragraph(paragraph, *, align=None, bold=None, size=12, font="Times New Roman", indent=True):
    if align is not None:
        paragraph.alignment = align
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.0
    if indent:
        paragraph.paragraph_format.first_line_indent = Cm(1.25)
    else:
        paragraph.paragraph_format.first_line_indent = Cm(0)
    for run in paragraph.runs:
        set_run_font(run, name=font, size=size, bold=bold)


def insert_paragraph_before(paragraph, text: str):
    new_p = paragraph.insert_paragraph_before(text)
    return new_p


def insert_table_before(doc: Document, before_paragraph, rows: list[tuple[str, ...]]):
    table = doc.add_table(rows=0, cols=len(rows[0]))
    table.style = "Table Grid"
    for row_data in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row_data):
            cells[idx].text = value
            for p in cells[idx].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if row_data == rows[0] else WD_ALIGN_PARAGRAPH.LEFT
                for r in p.runs:
                    set_run_font(r, size=10, bold=(row_data == rows[0]))
    before_paragraph._p.addprevious(table._tbl)
    return table


def add_page_break_before(paragraph):
    p_pr = paragraph._p.get_or_add_pPr()
    sect = p_pr.find(qn("w:pageBreakBefore"))
    if sect is None:
        el = OxmlElement("w:pageBreakBefore")
        p_pr.append(el)


def qn(tag: str):
    from docx.oxml.ns import qn as _qn
    return _qn(tag)


def OxmlElement(tag: str):
    from docx.oxml import OxmlElement as _el
    return _el(tag)


def add_footer_page_numbers(doc: Document):
    for section in doc.sections:
        footer = section.footer
        p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        # Clear existing content.
        for run in list(p.runs):
            run._element.getparent().remove(run._element)
        fld_begin = OxmlElement("w:fldChar")
        fld_begin.set(qn("w:fldCharType"), "begin")
        instr = OxmlElement("w:instrText")
        instr.set(qn("xml:space"), "preserve")
        instr.text = "PAGE"
        fld_sep = OxmlElement("w:fldChar")
        fld_sep.set(qn("w:fldCharType"), "separate")
        fld_end = OxmlElement("w:fldChar")
        fld_end.set(qn("w:fldCharType"), "end")
        run = p.add_run()
        set_run_font(run, size=9)
        run._r.append(fld_begin)
        run._r.append(instr)
        run._r.append(fld_sep)
        run._r.append(fld_end)


def build():
    doc = Document(str(SRC.resolve()))

    for section in doc.sections:
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(1.0)
        section.top_margin = Cm(1.5)
        section.bottom_margin = Cm(1.5)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(12)

    # Insert graph schedule after approval block, before content.
    content_paragraph = doc.paragraphs[64]
    graph_title = insert_paragraph_before(content_paragraph, "ГРАФИК ВЫПОЛНЕНИЯ ДИПЛОМНОГО ПРОЕКТА")
    format_paragraph(graph_title, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, indent=False)
    schedule_rows = [
        ("№", "Этап работы", "Срок выполнения"),
        ("1", "Анализ предметной области и сбор материалов", "март 2026"),
        ("2", "Подготовка данных и проектирование структуры системы", "март 2026"),
        ("3", "Разработка алгоритма рекомендаций", "апрель 2026"),
        ("4", "Разработка интерфейса Streamlit", "апрель 2026"),
        ("5", "Тестирование и отладка", "май 2026"),
        ("6", "Подготовка документации и презентации", "май-июнь 2026"),
    ]
    insert_table_before(doc, content_paragraph, schedule_rows)
    graph_note = insert_paragraph_before(content_paragraph, "График отражает последовательность выполнения основных этапов разработки дипломного проекта и подготовки пояснительной записки.")
    format_paragraph(graph_note, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12, indent=True)

    # Add table captions before analytical tables.
    table_captions = {
        3: "Таблица 3.1 - Трудозатраты по этапам разработки",
        4: "Таблица 3.2 - Затраты на оплату труда",
        5: "Таблица 3.3 - Затраты машинного времени",
        6: "Таблица 3.4 - Расходы электроэнергии",
        7: "Таблица 3.5 - Прочие затраты проекта",
        8: "Таблица 3.6 - Итоговые показатели экономической эффективности",
        9: "Таблица 4.1 - Основные производственные риски и меры профилактики",
        10: "Таблица А.1 - Структура исходных наборов данных",
        11: "Таблица Б.1 - Основные сценарии тестирования",
        12: "Таблица Д.1 - Глоссарий терминов проекта",
    }
    for idx, table in enumerate(doc.tables):
        if idx in table_captions:
            paragraph = doc.add_paragraph(table_captions[idx])
            format_paragraph(paragraph, align=WD_ALIGN_PARAGRAPH.CENTER, bold=False, size=12, indent=False)
            table._tbl.addprevious(paragraph._p)

    # Body formatting and heading normalization.
    for p in doc.paragraphs:
        text = p.text.strip()
        if not text:
            continue
        if text == "ГРАФИК ВЫПОЛНЕНИЯ ДИПЛОМНОГО ПРОЕКТА":
            format_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=12, indent=False)
            continue
        if text in SECTION_HEADINGS or text.startswith("ПРИЛОЖЕНИЕ "):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Cm(0)
            for run in p.runs:
                run.text = run.text.upper() if run.text else run.text
                set_run_font(run, size=12, bold=True)
            continue
        if re.match(r"^\d+(\.\d+)+\s", text) or text.startswith("Листинг "):
            format_paragraph(p, align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, size=12, indent=False)
            continue
        if text.startswith("Рисунок "):
            format_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, size=12, indent=False)
            continue
        if text.startswith("Таблица "):
            format_paragraph(p, align=WD_ALIGN_PARAGRAPH.CENTER, size=12, indent=False)
            continue
        if re.match(r"^\d{4}:", text):
            format_paragraph(p, align=WD_ALIGN_PARAGRAPH.LEFT, size=9, font="Courier New", indent=False)
            continue
        if text.startswith("ГОСТ ") or text.startswith("Han ") or text.startswith("Ricci ") or text.startswith("McKinney ") or text.startswith("Официальная") or text.startswith("Документация") or text.startswith("Описание "):
            format_paragraph(p, align=WD_ALIGN_PARAGRAPH.LEFT, size=12, indent=True)
            continue
        format_paragraph(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12, indent=True)

    # Improve citations in several key paragraphs.
    for p in doc.paragraphs:
        text = p.text.strip()
        if text.startswith("Современный пользователь ежедневно сталкивается") and "[1]" not in text:
            p.runs[-1].text += " [1]"
        elif text.startswith("Одним из наиболее эффективных способов решения данной проблемы") and "[2]" not in text:
            p.runs[-1].text += " [2]"
        elif text.startswith("Практическая часть проекта представляет собой Streamlit-приложение") and "[6; 7; 8]" not in text:
            p.runs[-1].text += " [6; 7; 8]"
        elif text.startswith("Основным языком разработки проекта выбран Python") and "[5; 6]" not in text:
            p.runs[-1].text += " [5; 6]"
        elif text.startswith("Класс ContentRecommender использует мультиязычную модель") and "[8]" not in text:
            p.runs[-1].text += " [8]"
        elif text.startswith("Существующие рекомендательные системы обычно строятся") and "[2]" not in text:
            p.runs[-1].text += " [2]"

    # Remove accidental standalone citation paragraphs if any.
    for p in doc.paragraphs:
        if p.text.strip() in {"[1]", "[2]", "[5; 6]", "[6; 7; 8]", "[8]"}:
            p.text = ""

    # Ensure main parts start from new page via pageBreakBefore.
    for p in doc.paragraphs:
        if p.text.strip() in SECTION_HEADINGS or p.text.strip().startswith("ПРИЛОЖЕНИЕ "):
            add_page_break_before(p)

    add_footer_page_numbers(doc)
    doc.save(str(OUT.resolve()))
    return OUT


if __name__ == "__main__":
    print(build())
