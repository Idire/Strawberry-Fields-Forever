"""Cut the plotted sheet into one PDF page per schematic page.   usage: python schematic_pdf.py <plotted sheet.pdf> <out.pdf>"""
import os, re, sys
from pypdf import PdfWriter
from pypdf.generic import NameObject, RectangleObject
from sheet import MARGIN, PW, PH, GAP, COLS, U

titles = re.findall(r'^start\((\d+), "([^"]+)"', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_schematic.py")).read(), re.M)
w = PdfWriter(); w.append(sys.argv[1])
k = 72 / 25.4 * U; H = float(w.pages[0].mediabox.height); one = w.pages[0]
for i, (n, t) in enumerate(titles):
    x, y = (MARGIN + i % COLS * (PW + GAP)) * k, H - (MARGIN + i // COLS * (PH + GAP) + PH) * k
    box = RectangleObject((x - k, y - k, x + (PW + 1) * k, y + (PH + 1) * k))
    if i: w.add_blank_page(9, 9)
    pg = w.pages[i]
    for key in ("/Contents", "/Resources"): pg[NameObject(key)] = one.raw_get(key)       # every page shows a part of the same drawing
    pg.mediabox = box; pg.cropbox = box; pg.trimbox = box; pg.bleedbox = box; pg.artbox = box
    w.add_outline_item(f"{n}  {t}", i)
w.add_metadata({"/Title": "Strawberry grow controller, schematic, revision 3"})
w.write(sys.argv[2])
