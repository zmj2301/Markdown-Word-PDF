from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.oxml.ns import qn, nsdecls
from lxml import etree
from docx.oxml import parse_xml
from docx.enum.text import WD_ALIGN_PARAGRAPH
from lxml import etree
import config

OMML_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
OMML_PREFIX = "m"


def build(blocks: list[dict]) -> Document:
    doc = Document()
    _setup_styles(doc)
    for block in blocks:
        t = block["type"]
        if t == "heading":
            _add_heading(doc, block)
        elif t == "paragraph":
            _add_paragraph(doc, block)
        elif t == "code_block":
            _add_code_block(doc, block)
        elif t == "blockquote":
            _add_blockquote(doc, block)
        elif t == "list":
            _add_list(doc, block)
        elif t == "table":
            _add_table(doc, block)
        elif t == "hr":
            doc.add_paragraph("").add_run("─" * 40)
    return doc


def _setup_styles(doc):
    style = doc.styles["Normal"]
    style.font.name = config.BODY_FONT
    style.font.size = Pt(config.BODY_SIZE_PT)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), config.BODY_FONT)
    for level in range(1, 10):
        try:
            hs = doc.styles[f"Heading {level}"]
            hs.font.name = config.HEADING_FONT
            hs.element.rPr.rFonts.set(qn("w:eastAsia"), config.HEADING_FONT)
            hs.font.color.rgb = RGBColor(0, 0, 0)
        except Exception:
            pass


def _add_heading(doc, block):
    content = block["content"]
    p = doc.add_heading(level=block["level"])
    if isinstance(content, list):
        for tag, text in content:
            run = p.add_run(text)
            if tag == "bold":
                run.bold = True
            elif tag == "italic":
                run.italic = True
            elif tag == "bold_italic":
                run.bold = True
                run.italic = True
    else:
        p.add_run(content)


def _add_paragraph(doc, block):
    parts = block["content"]
    p = doc.add_paragraph()
    for part_type, part_content in parts:
        if part_type == "text":
            sub_parts = _split_inline_math(part_content)
            for sub_type, sub_content in sub_parts:
                _append_run_or_formula(p, sub_type, sub_content)
        elif part_type == "bold":
            run = p.add_run(part_content)
            run.bold = True
            run.font.name = config.BODY_FONT
            run.element.rPr.rFonts.set(qn("w:eastAsia"), config.BODY_FONT)
        elif part_type == "italic":
            run = p.add_run(part_content)
            run.italic = True
            run.font.name = config.BODY_FONT
            run.element.rPr.rFonts.set(qn("w:eastAsia"), config.BODY_FONT)
        elif part_type == "bold_italic":
            run = p.add_run(part_content)
            run.bold = True
            run.italic = True
            run.font.name = config.BODY_FONT
            run.element.rPr.rFonts.set(qn("w:eastAsia"), config.BODY_FONT)
        elif part_type == "block_math":
            _append_run_or_formula(p, part_type, part_content)
        elif part_type == "inline_math":
            _append_run_or_formula(p, part_type, part_content)
    return p


def _split_inline_math(text):
    from converter.math_converter import INLINE_MATH_RE
    parts = []
    last = 0
    for m in INLINE_MATH_RE.finditer(text):
        if m.start() > last:
            parts.append(("text", text[last:m.start()]))
        parts.append(("inline_math", m.group(1).strip()))
        last = m.end()
    if last < len(text):
        parts.append(("text", text[last:]))
    return parts


def _append_run_or_formula(p, part_type, content):
    if part_type == "text":
        run = p.add_run(content)
        run.font.name = config.BODY_FONT
        run.element.rPr.rFonts.set(qn("w:eastAsia"), config.BODY_FONT)
    else:
        from converter.math_converter import latex_to_omml_xml
        display = part_type == "block_math"
        omml_xml = latex_to_omml_xml(content, display=display)
        if omml_xml:
            try:
                _insert_omml(p, omml_xml)
            except Exception:
                run = p.add_run(f"[公式渲染失败: {content}]")
                run.font.color.rgb = RGBColor(255, 0, 0)
        else:
            run = p.add_run(f"[公式渲染失败: {content}]")
            run.font.color.rgb = RGBColor(255, 0, 0)


def _insert_omml(paragraph, omml_xml_str):
    p_elem = paragraph._element
    omml_elem = etree.fromstring(omml_xml_str.encode("utf-8"))
    p_elem.append(omml_elem)


def _add_code_block(doc, block):
    lang = block["lang"]
    content = block["content"]
    from converter.mermaid_renderer import render_mermaid
    if lang == "mermaid":
        png_path = render_mermaid(content)
        if png_path:
            try:
                from PIL import Image
                with Image.open(png_path) as im:
                    img_w, img_h = im.size
                max_h_inches = 4.5
                ratio = img_h / img_w
                width_inches = min(5.5, max_h_inches / ratio)
                doc.add_picture(png_path, width=Inches(width_inches))
                last_paragraph = doc.paragraphs[-1]
                last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                return
            except Exception:
                pass
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    run = p.add_run(content)
    run.font.name = "Courier New"
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(33, 33, 33)
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F0F0F0" w:val="clear"/>')
    p._element.get_or_add_pPr().append(shading)


def _add_blockquote(doc, block):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(1.0)
    run = p.add_run(block["content"])
    run.font.italic = True
    run.font.color.rgb = RGBColor(100, 100, 100)


def _add_list(doc, block):
    ordered = block["ordered"]
    for item in block["items"]:
        if ordered:
            p = doc.add_paragraph(style="List Number")
        else:
            p = doc.add_paragraph(style="List Bullet")
        p.clear()
        if isinstance(item, list):
            for tag, text in item:
                run = p.add_run(text)
                if tag == "bold":
                    run.bold = True
                elif tag == "italic":
                    run.italic = True
                elif tag == "bold_italic":
                    run.bold = True
                    run.italic = True
                run.font.name = config.BODY_FONT
                run.element.rPr.rFonts.set(qn("w:eastAsia"), config.BODY_FONT)
        else:
            run = p.add_run(item)
            run.font.name = config.BODY_FONT
            run.element.rPr.rFonts.set(qn("w:eastAsia"), config.BODY_FONT)


def _add_table(doc, block):
    headers = block["headers"]
    rows = block["rows"]
    num_cols = max(len(headers), max((len(r) for r in rows), default=0))
    if num_cols == 0:
        return
    table = doc.add_table(rows=1 + len(rows), cols=num_cols)
    table.style = "Light Grid Accent 1"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            table.rows[ri + 1].cells[ci].text = val
