# -*- coding: utf-8 -*-
"""卷一试点精确校验：按区域过滤后逐字比对正文"""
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
# 母本款识「闲叟漫记·重製」6 字 + 作者「晋·陈寿」3 字（史记/后汉书同款，非正文但计入 PDF 汉字）
# PDF 阅读顺序：作者在前、款识次之、正文殿后（均位于扉页 y<520）
exp = "晋陈寿" + "闲叟漫记重製" + "".join(body)
exp_han = "".join(re.findall(r"[\u4e00-\u9fff]", exp))

d = pymupdf.open(PDF)
pdf_body = []
# 扉页 \juan 卷标题在正文首页顶部：跳过第一页 y<420 的 span（那是卷名+作者）
for pi, pg in enumerate(d):
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for sp in l["spans"]:
                x0, y0, x1, y1 = sp["bbox"]
                # 排除书口带（y 520..570 且 x 330..830）与扉页大字（size>40）
                in_shukou = (330 < x0 < 830 and 520 < y0 < 570)
                in_title = (pi == 0 and y0 < 420)
                if in_shukou or sp["size"] > 40 or in_title:
                    continue
                pdf_body.append(sp["text"])
got_han = "".join(re.findall(r"[\u4e00-\u9fff]", "".join(pdf_body)))
print("期望正文汉字", len(exp_han), "PDF正文汉字", len(got_han))
print("逐字一致:", exp_han == got_han)
if exp_han != got_han:
    for i, (a, b) in enumerate(zip(exp_han, got_han)):
        if a != b:
            print("首处差异 idx=%d 期望=%r 实得=%r 上下文=%r" %
                  (i, a, b, exp_han[max(0,i-12):i+12]))
            break
    print("长度差", len(exp_han)-len(got_han))
d.close()
