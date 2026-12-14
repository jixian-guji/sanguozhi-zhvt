# -*- coding: utf-8 -*-
import pymupdf, os
PDF = r"C:\Users\Administrator\Desktop\LaTex\三国志\_试点\pilot.pdf"
d = pymupdf.open(PDF)
pg = d[0]
print("=== 第1页全部 span（按 y0 排序）===")
rows = []
for b in pg.get_text("dict")["blocks"]:
    for l in b.get("lines", []):
        for sp in l["spans"]:
            x0, y0, x1, y1 = sp["bbox"]
            rows.append((round(y0,1), round(x0,1), round(sp["size"],1), sp["text"]))
for r in sorted(rows)[:60]:
    print("y=%6.1f x=%6.1f sz=%4.1f %r" % r)
d.close()
