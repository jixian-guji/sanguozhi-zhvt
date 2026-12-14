# -*- coding: utf-8 -*-
r"""《三国志》三部合订本 + 三份部目录册 + 全书总目册。

沿用《史记》《后汉书》合订铁律：每部一个 document，导言只留一份；
每篇 \maketitle 前重设 chapter/title tl 与大字比例；篇间 \clearpage；
目录条目内联；书口页码通部连续。

三部：魏书（卷一～三十）、蜀书（卷三十一～四十五）、吴书（卷四十六～六十五）。
"""
import io, os, re, sys, json, shutil, subprocess

ROOT = r"C:\Users\Administrator\Desktop\LaTex\三国志"
SINGLE = os.path.join(ROOT, "三国志定稿")
OUT = os.path.join(ROOT, "三国志三部")
BUILD = os.path.join(ROOT, "_build")
os.makedirs(OUT, exist_ok=True)

XELATEX = r"C:\texlive\2026\bin\windows\xelatex.exe"
if not os.path.exists(XELATEX):
    XELATEX = "xelatex"
for f in ("zhvt-classic.cls", "yshs.png"):
    for d in (BUILD, OUT):
        if not os.path.exists(os.path.join(d, f)):
            shutil.copy2(os.path.join(SINGLE, f), os.path.join(d, f))

META = json.load(io.open(os.path.join(BUILD, "sanguozhi_meta.json"), encoding="utf-8"))
TPL = os.path.join(SINGLE, META[0]["file"] if META[0]["file"].endswith(".tex") else META[0]["file"] + ".tex")

CATS = [
    dict(key="wei", part="魏书", title="三国志魏书", shukou="魏书",
         head="三国志魏书目录", cat="魏书　凡三十卷", a=1, b=30,
         note="凡三十卷　卷一至卷三十", pdf="三国志·魏书"),
    dict(key="shu", part="蜀书", title="三国志蜀书", shukou="蜀书",
         head="三国志蜀书目录", cat="蜀书　凡十五卷", a=31, b=45,
         note="凡十五卷　卷三十一至卷四十五", pdf="三国志·蜀书"),
    dict(key="wu", part="吴书", title="三国志吴书", shukou="吴书",
         head="三国志吴书目录", cat="吴书　凡二十卷", a=46, b=65,
         note="凡二十卷　卷四十六至卷六十五", pdf="三国志·吴书"),
]
SECTIONS = [(1, 30, "魏书　凡三十卷"), (31, 45, "蜀书　凡十五卷"),
            (46, 65, "吴书　凡二十卷")]
ALL = dict(key="all", title="三国志全书总目", shukou="三国志总目",
           head="三国志全书总目", cat="", a=1, b=65,
           note="凡六十五卷　三部俱备", pdf="三国志全书总目_六十五卷")

LEAD, GAP, WIDTH = "2em", "1em", 8

def juan_no(m):
    return "卷" + m["book"].replace("书", "")

def catalog_lines(c, allmode=False):
    g = [m for m in META if c["a"] <= m["no"] <= c["b"]]
    lines = []
    def entry(m):
        nm = m["shukou"] + "　" * (WIDTH - len(m["shukou"]))
        return r"\par\hspace{%s}%s\hspace{%s}%s" % (LEAD, nm, GAP, juan_no(m))
    if allmode:
        for a, b, label in SECTIONS:
            lines.append(r"\par\hspace{%s}%s" % (LEAD, label))
            for m in g:
                if a <= m["no"] <= b:
                    lines.append(entry(m))
    else:
        lines.append(r"\par\hspace{%s}%s" % (LEAD, c["cat"]))
        for m in g:
            lines.append(entry(m))
    lines.append(r"\par\hspace{%s}%s" % (LEAD, c["note"]))
    return lines, g

def head_of(c, is_cat):
    base = io.open(TPL, encoding="utf-8").read()
    head = base[:base.index(r"\maketitle")]
    head = head.replace(r"\title{三国志}[" + META[0]["shukou"] + "]",
                        r"\title{三国志}[" + c["shukou"] + "]")
    assert r"\title{三国志}" in head, "母本 title 行结构已变"
    if not is_cat:
        old_pn = r"\setdynamiccontents * { page~number } { \color{sealbrown} \quad \zhnum { page } }"
        new_pn = (r"\setdynamiccontents * { page~number } { \color{sealbrown} "
                  r"\vbox { \vskip 10.1pt \hbox to \l__zhvt_shukou_page_number_height_dim "
                  r"{ \hfil \fontsize{16pt}{16pt}\selectfont \quad \zhnum { page } \hfil } } }")
        if old_pn in head:
            head = head.replace(old_pn, new_pn, 1)
        else:
            assert "shukou_page_number_height_dim" in head
        # 三部页数：魏书 605 / 蜀书 178 / 吴书 316 页，末页最多 5 字
        # （「三百一十六」）+ \quad 前缀 1 位 → 6 字位足矣，无需 8 字位。
        # ⚠ 曾误设吴书 8 字位致 chapter 框仅 6 字位，长篇名「孙破虏讨逆传」
        #   与「三国志」共 9 字溢出裁切；改回 6 字位 + 18pt 章题。
        head = head.replace("shukou page number chars = 5",
                            "shukou page number chars = 6")
    return head

def inject(c, lines, inline):
    body = (r"""\ExplSyntaxOn
\tl_set:Nn \l__zhvt_chapter_title_tl { %s }
\ExplSyntaxOff
\RenewDocumentCommand \tableofcontents { }
  {
    \clearpage
    %s
%s
    \clearpage
  }
""" % (c["shukou"], c["head"],
       "\n".join(lines) if inline else r"\input { contents_%s.tex }" % c["key"]))
    return body

def make_catalog_tex(c):
    lines, g = catalog_lines(c, allmode=(c["key"] == "all"))
    cf = "contents_%s.tex" % c["key"]
    io.open(os.path.join(BUILD, cf), "w", encoding="utf-8", newline="").write(
        "\n".join(lines) + "\n")
    head = head_of(c, True).replace(r"\begin{document}",
                                    inject(c, lines, False) + "\n" + r"\begin{document}", 1)
    tex = head + "\n\\gridall\n\\tableofcontents\n\\end{document}\n"
    fn = os.path.join(BUILD, "ml_%s.tex" % c["key"])
    io.open(fn, "w", encoding="utf-8", newline="").write(tex)
    dtex = tex.replace(cf, "目录_%s_条目.tex" % c["title"])
    io.open(os.path.join(OUT, "目录_" + c["title"] + ".tex"), "w",
            encoding="utf-8", newline="").write(dtex)
    io.open(os.path.join(OUT, "目录_%s_条目.tex" % c["title"]), "w",
            encoding="utf-8", newline="").write("\n".join(lines) + "\n")
    return fn, cf, lines

def make_hebu_tex(c):
    lines, g = catalog_lines(c, allmode=False)
    head = head_of(c, False).replace(
        r"\begin{document}", inject(c, lines, True) + "\n" + r"\begin{document}", 1)
    bodies = []
    for m in g:
        fp = m["file"] if m["file"].endswith(".tex") else m["file"] + ".tex"
        t = io.open(os.path.join(SINGLE, fp), encoding="utf-8").read()
        body = t[t.index(r"\maketitle"):t.index(r"\end{document}")].rstrip()
        pn = m["shukou"]
        n_chars = len(pn)
        ratio = "3" if n_chars <= 7 else "%.4f" % (3.0 * 7.0 / n_chars)
        fix = (r"\ExplSyntaxOn" + "\n"
               + r"\tl_set:Nn \l__zhvt_chapter_title_tl { " + pn + " }\n"
               + r"\tl_set:Nn \l__zhvt_title_display_tl { " + pn + " }\n"
               + r"\fp_set:Nn \l__zhvt_title_display_ratio_fp { " + ratio + " }\n"
               + r"\ExplSyntaxOff" + "\n")
        bodies.append("%% ===== 卷%3d　%s　书口/扉页篇名=%s =====" % (m["no"], m["title"], pn)
                      + "\n\\clearpage\n" + fix + body)
    tex = (head + "\n\\gridall\n\\tableofcontents\n\n"
           + "\n\n".join(bodies) + "\n\n\\end{document}\n")
    fn = os.path.join(OUT, c["pdf"] + ".tex")
    io.open(fn, "w", encoding="utf-8", newline="").write(tex)
    return fn, g

def compile(job, texfn, cwd=BUILD):
    for ext in ("aux", "out", "toc"):
        p = os.path.join(cwd, job + "." + ext)
        if os.path.exists(p):
            io.open(p, "w", encoding="utf-8").close()
    r = subprocess.run([XELATEX, "-jobname", job, "-interaction=nonstopmode",
                        "-halt-on-error", os.path.basename(texfn)],
                       cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log = r.stdout.decode("utf-8", errors="replace")
    io.open(os.path.join(BUILD, job + ".log"), "w", encoding="utf-8").write(log)
    pdf = os.path.join(cwd, job + ".pdf")
    miss = len(re.findall("Missing character", log))
    return r.returncode == 0 and os.path.exists(pdf), miss, pdf

def main():
    do_compile = "--compile" in sys.argv
    print("== 生成 tex ==")
    for c in CATS + [ALL]:
        fn, cf, lines = make_catalog_tex(c)
        print("  目录册 %-12s %3d 列" % (c["title"], len(lines)))
    for c in CATS:
        fn, g = make_hebu_tex(c)
        print("  合订本 %-12s %3d 篇 %.1f KB" % (c["pdf"], len(g), os.path.getsize(fn)/1024))
    if not do_compile:
        print("\n（仅生成 tex；加 --compile 启动编译）")
        return
    print("\n== 编译目录册 ==")
    for c in CATS + [ALL]:
        job = "ml_%s" % c["key"]
        fn = os.path.join(BUILD, job + ".tex")
        ok, miss, pdf = compile(job, fn)
        dst = (os.path.join(OUT, ALL["pdf"] + ".pdf") if c["key"] == "all"
               else os.path.join(OUT, "目录_" + c["title"] + ".pdf"))
        if ok:
            shutil.copy2(pdf, dst)
        print("  %-12s 编译:%s 零缺字:%s" % (c["title"], ok, miss == 0), flush=True)
    print("\n== 编译三部合订 ==")
    rep = []
    for c in CATS:
        job = "hb_%s" % c["key"]
        src = os.path.join(OUT, c["pdf"] + ".tex")
        tmp = os.path.join(BUILD, job + ".tex")
        shutil.copy2(src, tmp)
        ok, miss, pdf = compile(job, tmp)
        if ok:
            shutil.copy2(pdf, os.path.join(OUT, c["pdf"] + ".pdf"))
        print("  %-12s 编译:%s 零缺字:%s" % (c["pdf"], ok, miss == 0), flush=True)
        rep.append(dict(部=c["pdf"], ok=ok, 零缺字=(miss == 0)))
    json.dump(rep, io.open(os.path.join(BUILD, "_hebu_report.json"), "w",
                           encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
