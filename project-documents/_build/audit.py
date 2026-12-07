#!/usr/bin/env python3
"""Structural audit for generated DOCX files (no renderer available)."""
import re, sys, zipfile
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
path = sys.argv[1]
problems = []

with zipfile.ZipFile(path) as z:
    if z.testzip():
        problems.append("corrupt zip member")
    names = z.namelist()
    for part in ("word/document.xml", "word/styles.xml"):
        if part not in names:
            problems.append(f"missing {part}")
    for n in [n for n in names if n.endswith(".xml")]:
        try:
            ET.fromstring(z.read(n))
        except ET.ParseError as exc:
            problems.append(f"{n}: {exc}")
    document = z.read("word/document.xml").decode("utf-8")
    footers = "".join(z.read(n).decode() for n in names if re.match(r"word/footer\d*\.xml$", n))
    media = [(n, z.getinfo(n).file_size) for n in names if n.startswith("word/media/")]

if 'TOC \\o' not in document:
    problems.append("no TOC field")
if "PAGE" not in footers:
    problems.append("no PAGE field")
root = ET.fromstring(document)
heads = []
for p in root.iter(W + "p"):
    st = p.find(f"{W}pPr/{W}pStyle")
    if st is not None and re.fullmatch(r"Heading\d", st.get(W + "val", "")):
        heads.append((int(st.get(W + "val")[-1]), "".join(t.text or "" for t in p.iter(W + "t")).strip()))
levels = [l for l, _ in heads]
for a, b in zip(levels, levels[1:]):
    if b > a + 1:
        problems.append(f"heading jump {a}->{b}")
tables = list(root.iter(W + "tbl"))
empty = sum(1 for t in tables for c in t.iter(W + "tc") if not "".join(x.text or "" for x in c.iter(W + "t")).strip())
size = __import__("os").path.getsize(path)
if size > 1_000_000:
    problems.append(f"size {size} > 1 MB")

import mammoth
with open(path, "rb") as fh:
    html = mammoth.convert_to_html(fh).value
words = len(re.sub("<[^>]+>", " ", html).split())

print(f"file      : {path}")
print(f"size      : {size:,} bytes ({size/1024:.1f} KiB)")
print(f"parts     : {len(names)}")
print(f"media     : {len(media)} files, {sum(m[1] for m in media)/1024:.0f} KiB")
print(f"headings  : {len(heads)} (H1 {sum(1 for l,_ in heads if l==1)}, H2 {sum(1 for l,_ in heads if l==2)})")
print(f"tables    : {len(tables)}  empty cells: {empty}")
print(f"words     : {words:,}")
has_toc = "TOC \\o" in document
print("TOC       : " + ("yes" if has_toc else "no") + "   PAGE: " + ("yes" if "PAGE" in footers else "no"))
print("outline:")
for l, t in heads:
    if l <= 2:
        print("  " * (l - 1) + "- " + t)
print()
if problems:
    print("PROBLEMS:")
    for p in dict.fromkeys(problems):
        print(" -", p)
    sys.exit(1)
print("No structural problems found.")
