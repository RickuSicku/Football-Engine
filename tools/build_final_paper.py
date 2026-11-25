"""Build the course extended abstract from the reviewed Markdown draft."""

from pathlib import Path
import re

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "deliverables" / "final_paper.md"
OUTPUT = ROOT / "deliverables" / "Football_Engine_Final_Paper.docx"


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def borders(cell):
    tc_pr = cell._tc.get_or_add_tcPr()
    el = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        edge = OxmlElement(f"w:{side}")
        edge.set(qn("w:val"), "single")
        edge.set(qn("w:sz"), "4")
        edge.set(qn("w:color"), "D9D9D9")
        el.append(edge)
    tc_pr.append(el)


def add_table(doc, lines):
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    rows = [row for row in rows if not all(re.fullmatch(r":?-+:?", cell) for cell in row)]
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.autofit = False
    widths = [1.55, .75, .65, .75, .65, .55, .8, .75]
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.width = Inches(widths[j])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell.text = value
            borders(cell)
            if i == 0:
                shade(cell, "244267")
            elif i % 2 == 0:
                shade(cell, "F2F5F8")
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(1)
                paragraph.paragraph_format.space_before = Pt(1)
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 else WD_ALIGN_PARAGRAPH.CENTER
                for run in paragraph.runs:
                    run.font.name = "Aptos"
                    run.font.size = Pt(7.2)
                    if i == 0:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
    for row in table.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    return table


def main():
    content = SOURCE.read_text(encoding="utf-8")
    abstract = content.split("## Abstract\n", 1)[1].split("\n## ", 1)[0].split("**Keywords:**", 1)[0]
    abstract_words = len(re.findall(r"\b[\w-]+\b", abstract))
    if abstract_words > 150:
        raise ValueError(f"Abstract has {abstract_words} words")

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(.8)
    section.bottom_margin = Inches(.75)
    section.left_margin = Inches(.85)
    section.right_margin = Inches(.85)
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(10.4)
    normal.paragraph_format.line_spacing = 1.14
    normal.paragraph_format.space_after = Pt(7)
    for name, size, before, after in [("Title", 18, 0, 8), ("Heading 1", 11.5, 11, 4)]:
        style = styles[name]
        style.font.name = "Aptos Display" if name == "Title" else "Aptos"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.font.bold = name != "Title"
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
    title_ppr = styles["Title"].element.get_or_add_pPr()
    for border in title_ppr.findall(qn("w:pBdr")):
        title_ppr.remove(border)

    lines = content.splitlines()
    table_lines = []
    in_references = False
    for line in lines:
        line = line.replace("`", "")
        if line.startswith("|"):
            table_lines.append(line)
            continue
        if table_lines:
            add_table(doc, table_lines)
            table_lines = []
        if not line.strip():
            continue
        if line.startswith("# "):
            doc.add_paragraph(line[2:], style="Title")
        elif line.startswith("## "):
            heading = line[3:]
            in_references = heading == "References"
            doc.add_heading(heading, level=1)
        elif line.startswith("**Keywords:**"):
            p = doc.add_paragraph()
            p.add_run("Keywords: ").bold = True
            p.add_run(line.split("**Keywords:**", 1)[1].strip())
        elif line.startswith("Table 1."):
            p = doc.add_paragraph(line)
            p.style = normal
            for run in p.runs:
                run.italic = True
                run.font.size = Pt(8.2)
        else:
            if in_references:
                line = re.sub(r" https?://\S+", "", line)
            p = doc.add_paragraph(line)
            if in_references:
                for run in p.runs:
                    run.font.size = Pt(8.3)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Football Engine  |  Final extended abstract")
    doc.core_properties.title = "Football Engine Tracking and Defensive Shape Review from Match Video"
    doc.core_properties.author = "Ramakrishna Saravanan"
    doc.save(OUTPUT)
    print(f"{OUTPUT} | abstract {abstract_words} words")


if __name__ == "__main__":
    main()
