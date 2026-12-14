# -*- coding: utf-8 -*-
"""生成《三国志》篇目总表 CSV：卷次／部／篇名／书口名／单篇页数／合订起止页。"""
import io, os, csv, json, collections, pymupdf

BASE = r"C:\Users\Administrator\Desktop\LaTex\三国志"
SINGLE = os.path.join(BASE, "三国志定稿")
FOUR = os.path.join(BASE, "三国志三部")
BUILD = os.path.join(BASE, "_build")
meta = json.load(io.open(os.path.join(BUILD, "sanguozhi_meta.json"), encoding="utf-8"))

PARTS = [(1, 30, "魏书", "三国志·魏书"), (31, 45, "蜀书", "三国志·蜀书"),
         (46, 65, "吴书", "三国志·吴书")]
CATS = {"三国志·魏书": "目录_三国志魏书.pdf",
        "三国志·蜀书": "目录_三国志蜀书.pdf",
        "三国志·吴书": "目录_三国志吴书.pdf"}

def stem(f):
    return f[:-4] if f.endswith(".tex") else f

rows = []
for a, b, part, hebu in PARTS:
    cat = os.path.join(FOUR, CATS[hebu])
    catpages = pymupdf.open(cat).page_count if os.path.exists(cat) else 0
    cursor = catpages + 1
    for m in meta[a - 1:b]:
        sp = os.path.join(SINGLE, stem(m["file"]) + "_竖排_印章.pdf")
        n = pymupdf.open(sp).page_count if os.path.exists(sp) else 0
        rows.append([m["no"], m["book"], part, m["title"], m["shukou"],
                     m["paras"], m["han"], n, hebu,
                     "%d–%d" % (cursor, cursor + n - 1) if n else "",
                     stem(m["file"]) + "_竖排_印章.pdf"])
        cursor += n
    print("%-12s 目录%d页 + 单篇%d页 = 合计%d页" %
          (hebu, catpages, cursor - catpages - 1, cursor - 1))

out = os.path.join(FOUR, "三国志篇目总表_六十五卷.csv")
with io.open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["卷次", "卷号", "部", "篇名", "书口名", "段数", "汉字数",
                "单篇页数", "合订本", "合订起止页", "单篇PDF"])
    w.writerows(rows)
print("\n写出", out, len(rows), "条")
print("分部:", dict(collections.Counter(r[2] for r in rows)))
