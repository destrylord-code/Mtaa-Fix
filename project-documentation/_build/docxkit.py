"""
Reusable document styling toolkit for the Mtaa Fix project documents.

Builds professional, lightweight DOCX files with python-docx:
  * A4 page geometry, restrained typography, consistent heading hierarchy
  * Automatic table of contents (field-based, refreshed on open)
  * Page numbering in the footer, document title in the header
  * Native vector-style diagrams built from shaded tables (no bitmaps, so
    files stay far below the 1 MB size ceiling)
"""

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL as WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# --------------------------------------------------------------------------
# Palette (restrained: dark brand green, warm grey accents)
# --------------------------------------------------------------------------
INK = RGBColor(0x1A, 0x1A, 0x1A)
BRAND = RGBColor(0x17, 0x3C, 0x32)
ACCENT = RGBColor(0x18, 0x7A, 0x58)
MUTED = RGBColor(0x5F, 0x6B, 0x64)
RULE = "C9D3CC"

FILL_HEADER = "E8EFEA"
FILL_TIER = "173C32"
FILL_SOFT = "F4F7F5"
FILL_NOTE = "FBF6E9"
FILL_WARN = "FDF1EE"

BODY_FONT = "Calibri"
HEAD_FONT = "Calibri"


# --------------------------------------------------------------------------
# Low-level XML helpers
# --------------------------------------------------------------------------
def _el(tag, **attrs):
    node = OxmlElement(tag)
    for key, value in attrs.items():
        node.set(qn(f"w:{key}"), str(value))
    return node


# Schema order of the child elements we ever add, per parent, so that Word
# accepts the file without "repair" prompts.
_ORDER = {
    "tcPr": ["tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd", "noWrap",
             "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark"],
    "pPr": ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr",
            "widowControl", "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs",
            "suppressAutoHyphens", "kinsoku", "wordWrap", "overflowPunct",
            "topLinePunct", "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd",
            "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents",
            "suppressOverlap", "jc", "textDirection", "textAlignment",
            "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr",
            "pPrChange"],
    "tblPr": ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual",
              "tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc",
              "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout",
              "tblCellMar", "tblLook", "tblCaption", "tblDescription"],
    "trPr": ["cnfStyle", "divId", "gridBefore", "gridAfter", "wBefore", "wAfter",
             "cantSplit", "trHeight", "tblHeader", "tblCellSpacing", "jc",
             "hidden"],
}


def _parent_kind(element):
    return element.tag.split("}")[-1]


def insert_ordered(parent, child):
    """Insert child into parent at the position required by the Word schema."""
    kind = _parent_kind(parent)
    order = _ORDER.get(kind)
    if order is None:
        parent.append(child)
        return child
    tag = child.tag.split("}")[-1]
    for existing in list(parent):
        if existing.tag == child.tag:
            parent.remove(existing)
    if tag not in order:
        parent.append(child)
        return child
    limit = order.index(tag)
    for existing in parent:
        ex_tag = existing.tag.split("}")[-1]
        if ex_tag in order and order.index(ex_tag) > limit:
            existing.addprevious(child)
            return child
    parent.append(child)
    return child


def shade(cell, hex_fill):
    insert_ordered(cell._tc.get_or_add_tcPr(),
                   _el("w:shd", val="clear", color="auto", fill=hex_fill))


def cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for side, value in (("top", top), ("start", left), ("bottom", bottom), ("end", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    insert_ordered(tcPr, mar)


def table_borders(table, color=RULE, size=4, inside=True):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    edges = ["top", "left", "bottom", "right"]
    if inside:
        edges += ["insideH", "insideV"]
    for edge in edges:
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), str(size))
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)
        borders.append(node)
    insert_ordered(tblPr, borders)


def keep_together(paragraph):
    paragraph.paragraph_format.keep_with_next = True


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    insert_ordered(trPr, _el("w:tblHeader", val="true"))


def prevent_row_split(row):
    trPr = row._tr.get_or_add_trPr()
    insert_ordered(trPr, _el("w:cantSplit", val="true"))


def add_field(paragraph, instruction, placeholder="1"):
    run = paragraph.add_run()
    begin = _el("w:fldChar", fldCharType="begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    separate = _el("w:fldChar", fldCharType="separate")
    text = OxmlElement("w:t")
    text.text = placeholder
    end = _el("w:fldChar", fldCharType="end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(text)
    run._r.append(end)
    return run


def enable_update_fields(document):
    """Ask Word/LibreOffice to refresh fields (TOC and page counts) on open."""
    settings = document.settings.element
    for existing in settings.findall(qn("w:updateFields")):
        settings.remove(existing)
    settings.append(_el("w:updateFields", val="true"))


# --------------------------------------------------------------------------
# Document scaffolding
# --------------------------------------------------------------------------
def new_document(doc_title, doc_subtitle, header_text):
    doc = Document()

    # Page geometry: A4 with 2.4 cm margins.
    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.4)
        section.bottom_margin = Cm(2.2)
        section.left_margin = Cm(2.4)
        section.right_margin = Cm(2.4)
        section.header_distance = Cm(1.2)
        section.footer_distance = Cm(1.1)
        section.different_first_page_header_footer = True

    # Base typography.
    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.line_spacing = 1.15
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), BODY_FONT)

    specs = {
        "Heading 1": (16, True, BRAND, 20, 8),
        "Heading 2": (13, True, BRAND, 15, 5),
        "Heading 3": (11.5, True, ACCENT, 11, 4),
        "Heading 4": (10.5, True, INK, 9, 3),
    }
    for name, (size, bold, color, before, after) in specs.items():
        style = doc.styles[name]
        style.font.name = HEAD_FONT
        style.font.size = Pt(size)
        style.font.bold = bold
        style.font.color.rgb = color
        style.font.italic = False
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
        style.paragraph_format.line_spacing = 1.05

    for name, size in (("Caption", 9), ("List Bullet", 10.5), ("List Number", 10.5)):
        try:
            style = doc.styles[name]
            style.font.name = BODY_FONT
            style.font.size = Pt(size)
            style.font.color.rgb = INK if name != "Caption" else MUTED
            style.font.italic = name == "Caption"
        except KeyError:
            pass

    # Header / footer (suppressed on the title page via different-first-page).
    section = doc.sections[0]
    header = section.header.paragraphs[0]
    header.text = header_text
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        run.font.size = Pt(8.5)
        run.font.color.rgb = MUTED
        run.font.name = BODY_FONT
    _bottom_rule(header)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("Page ")
    run.font.size = Pt(8.5)
    run.font.color.rgb = MUTED
    add_field(footer, "PAGE", "1")
    tail = footer.add_run(" of ")
    tail.font.size = Pt(8.5)
    tail.font.color.rgb = MUTED
    add_field(footer, "NUMPAGES", "1")
    for run in footer.runs:
        run.font.size = Pt(8.5)
        run.font.color.rgb = MUTED

    enable_update_fields(doc)
    return doc


def _bottom_rule(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), RULE)
    borders.append(bottom)
    insert_ordered(pPr, borders)


def title_page(doc, *, banner, title, subtitle, programme, course, academic_year,
               team, date_line, institution, department, prepared_for=None, note=None):
    """Compose a conventional academic title page."""
    for _ in range(2):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(banner.upper())
    run.font.size = Pt(11)
    run.font.bold = True
    run.font.color.rgb = ACCENT
    run.font.name = HEAD_FONT

    rule = doc.add_paragraph()
    rule.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _bottom_rule(rule)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(26)
    run = p.add_run(title)
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.color.rgb = BRAND
    run.font.name = HEAD_FONT

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(subtitle)
    run.font.size = Pt(12.5)
    run.font.color.rgb = MUTED
    run.font.italic = True

    block = doc.add_paragraph()
    block.paragraph_format.space_before = Pt(30)
    block.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = block.add_run(programme)
    run.font.size = Pt(11)
    run.font.bold = True
    run.font.color.rgb = BRAND

    for line in (course, f"Academic Year: {academic_year}"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(line)
        run.font.size = Pt(10.5)
        run.font.color.rgb = INK

    if institution or department:
        first = True
        for line in [department, institution]:
            if not line:
                continue
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(16) if first else Pt(0)
            p.paragraph_format.space_after = Pt(1)
            first = False
            run = p.add_run(line)
            run.font.size = Pt(11)
            run.font.bold = line == institution
            run.font.color.rgb = BRAND

    # Team table
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(22)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Project Team")
    run.font.size = Pt(10)
    run.font.bold = True
    run.font.color.rgb = MUTED

    rows = [[name, reg] for name, reg in team]
    table = doc.add_table(rows=len(rows) + 1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_borders(table, size=4)
    headers = ["Name", "Registration Number"]
    for idx, text in enumerate(headers):
        cell = table.cell(0, idx)
        cell.text = ""
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(text)
        run.font.bold = True
        run.font.size = Pt(9.5)
        shade(cell, FILL_HEADER)
        cell_margins(cell, 60, 60, 100, 100)
    for r, (name, reg) in enumerate(rows, start=1):
        for idx, text in enumerate((name, reg)):
            cell = table.cell(r, idx)
            cell.text = ""
            para = cell.paragraphs[0]
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = para.add_run(text)
            run.font.size = Pt(9.5)
            cell_margins(cell, 60, 60, 100, 100)
    for row in table.rows:
        for cell in row.cells:
            cell.width = Cm(6.4)

    if prepared_for:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(18)
        run = p.add_run(prepared_for)
        run.font.size = Pt(9.5)
        run.font.color.rgb = MUTED

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    run = p.add_run(date_line)
    run.font.size = Pt(10)
    run.font.color.rgb = INK

    if note:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(14)
        run = p.add_run(note)
        run.font.size = Pt(8.5)
        run.font.italic = True
        run.font.color.rgb = MUTED

    doc.add_page_break()


def table_of_contents(doc, title="Table of Contents", levels="1-3"):
    heading = doc.add_paragraph()
    heading.paragraph_format.space_before = Pt(0)
    run = heading.add_run(title)
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = BRAND
    run.font.name = HEAD_FONT

    para = doc.add_paragraph()
    run = para.add_run()
    begin = _el("w:fldChar", fldCharType="begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f' TOC \\o "{levels}" \\h \\z \\u '
    separate = _el("w:fldChar", fldCharType="separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = (
        "The table of contents is generated automatically. "
        "If it appears empty, select all (Ctrl+A) and press F9 to update fields."
    )
    end = _el("w:fldChar", fldCharType="end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(placeholder)
    run._r.append(end)
    doc.add_page_break()


# --------------------------------------------------------------------------
# Content helpers
# --------------------------------------------------------------------------
def h1(doc, text):
    return doc.add_heading(text, level=1)


def h2(doc, text):
    return doc.add_heading(text, level=2)


def h3(doc, text):
    return doc.add_heading(text, level=3)


def para(doc, text, *, size=None, italic=False, bold=False, color=None,
         align=None, space_after=None, style=None):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    _rich_runs(p, text)
    for run in p.runs:
        if size:
            run.font.size = Pt(size)
        if italic:
            run.font.italic = True
        if bold:
            run.font.bold = True
        if color:
            run.font.color.rgb = color
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "justify":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    elif align == "right":
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p


def _rich_runs(paragraph, text):
    """Support **bold** and `monospace` inline markers."""
    import re

    pattern = re.compile(r"(\*\*.+?\*\*|`.+?`)")
    for chunk in pattern.split(text):
        if not chunk:
            continue
        if chunk.startswith("**") and chunk.endswith("**"):
            run = paragraph.add_run(chunk[2:-2])
            run.font.bold = True
        elif chunk.startswith("`") and chunk.endswith("`"):
            run = paragraph.add_run(chunk[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
            run.font.color.rgb = ACCENT
        else:
            paragraph.add_run(chunk)


def bullets(doc, items, *, style="List Bullet", size=10.5):
    for item in items:
        p = doc.add_paragraph(style=style)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.12
        _rich_runs(p, item)
        for run in p.runs:
            if not run.font.size:
                run.font.size = Pt(size)


def numbered(doc, items):
    bullets(doc, items, style="List Number")


def table(doc, headers, rows, *, widths=None, caption=None, font_size=9,
          header_fill=FILL_HEADER, zebra=True, align_center_cols=()):
    table_obj = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table_obj.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_borders(table_obj, size=4)
    table_obj.autofit = False

    for idx, text in enumerate(headers):
        cell = table_obj.cell(0, idx)
        cell.text = ""
        para_ = cell.paragraphs[0]
        para_.paragraph_format.space_after = Pt(0)
        run = para_.add_run(text)
        run.font.bold = True
        run.font.size = Pt(font_size)
        run.font.color.rgb = BRAND
        shade(cell, header_fill)
        cell_margins(cell)
    repeat_header(table_obj.rows[0])

    for r, row in enumerate(rows, start=1):
        for c, value in enumerate(row):
            cell = table_obj.cell(r, c)
            cell.text = ""
            para_ = cell.paragraphs[0]
            para_.paragraph_format.space_after = Pt(0)
            para_.paragraph_format.line_spacing = 1.05
            _rich_runs(para_, str(value))
            for run in para_.runs:
                if not run.font.size:
                    run.font.size = Pt(font_size)
            if c in align_center_cols:
                para_.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if zebra and r % 2 == 0:
                shade(cell, FILL_SOFT)
            cell_margins(cell)
        prevent_row_split(table_obj.rows[r])

    if widths:
        for row in table_obj.rows:
            for idx, width in enumerate(widths):
                row.cells[idx].width = Cm(width)

    if caption:
        cap = doc.add_paragraph(style="Caption")
        cap.paragraph_format.space_before = Pt(4)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cap.add_run(caption)
        run.font.size = Pt(8.5)
        run.font.italic = True
        run.font.color.rgb = MUTED
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table_obj


def callout(doc, label, text, *, fill=FILL_NOTE, accent=ACCENT):
    table_obj = doc.add_table(rows=1, cols=1)
    table_obj.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_borders(table_obj, color="E3D9B8", size=4, inside=False)
    cell = table_obj.cell(0, 0)
    cell.text = ""
    shade(cell, fill)
    cell_margins(cell, 120, 120, 180, 180)
    para_ = cell.paragraphs[0]
    para_.paragraph_format.space_after = Pt(2)
    run = para_.add_run((label + ". ").upper() if label else "")
    run.font.bold = True
    run.font.size = Pt(8.5)
    run.font.color.rgb = accent
    _rich_runs(para_, text)
    for run in para_.runs[1:]:
        run.font.size = Pt(9.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def caption(doc, text):
    cap = doc.add_paragraph(style="Caption")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(2)
    run = cap.add_run(text)
    run.font.size = Pt(8.5)
    run.font.italic = True
    run.font.color.rgb = MUTED


# --------------------------------------------------------------------------
# Diagram primitives (built from tables so they stay crisp and tiny)
# --------------------------------------------------------------------------
def layered_diagram(doc, layers, *, caption_text):
    """layers: list of (tier_label, headline, [items])"""
    total = len(layers)
    table_obj = doc.add_table(rows=total, cols=2)
    table_obj.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_borders(table_obj, size=6, inside=True)
    table_obj.autofit = False

    for idx, (tier, headline, items) in enumerate(layers):
        left = table_obj.cell(idx, 0)
        left.text = ""
        shade(left, FILL_TIER)
        cell_margins(left, 130, 130, 140, 140)
        para_ = left.paragraphs[0]
        para_.paragraph_format.space_after = Pt(0)
        run = para_.add_run(tier)
        run.font.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

        right = table_obj.cell(idx, 1)
        right.text = ""
        shade(right, "FFFFFF" if idx % 2 == 0 else FILL_SOFT)
        cell_margins(right, 110, 110, 160, 140)
        para_ = right.paragraphs[0]
        para_.paragraph_format.space_after = Pt(2)
        run = para_.add_run(headline)
        run.font.bold = True
        run.font.size = Pt(9.5)
        run.font.color.rgb = BRAND
        sub = right.add_paragraph()
        sub.paragraph_format.space_after = Pt(0)
        sub.paragraph_format.line_spacing = 1.05
        run = sub.add_run("  ·  ".join(str(i).replace("`", "") for i in items))
        run.font.size = Pt(8.5)
        run.font.color.rgb = MUTED
        prevent_row_split(table_obj.rows[idx])

    for row in table_obj.rows:
        row.cells[0].width = Cm(3.2)
        row.cells[1].width = Cm(12.8)

    caption(doc, caption_text)


def flow_strip(doc, steps, *, per_row=5, caption_text=None, arrows=True):
    """Render a left-to-right swimlane of stages using boxed cells."""
    chunks = [steps[i:i + per_row] for i in range(0, len(steps), per_row)]
    for chunk in chunks:
        cols = len(chunk) * 2 - 1 if arrows else len(chunk)
        n = len(chunk)
        arrow_w = 0.44
        # Fit every strip inside the 16.2 cm text column.
        step_w = (15.9 - (n - 1) * arrow_w) / n if arrows else 15.9 / n
        step_w = max(1.55, min(3.9, step_w))
        table_obj = doc.add_table(rows=1, cols=cols)
        table_obj.alignment = WD_TABLE_ALIGNMENT.CENTER
        table_borders(table_obj, color="FFFFFF", size=2, inside=False)
        table_obj.autofit = False
        col = 0
        for step_idx, step in enumerate(chunk):
            cell = table_obj.cell(0, col)
            cell.text = ""
            shade(cell, FILL_SOFT)
            cell_margins(cell, 110, 110, 90, 90)
            para_ = cell.paragraphs[0]
            para_.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para_.paragraph_format.space_after = Pt(0)
            para_.paragraph_format.line_spacing = 1.0
            run = para_.add_run(step)
            run.font.size = Pt(8)
            run.font.bold = True
            run.font.color.rgb = BRAND
            cell.width = Cm(step_w)
            if arrows and col + 1 < cols:
                arrow_cell = table_obj.cell(0, col + 1)
                arrow_cell.text = ""
                cell_margins(arrow_cell, 110, 110, 20, 20)
                ap = arrow_cell.paragraphs[0]
                ap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                ap.paragraph_format.space_after = Pt(0)
                arun = ap.add_run("→")
                arun.font.size = Pt(10)
                arun.font.color.rgb = ACCENT
                arrow_cell.width = Cm(arrow_w)
            col += 2
        for row in table_obj.rows:
            for cell in row.cells:
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if caption_text:
        caption(doc, caption_text)


def relation_diagram(doc, chains, *, caption_text):
    """Render parent→child relationship chains as boxed text."""
    table_obj = doc.add_table(rows=len(chains), cols=1)
    table_obj.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_borders(table_obj, color=RULE, size=4, inside=True)
    for idx, chain in enumerate(chains):
        cell = table_obj.cell(idx, 0)
        cell.text = ""
        shade(cell, "FFFFFF" if idx % 2 == 0 else FILL_SOFT)
        cell_margins(cell, 100, 100, 150, 120)
        para_ = cell.paragraphs[0]
        para_.paragraph_format.space_after = Pt(0)
        parts = chain.split("->")
        for j, part in enumerate(parts):
            run = para_.add_run(part.strip())
            run.font.size = Pt(8.5)
            run.font.bold = True
            run.font.color.rgb = BRAND
            if j < len(parts) - 1:
                arrow = para_.add_run("   →   ")
                arrow.font.size = Pt(8.5)
                arrow.font.color.rgb = ACCENT
        prevent_row_split(table_obj.rows[idx])
    caption(doc, caption_text)
