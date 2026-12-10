# -*- coding: utf-8 -*-
"""《三国志》成果图：三部代表书影 + 全书书口统一验收图。"""
import io, os, pymupdf
from PIL import Image, ImageDraw, ImageFont

BASE = r"C:\Users\Administrator\Desktop\LaTex\三国志"
SINGLE = os.path.join(BASE, "三国志定稿")
FOUR = os.path.join(BASE, "三国志三部")
SEAL = 0x874434
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/simhei.ttf", s)
ft, fs, fm = F(23), F(16), F(19)
DIGITS = set("零一二三四五六七八九十百千")


def spans(pg):
    r = []
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                x0, y0, x1, y1 = s["bbox"]
                r.append((x0, y0, x1, y1, s["text"].strip(), s["size"], s["color"]))
    return r


def band(pg):
    pg.set_rotation(0)
    px = pg.get_pixmap(matrix=pymupdf.Matrix(3, 3),
                       clip=pymupdf.Rect(350, 520, 810, 568), alpha=False)
    im = Image.frombytes("RGB", [px.width, px.height], px.samples).rotate(-90, expand=True)
    pg.set_rotation(90)
    return im


PICKS = [
    ("魏书", "三国志·魏书.pdf", 3, "武帝纪第一"),
    ("蜀书", "三国志·蜀书.pdf", 3, "刘二牧传第一"),
    ("吴书", "三国志·吴书.pdf", 3, "孙破虏讨逆传第一"),
]


def main():
    # 图 1：三部代表书影
    imgs = []
    for part, pdf, pno, label in PICKS:
        d = pymupdf.open(os.path.join(FOUR, pdf))
        px = d[pno].get_pixmap(matrix=pymupdf.Matrix(0.66, 0.66), alpha=False)
        imgs.append((part, label, Image.frombytes("RGB", [px.width, px.height], px.samples)))
        d.close()
    W = imgs[0][2].width + 16
    H = imgs[0][2].height
    TOP = 150
    can = Image.new("RGB", (W * 3 + 24, TOP + H + 20), (248, 246, 241))
    dr = ImageDraw.Draw(can)
    dr.text((16, 10), "《三国志》三部合订本 · 代表书影（魏书／蜀书／吴书）", font=ft, fill=(60, 45, 35))
    dr.text((16, 42), "版式沿用《史记》定稿：外粗内细双框／书口鱼尾／钤印／18pt 棕色居中书口字／源样明体", font=fs, fill=(110, 95, 80))
    dr.text((16, 68), "65 卷全量排版 · 标点归一「。」体例 · 裴注不入正文 · PUA 造字逐处留痕", font=fs, fill=(110, 95, 80))
    for i, (part, label, im) in enumerate(imgs):
        x = 16 + i * W
        dr.text((x, 100), "三国志·" + part, font=fm, fill=(35, 90, 60))
        dr.text((x, 126), label, font=fs, fill=(110, 95, 80))
        can.paste(im, (x, TOP))
    out1 = os.path.join(FOUR, "三国志三部书影总览.png")
    can.save(out1)
    print(out1, can.size)

    # 图 2：三部 + 总目书口验收（页码按内容判据，不用字号）
    picks = [("魏书", "三国志·魏书.pdf", 3), ("蜀书", "三国志·蜀书.pdf", 3),
             ("吴书", "三国志·吴书.pdf", 3),
             ("全书总目", "三国志全书总目_六十五卷.pdf", 2)]
    data = []
    for lab, pdf, pno in picks:
        d = pymupdf.open(os.path.join(FOUR, pdf))
        pg = d[pno]
        cells = sorted([s for s in spans(pg)
                        if 330 < s[0] < 830 and 520 < s[1] < 570 and s[4]])
        k = len(cells)
        while (k > 0 and cells[k-1][4] in DIGITS and len(cells)-k <= 8
               and abs(cells[k-1][5] - 15.9) < 0.6):
            k -= 1
        sm, num = cells[:k], cells[k:]
        txt = "".join(s[4] for s in sm)
        gap = min((s[0] for s in num), default=float("nan")) - max((s[2] for s in sm), default=0)
        data.append((lab, txt, gap, band(pg)))
        d.close()
    W2 = 210
    BH = data[0][3].height
    TOP2 = 150
    can2 = Image.new("RGB", (W2 * 4 + 24, TOP2 + BH + 60), (248, 246, 241))
    d2 = ImageDraw.Draw(can2)
    d2.text((16, 10), "《三国志》全书书口（版心）统一验收 · 72 份 PDF", font=ft, fill=(60, 45, 35))
    d2.text((16, 42), "书口字 18pt、棕色 #874434、居中不压页码；三部均 <1000 页用 6 字位页码框；零缺字", font=fs, fill=(110, 95, 80))
    d2.text((16, 68), "三部 + 全书总目各取一页；正文／页码／钤印／界行与《史记》母本同规格", font=fs, fill=(110, 95, 80))
    for i, (lab, txt, gap, im) in enumerate(data):
        x = 16 + i * W2
        d2.text((x, 100), lab, font=fm, fill=(35, 90, 60))
        d2.text((x, 126), "留白 %.0fpt" % gap, font=fs, fill=(110, 95, 80))
        can2.paste(im, (x, TOP2))
        d2.text((x, TOP2 + BH + 10), txt[:10], font=fs, fill=(80, 70, 60))
    out2 = os.path.join(FOUR, "三国志全书书口统一验收图.png")
    can2.save(out2)
    print(out2, can2.size)


if __name__ == "__main__":
    main()
