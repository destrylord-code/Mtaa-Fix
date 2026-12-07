#!/usr/bin/env python3
"""Structural audit for a generated DOCX.

Checks what can be checked without a renderer:
  * zip integrity and XML well-formedness of every part
  * required parts (document, styles, footer with PAGE field, TOC field)
  * OOXML child order for paragraphs and table cells
  * heading hierarchy (no skipped levels, H1 count)
  * table count and empty-cell count
  * size against the 1 MB budget
  * plain-text rendering through mammoth for a readability sanity check
"""
import re
import sys
import zipfile
from collections import Counter
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DOCX = sys.argv[1] if len(sys.argv) > 1 else "Project-Technical-Documentation.docx"

problems = []

with zipfile.ZipFile(DOCX) as z:
    bad = z.testzip()
    if bad:
        problems.append(f"corrupt zip member: {bad}")
    names = set(z.namelist())
    for part in ("word/document.xml", "word/styles.xml"):
        if part not in names:
            problems.append(f"missing part {part}")
    if not any(n.startswith("word/footer") for n in names):
        problems.append("no footer part (page numbers)")
    for name in [n for n in names if n.endswith(".xml")]:
        try:
            ET.fromstring(z.read(name))
        except ET.ParseError as exc:
            problems.append(f"{name}: {exc}")
    document = z.read("word/document.xml").decode("utf-8")
    footers = "".join(
        z.read(n).decode("utf-8") for n in names if re.match(r"word/footer\d*\.xml$", n)
    )

if "TOC \\" not in document and "TOC \\o" not in document:
    problems.append("no table-of-contents field")
if "PAGE" not in footers:
    problems.append("no PAGE field in footer")

root = ET.fromstring(document)

def local(tag):
    return tag.split("}")[-1]

# child-order audit
BAD_P = {"pPr"}
for p in root.iter(W + "p"):
    kids = [local(k.tag) for k in p]
    if "pPr" in kids and kids.index("pPr") != 0:
        problems.append("paragraph with pPr not first")
for tc in root.iter(W + "tc"):
    kids = [local(k.tag) for k in tc]
    if "tcPr" in kids and kids.index("tcPr") != 0:
        problems.append("table cell with tcPr not first")
for tbl in root.iter(W + "tbl"):
    kids = [local(k.tag) for k in tbl]
    if "tblPr" in kids and kids.index("tblPr") != 0:
        problems.append("table with tblPr not first")

headings = []
for p in root.iter(W + "p"):
    style = p.find(f"{W}pPr/{W}pStyle")
    if style is None:
        continue
    val = style.get(W + "val", "")
    if re.fullmatch(r"Heading\d", val):
        text = "".join(t.text or "" for t in p.iter(W + "t"))
        headings.append((int(val[-1]), text.strip()))

levels = [lvl for lvl, _ in headings]
for prev, cur in zip(levels, levels[1:]):
    if cur > prev + 1:
        problems.append(f"heading jump {prev} -> {cur} at {headings[levels.index(cur)][1]!r}")

tables = list(root.iter(W + "tbl"))
empty_cells = 0
for tbl in tables:
    for tc in tbl.iter(W + "tc"):
        if not "".join(t.text or "" for t in tc.iter(W + "t")).strip():
            empty_cells += 1

size = len(open(DOCX, "rb").read())
if size > 1_000_000:
    problems.append(f"size {size} exceeds 1 MB")

try:
    import mammoth
    with open(DOCX, "rb") as fh:
        html = mammoth.convert_to_html(fh).value
    text = re.sub(r"<[^>]+>", " ", html)
    words = len(text.split())
    h1 = html.count("<h1>")
    h2 = html.count("<h2>")
    h3 = html.count("<h3>")
except Exception as exc:  # pragma: no cover
    html, words, h1, h2, h3 = "", 0, 0, 0, 0
    problems.append(f"mammoth failed: {exc}")

print(f"file            : {DOCX}")
print(f"size            : {size:,} bytes")
print(f"parts           : {len(names)}")
print(f"headings        : {len(headings)} (H1 {h1}, H2 {h2}, H3 {h3})")
print(f"tables          : {len(tables)}")
print(f"empty cells     : {empty_cells}")
print(f"words (mammoth) : {words:,}")
has_toc = "TOC \\o" in document or "TOC \\" in document
print("TOC field       : " + ("yes" if has_toc else "no"))
print(f"page field      : {'yes' if 'PAGE' in footers else 'no'}")
print(f"top-level H1s   : {sum(1 for l, _ in headings if l == 1)}")
print()
print("Heading outline (levels 1-2):")
for lvl, text in headings:
    if lvl <= 2:
        print(f"  {'  ' * (lvl - 1)}{text}")

print()
if problems:
    print(f"PROBLEMS ({len(problems)}):")
    for p in dict.fromkeys(problems):
        print("  -", p)
    sys.exit(1)
print("No structural problems found.")
