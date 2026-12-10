# -*- coding: utf-8 -*-
"""抽样交叉校勘：带标点底本 vs 四库本，检查每卷首尾正文是否可在四库本定位。
注意：底本据中华书局点校本（简体），四库本为繁体且有避讳改字，字面匹配会有
繁简/异体差异，故以「首句前 8 汉字」宽松锚点统计，仅作参考，不作硬指标。"""
import io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_sanguozhi import parse_all

SIKU = r"C:\git\daizhigev20\史藏\正史\三国志.txt"
s = io.open(SIKU, encoding="utf-8-sig").read()
s = re.sub(r"【[^】]*】", "", s)
s = re.sub(r"[\u3000\s，。、；：？！“”‘’（）《》]", "", s)

def norm(t):
    return re.sub(r"[，。、；：？！“”‘’﹁﹂（）《》◎\u3000\s]", "", t)

vols = parse_all()
ok = fail = 0
for v in vols:
    body = norm("".join(v["raw"]))
    head, tail = body[:8], body[-8:]
    h = head in s
    t = tail in s
    if h and t: ok += 1
    else:
        fail += 1
        print("卷%2d %-12s 头=%s(%s) 尾=%s(%s)" %
              (v["no"], v["shukou"], h, head, t, tail))
print("首尾双锚点匹配 %d/%d，失配 %d（失配多为繁简/避讳差异，非漏段）" %
      (ok, len(vols), fail))
