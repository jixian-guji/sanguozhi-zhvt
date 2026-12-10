# -*- coding: utf-8 -*-
"""65 卷 tex 全局体检：PUA / 缺字 / 特殊符号 / 超长篇名 / 扩区字"""
import io, re, os, collections, json

ROOT = r"C:\Users\Administrator\Desktop\LaTex\三国志"
OUT = os.path.join(ROOT, "三国志定稿")
meta = json.load(io.open(os.path.join(ROOT, "_build", "sanguozhi_meta.json"), encoding="utf-8"))

pua = collections.Counter()
ext = collections.Counter()
issues = []
for v in meta:
    s = io.open(os.path.join(OUT, v["file"]), encoding="utf-8").read()
    body = s[s.find("\\maketitle"):]
    for c in re.findall(r"[\ue000-\uf8ff]", body): pua[c] += 1
    for c in re.findall(r"[\U00020000-\U0003ffff]", body): ext[c] += 1
    for ch, name in [("□", "缺字方框"), ("○", "校勘圆"), ("*", "星号"),
                     ("【", "方括号"), ("郞", "郞异体")]:
        n = body.count(ch)
        if n: issues.append((v["no"], name, n))
    if len(v["shukou"]) > 8: issues.append((v["no"], "书口名>8字", len(v["shukou"])))

print("PUA:", dict((hex(ord(c)), n) for c, n in pua.most_common(20)) if pua else "无")
print("CJK扩区:", dict((hex(ord(c)), n) for c, n in ext.most_common(20)) if ext else "无")
print("异常项:", issues if issues else "无")
print("篇名字数分布:", dict(collections.Counter(len(v["title"]) for v in meta)))
print("书口名字数分布:", dict(collections.Counter(len(v["shukou"]) for v in meta)))
# 超长书口名
print("书口名≥8字:")
for v in meta:
    if len(v["shukou"]) >= 8:
        print("  %2d %s (%d字)" % (v["no"], v["shukou"], len(v["shukou"])))
