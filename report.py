"""Document-specific instructions and professional Word formatting."""
import re
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


def review_note(text, length):
    if re.search(r"\b(?:TODO|TBD|lorem ipsum)\b|\[(?:insert|your |client name|project name)", text, re.I):
        return "The model left possible placeholders. Check them before sharing."
    if len(text.split()) < (120 if length == "concise" else 400):
        return "Short output. Check that all required sections are present."
    if text.count(chr(96) * 3) % 2:
        return "An unfinished code block may indicate a cut-off response. Check the ending."
    return ""


def style_report(document, project, name):
    section = document.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = section.left_margin = section.right_margin = Inches(1)
    normal = document.styles["Normal"]
    normal.paragraph_format.line_spacing = 1.1
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.widow_control = True
    for style, size in [("Normal", 12), ("Title", 19), ("Header", 10), ("Footer", 10),
                        ("Quote", 12), ("List Bullet", 12), ("List Number", 12),
                        *[(f"Heading {level}", max(12, 16-level)) for level in range(1, 7)]]:
        st = document.styles[style]
        st.font.name, st.font.size = "Times New Roman", Pt(size)
        st.font.color.rgb = RGBColor.from_string("000000")
        fonts = st.element.get_or_add_rPr().rFonts
        for attr in list(fonts.attrib):
            if "theme" in attr.lower():
                del fonts.attrib[attr]
        if style == "Title" or style.startswith("Heading"):
            st.font.bold = True
            st.paragraph_format.keep_with_next = True
            st.paragraph_format.space_before = Pt(12)
            st.paragraph_format.space_after = Pt(6)
            for border in st.element.xpath("./w:pPr/w:pBdr"):
                border.getparent().remove(border)
    document.core_properties.title = name
    document.core_properties.subject = project["name"]
    document.core_properties.author = "RIG"
    document.core_properties.comments = ""
    header = section.header.paragraphs[0]
    header.add_run(project["name"][:100]).font.color.rgb = RGBColor.from_string("345463")
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)
    document.add_paragraph(name, style="Title")
    client = project.get("client")
    if client and client != "N/A":
        document.add_paragraph(client).runs[0].italic = True


def style_table(table, rows):
    table.autofit = False
    weights = [min(40, max(12, max(len(r[i]) if i < len(r) else 0 for r in rows)**0.8))
               for i in range(len(table.columns))]
    for col, weight in zip(table.columns, weights):
        col.width = Inches(6.5 * weight / sum(weights))
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        line = OxmlElement("w:" + edge)
        for k, v in {"val": "single", "sz": "4", "color": "D9D9D9"}.items():
            line.set(qn("w:" + k), v)
        borders.append(line)
    table._tbl.tblPr.append(borders)
    table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for i, row in enumerate(table.rows):
        for j, cell in enumerate(row.cells):
            cell.width = table.columns[j].width
            shade = OxmlElement("w:shd")
            shade.set(qn("w:fill"), "254557" if i == 0 else "EFF4F6" if i % 2 == 0 else "FFFFFF")
            cell._tc.get_or_add_tcPr().append(shade)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = i == 0
            if i and re.fullmatch(r"[\d.,%$₹£€+\- ]+", p.text):
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            for run in p.runs:
                run.font.size = Pt(10.5)
                if i == 0:
                    run.font.color.rgb = RGBColor.from_string("FFFFFF")
