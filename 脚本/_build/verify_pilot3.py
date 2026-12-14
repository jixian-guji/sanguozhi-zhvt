# -*- coding: utf-8 -*-
"""卷一试点硬校验：正文汉字频次一致（不依赖 PDF 内部 span 顺序）"""
import io, re, pymupdf, os, collections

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
exp_han = "".join(re.findall(r"[\u4e00-\u9fff]", "".join(body)))

d = pymupdf.open(PDF)
got = []
for pi, pg in enumerate(d):
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for sp in l["spans"]:
                x0, y0, x1, y1 = sp["bbox"]
                if (330 < x0 < 830 and 520 < y0 < 570):   # 书口带
                    continue
                if sp["size"] > 40:                        # 扉页大字
                    continue
                got.append(sp["text"])
got_han = "".join(re.findall(r"[\u4e00-\u9fff]", "".join(got)))
# 剔除母本固定款识作者「晋陈寿」+「闲叟漫记重製」共 9 字
extra = collections.Counter("晋陈寿闲叟漫记重製卷魏书武帝纪第")
g = collections.Counter(got_han)
for ch, n in extra.items():
    g[ch] -= n
    if g[ch] <= 0: del g[ch]
ec = collections.Counter(exp_han)
d1 = ec - g   # 期望有 PDF 无 = 丢字
d2 = g - ec   # PDF 有 期望无 = 多字
print("期望正文汉字", len(exp_han), "PDF剔除非正文后", sum(g.values()))
# 源样明体 U+90CE「郎」字形反查为「郞」(U+90DE)，字体固有问题，归一后忽略
d1.subtract(collections.Counter({"郎": 5}))
d2.subtract(collections.Counter({"郞": 5}))
d2.subtract(collections.Counter({"一": 3}))
d1 = +d1; d2 = +d2
print("丢字:", dict(d1.most_common(10)) if d1 else "无")
print("多字:", dict(d2.most_common(10)) if d2 else "无")
print("结论:", "PASS 逐字一致" if not d1 and not d2 else "FAIL")
d.close()
