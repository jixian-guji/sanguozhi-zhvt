# -*- coding: utf-8 -*-
"""卷一试点校验：字数逐字一致 + 书口坐标 + 零缺字"""
import io, re, pymupdf, os

ROOT = r"C:\Users\Administrator\Desktop\LaTex\三国志"
TEX = os.path.join(ROOT, "三国志定稿", "卷一 武帝纪第一.tex")
PDF = os.path.join(ROOT, "_试点", "pilot.pdf")

s = io.open(TEX, encoding="utf-8").read()
lines = [l for l in s.split("\n") if l.startswith("\\hspace")]
body = []
for l in lines:
    t = l[len("\\hspace*{2em}"):]
    t = re.sub(r"\\\\$", "", t)
    t = re.sub(r"\\par$", "", t)
    body.append(t)
exp = "".join(body)
exp_han = len(re.findall(r"[\u4e00-\u9fff]", exp))

d = pymupdf.open(PDF)
pdf = "".join(p.get_text() for p in d)
pdf_han = len(re.findall(r"[\u4e00-\u9fff]", pdf))
print("期望段数", len(lines), "期望汉字", exp_han, "PDF汉字", pdf_han,
      "差值", pdf_han - exp_han)

pg = d[0]
print("=== 第1页书口 ===")
for b in pg.get_text("dict")["blocks"]:
    for l in b.get("lines", []):
        for sp in l["spans"]:
            x0, y0, x1, y1 = sp["bbox"]
            if 500 < y0 < 590 and 300 < x0 < 850:
                print(" ", repr(sp["text"]), round(sp["size"], 1),
                      "x0=%.1f" % x0, "yc=%.1f" % ((y0+y1)/2),
                      "#%06x" % sp["color"])
# 大字
print("=== 扉页大字 ===")
for b in pg.get_text("dict")["blocks"]:
    for l in b.get("lines", []):
        for sp in l["spans"]:
            if sp["size"] > 40:
                print(" ", repr(sp["text"]), round(sp["size"], 1))
d.close()
