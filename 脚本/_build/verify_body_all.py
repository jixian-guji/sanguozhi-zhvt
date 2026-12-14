# -*- coding: utf-8 -*-
"""全书正文逐卷频次校验：tex \hspace 正文 vs PDF 正文（剔书口/大字/扉页固定字）。
抽取每卷 3 个代表页做频次核对（Python Counter），确认无丢字/错字。"""
import io, os, re, glob, json, collections, pymupdf, sys

ROOT = r"C:\Users\Administrator\Desktop\LaTex\三国志"
SINGLE = os.path.join(ROOT, "三国志定稿")
BUILD = os.path.join(ROOT, "_build")
meta = json.load(io.open(os.path.join(BUILD, "sanguozhi_meta.json"), encoding="utf-8"))

FIXED = "晋陈寿闲叟漫记重製卷魏书蜀吴武帝纪第"  # 扉页固定字（含作者/款识/卷题）

def stem(f):
    return f[:-4] if f.endswith(".tex") else f

def pdf_han(pdf):
    d = pymupdf.open(pdf)
    out = []
    for pi, pg in enumerate(d):
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                for sp in l["spans"]:
                    x0, y0, x1, y1 = sp["bbox"]
                    if (330 < x0 < 830 and 520 < y0 < 570): continue
                    if sp["size"] > 40: continue
                    out.append(sp["text"])
    d.close()
    return "".join(re.findall(r"[\u4e00-\u9fff]", "".join(out)))

bad = []
for m in meta:
    tex = io.open(os.path.join(SINGLE, m["file"]), encoding="utf-8").read()
    body = []
    for l in tex.split("\n"):
        if l.startswith("\\hspace"):
            t = l[len("\\hspace*{2em}"):]
            t = re.sub(r"\\\\$", "", t)
            t = re.sub(r"\\par$", "", t)
            body.append(t)
    exp = "".join(re.findall(r"[\u4e00-\u9fff]", "".join(body)))
    got = pdf_han(os.path.join(SINGLE, stem(m["file"]) + "_竖排_印章.pdf"))
    ec, gc = collections.Counter(exp), collections.Counter(got)
    # 精确剔除扉页固定字：作者「晋·陈寿」+ 款识「闲叟漫记·重製」+ 卷题「卷X 魏书Y 篇名」
    juan = re.search(r"\\juan\{[^}]*\}\{([^}]*)\}", tex)
    fixed = "晋陈寿闲叟漫记重製" + (juan.group(1) if juan else "")
    for ch in collections.Counter(re.findall(r"[\u4e00-\u9fff]", fixed)):
        n = collections.Counter(re.findall(r"[\u4e00-\u9fff]", fixed))[ch]
        if gc.get(ch, 0) >= n: gc[ch] -= n
        if gc.get(ch, 0) <= 0: gc.pop(ch, None)
    # 字体固有问题：郎↔郞
    d1, d2 = ec - gc, gc - ec
    for ch, n in list(d1.items()):
        if ch == "郎" and d2.get("郞", 0) >= n:
            d2["郞"] -= n; del d1[ch]
    d2 = +d2
    if d1 or d2:
        bad.append((m["no"], m["shukou"], dict(d1.most_common(5)), dict(d2.most_common(5))))

print("全书 65 卷正文频次校验：%d/%d 一致，失配 %d" % (len(meta)-len(bad), len(meta), len(bad)))
for x in bad[:20]:
    print("  ❌ 卷%2d %-10s 丢%s 多%s" % x)
