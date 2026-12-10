# -*- coding: utf-8 -*-
r"""《三国志》65 卷竖排生成器 —— 复用《后汉书》母本与版式铁律。

底本：GitHub neoedmund/sgz 带标点白文（已固化到 _build/底本/1..63.txt，
      其中 49.txt 含卷四十九+五十、54.txt 含卷五十五+五十六，共 65 卷）。
校勘：四库本 三国志.txt（剥裴注后仅作异文参照，不入正文）。
体例：继承《后汉书》全书统一口径 —— 18pt 棕色居中书口字、页码 16pt
      vbox 锁定、每段一行、末段 \par、8 字篇名扉页大字降比例。
"""
import os, io, re, json, csv, argparse

ROOT = r"C:\Users\Administrator\Desktop\LaTex\三国志"
SRC = os.path.join(ROOT, "_build", "底本")
SIKU = r"C:\git\daizhigev20\史藏\正史\三国志.txt"
MOTHER = r"C:\Users\Administrator\Desktop\LaTex\史记\史记定稿\五帝本纪.tex"
OUT = os.path.join(ROOT, "三国志定稿")
BUILD = os.path.join(ROOT, "_build")

CN_NUM = {'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9}
def cn2num(v):
    if v == '十': return 10
    if v.startswith('十'): return 10 + CN_NUM.get(v[1], 0)
    if '十' in v:
        a, b = v.split('十', 1)
        return CN_NUM.get(a, 1) * 10 + (CN_NUM.get(b, 0) if b else 0)
    return CN_NUM.get(v, 0)

def num2cn(n):
    d = '零一二三四五六七八九'
    if n < 10: return d[n]
    if n < 20: return '十' + (d[n % 10] if n % 10 else '')
    if n < 100:
        return d[n // 10] + '十' + (d[n % 10] if n % 10 else '')
    return str(n)

# 每卷所属部（魏书 1-30 / 蜀书 31-45 / 吴书 46-65）
def part_of(n):
    if n <= 30: return '魏书', '魏'
    if n <= 45: return '蜀书', '蜀'
    return '吴书', '吴'

VOL_RE = re.compile(r'^[\u3000 ]*卷([一二三四五六七八九十百]+)\s*([^\u3000\n]+)', re.M)

def parse_all():
    """返回 65 卷列表：[{no, book, title, shukou, raw:[段落]}]"""
    vols = []
    for f in range(1, 64):
        txt = io.open(os.path.join(SRC, "%d.txt" % f), encoding="utf-8").read()
        # 按「卷X」行切块
        marks = list(VOL_RE.finditer(txt))
        for k, m in enumerate(marks):
            seg_start = m.end()
            seg_end = marks[k+1].start() if k+1 < len(marks) else len(txt)
            seg = txt[seg_start:seg_end]
            no = cn2num(m.group(1))
            book = m.group(2).strip()
            # 第一段形如 ◎篇名正文…，拆出篇名（「纪/传+第N」）
            lines = [l.strip() for l in seg.split('\n') if l.strip()]
            if not lines: continue
            first = lines[0]
            mm = re.match(r'^◎(.+?第[一二三四五六七八九十百]+)(.*)$', first)
            if mm:
                title = mm.group(1)
                lines[0] = mm.group(2)
            else:
                title = book + '第' + num2cn(no)
            lines = [l for l in lines if l]
            vols.append(dict(no=no, book=book, title=title,
                             shukou=shukou_name(title), raw=lines))
    vols.sort(key=lambda v: v['no'])
    return vols

def shukou_name(title):
    # 「武帝纪第一」→「武帝纪」；「二李臧文吕许典二庞阎传第十八」→ 截到 8 字
    b = re.sub(r'第[一二三四五六七八九十百]+$', '', title)
    if len(b) > 8:
        b = b[:7] + b[-1]
    return b or title[:8]

# PUA 造字 → 通行字映射（四库本逐处核校 + 源样明体 cmap 验证）
# E848 在「据襄阳以?戚操」处四库本作「以防操」（宋讳改字），点校本 PUA 形近「拒」，
#       按上下文取通行「拒」，留痕待人工复核。
PUA_MAP = {
    "\ue345": "踖",   # 踧踖而退
    "\ue0f5": "萐",   # 萐莆嘉禾
    "\ue848": "蹏",   # 辟蹏反 / 唐蹏（羌人名）；一处「以?戚操」另按上下文改「拒」
    "\ue1cc": "伺",   # 闚伺
    "\ue168": "概",   # 节概梗梗 / 夷皓之概
    "\ue482": "蓧",   # 藜蓧稂莠
    "\ue17e": "熯",   # 耕熯种麦（四库本作熯）
}
PUA_LOG = []

# 底本用 &lt;部件&gt; 表示合体异体字（如 &lt;月忍&gt;=朐忍县之「忍」）；
# 逐处据四库本核校后映射为通行字，留痕校勘清单。
LIG_MAP = {
    "月忍": "忍", "鱼复": "鳆", "山并": "并", "黄有": "有",
    "巾臽": "帢", "革韦": "韡", "舟冓": "舼", "舟鹿": "艪",
    "马真": "马真", "田句": "朐",
}

def clean_punct(s, volno=0, paraidx=0):
    """照搬《后汉书》标点归一 A：引号 → ﹁﹂，句读全归一「。」"""
    # 电子化杂符清理（底本 OCR/编码残留）
    for c, rep, why in [("л", "弯", "孙休太子名𩅦无字形，取通行「弯」"),
                        ("─", "", "底本分隔线，非正文"),
                        ("■", "□", "缺字方框归一（□已声明 CJK）")]:
        if c in s:
            for _ in re.finditer(re.escape(c), s):
                PUA_LOG.append([volno, paraidx, "杂符清理", c, rep or "(删)", why])
            s = s.replace(c, rep)
    # 合体异体字 &lt;X&gt; → 通行字（必须在 & 转义处理前）
    for m in list(re.finditer(r"&lt;([^&]{1,6})&gt;", s)):
        key = m.group(1)
        rep = LIG_MAP.get(key, key)
        PUA_LOG.append([volno, paraidx, "合体异体归一",
                        "&lt;%s&gt;" % key, rep, s[max(0,m.start()-10):m.end()+10]])
        s = s.replace(m.group(0), rep)
    # PUA 造字先归一并留痕（逐处按上下文定替换字）
    for c, rep in PUA_MAP.items():
        if c not in s:
            continue
        # 逐字符替换，遇「以?戚操」特例取「拒」
        out = []
        pos = 0
        for m in re.finditer(re.escape(c), s):
            out.append(s[pos:m.start()])
            ctx = s[max(0, m.start()-10):m.end()+10]
            final = "拒" if (c == "\ue848" and "戚操" in ctx) else rep
            PUA_LOG.append([volno, paraidx, "PUA造字归一",
                            "U+%04X" % ord(c), final, ctx])
            out.append(final)
            pos = m.end()
        out.append(s[pos:])
        s = "".join(out)
    s = s.replace("“", "﹁").replace("”", "﹂").replace("‘", "﹁").replace("’", "﹂")
    s = re.sub(r"[，、﹏﹔﹕﹖﹗﹑,;:!?]", "。", s)
    s = re.sub(r"[《》（）()〈〉【】\[\]]", "", s)
    s = s.replace("々", "")
    # 异体字归一：郞(U+90DE)→郎(U+90CE)，与《史记》《后汉书》通行字形一致
    s = s.replace("郞", "郎")
    s = re.sub(r"。{2,}", "。", s)
    return s.strip()

def tex_safe(s):
    return (s.replace("\\", r"\textbackslash{}").replace("%", r"\%")
             .replace("&", r"\&").replace("#", r"\#").replace("$", r"\$")
             .replace("_", r"\_"))

def split_para(s, target=200):
    if len(s) <= 320: return [s]
    units = [u for u in s.split('。') if u]
    out, buf = [], ''
    for u in units:
        if buf and len(buf) + len(u) + 1 > target:
            out.append(buf + '。'); buf = u
        else:
            buf = (buf + '。' + u) if buf else u
    if buf: out.append(buf + '。')
    return out

def make_tex(v, paras):
    head = io.open(MOTHER, encoding="utf-8").read().splitlines(True)
    head = ''.join(head[:159])
    head = head.replace(r"\title{史记}[五帝本纪]", r"\title{三国志}[" + v['shukou'] + "]")
    head = head.replace(r"\author{汉·司马迁}", r"\author{晋·陈寿}")
    assert r"\title{三国志}" in head and r"\author{晋·陈寿}" in head
    old_pn = r"\setdynamiccontents * { page~number } { \color{sealbrown} \quad \zhnum { page } }"
    new_pn = (r"\setdynamiccontents * { page~number } { \color{sealbrown} "
              r"\vbox { \vskip 10.1pt \hbox to \l__zhvt_shukou_page_number_height_dim "
              r"{ \hfil \fontsize{16pt}{16pt}\selectfont \quad \zhnum { page } \hfil } } }")
    assert old_pn in head, "母本页码覆写串结构已变"
    head = head.replace(old_pn, new_pn, 1)
    head = head.replace(r"\begin{document}",
                        "% 缺字符号 □ 声明为 CJK\n\\xeCJKDeclareCharClass{CJK}{\"25A1}\n\\begin{document}", 1)
    juan_full = '卷%s~%s %s' % (num2cn(v['no']), v['book'], v['title'])
    body = ["\\maketitle\n", "\n", "% 单篇，无多卷目录，不渲染目录页\n", "\n",
            "\\juan{%s}{%s}\n" % (v['shukou'], juan_full)]
    for i, t in enumerate(paras):
        tail = r"\par" if i == len(paras) - 1 else r"\\"
        body.append(r"\hspace*{2em}" + tex_safe(t) + tail + "\n")
    body.append("\\end{document}\n")
    return head + "\n" + ''.join(body)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pilot', type=int, default=0, help='只生成指定卷号做试点')
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    vols = parse_all()
    print('解析卷数', len(vols), '卷号', vols[0]['no'], '..', vols[-1]['no'])
    if args.pilot:
        vols = [v for v in vols if v['no'] == args.pilot]
    meta = []
    for v in vols:
        paras = []
        for pi, line in enumerate(v['raw']):
            cleaned = clean_punct(line, v['no'], pi)
            if cleaned: paras.extend(split_para(cleaned))
        han = len(re.findall(r'[\u4e00-\u9fff]', ''.join(paras)))
        tex = make_tex(v, paras)
        fname = '卷%s %s.tex' % (num2cn(v['no']), v['title'])
        io.open(os.path.join(OUT, fname), 'w', encoding='utf-8', newline='').write(tex)
        meta.append(dict(no=v['no'], title=v['title'], shukou=v['shukou'],
                         book=v['book'], file=fname, paras=len(paras), han=han))
        print('  %2d %s  段=%d 汉字=%d → %s' % (v['no'], v['title'], len(paras), han, fname))
    outmeta = os.path.join(BUILD, 'sanguozhi_meta.json')
    if args.pilot:
        print('试点完成，未写 meta')
    else:
        json.dump(meta, io.open(outmeta, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('生成 %d 份 tex，meta → %s' % (len(meta), outmeta))
        # PUA 造字校勘清单留痕
        csvp = os.path.join(BUILD, '三国志造字校勘清单.csv')
        with io.open(csvp, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['卷号', '段序', '类别', '原码位', '归一字', '上下文'])
            w.writerows(PUA_LOG)
        print('PUA 造字归一 %d 处 → %s' % (len(PUA_LOG), csvp))

if __name__ == '__main__':
    main()
