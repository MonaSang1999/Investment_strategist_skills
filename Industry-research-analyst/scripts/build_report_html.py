#!/usr/bin/env python3
"""把研究报告、图表和数据底稿合成一个可直接打开展示的自包含 HTML：report.html。

目录约定（<目录> 指某次研究的交付目录，如 "<输出根目录>/半导体_20261201"；路径含空格时必须加引号）：
  <目录>/industry_workbook.xlsx   最终交付：数据底稿
  <目录>/ppt_outline.md           最终交付：PPT大纲
  <目录>/report.html              最终交付：本脚本生成
  临时目录                        默认 ~/.industry_research_work/<目录名>/（在本机，不在iCloud里；最后由 --clean 删除）
      report.md                   报告正文（Markdown）；图用 ![图题](figures/xxx.png) 引用；
                                  Mermaid用 ```mermaid 围栏；结论后用 [E12] 标注证据编号
      figures/*.png               正文引用的图
      evidence_log.csv            证据台账（底稿里已有 evidence_log sheet 时优先用sheet）
      data/                       取数脚本的原始输出

用法：
  生成：    python build_report_html.py <目录> --title "半导体行业深度研究" --cutoff 2026-09-30
  生成并清理临时目录：  加上 --clean（有硬性问题时不会清理）
  还原：    python build_report_html.py <目录> --extract
            从 report.html 里还原临时目录下的 report.md 和 figures/，用于修改报告或补做PPT

HTML特点：
  - 图片以base64内嵌，并且内嵌了Markdown源码，单文件即可发给别人，也可随时还原再改
  - Mermaid图通过CDN渲染，打开HTML时需要联网；离线时显示图的源代码
  - 正文里的 [E12] 可点击，跳到文末证据表对应行，鼠标悬停显示来源名称
  - 左侧目录、深浅色自适应、可直接打印为PDF

依赖：pip install markdown pandas openpyxl
"""
import argparse
import base64
import datetime as dt
import html
import mimetypes
import os
import re
import shutil
import sys

try:
    import markdown
    import pandas as pd
except ImportError:
    print("缺少依赖，请先运行：pip install markdown pandas openpyxl", file=sys.stderr)
    sys.exit(1)

EXPECTED_SHEETS = ["分类树", "产业链", "市场规模", "公司财务", "估值", "赛道评分", "景气指标", "evidence_log"]
MERMAID_CDN = "https://cdn.jsdelivr.net/npm/mermaid@10.9.3/dist/mermaid.min.js"
EV_PATTERN = re.compile(r"\[(E\d+(?:\s*[,，、]\s*E\d+)*)\]")

CSS = """
:root{--bg:#fff;--fg:#1f2328;--muted:#656d76;--line:#d8dee4;--card:#f6f8fa;--accent:#0b5cad;--warn:#9a6700;--warnbg:#fff8c5}
@media (prefers-color-scheme:dark){:root{--bg:#0f1318;--fg:#e6e9ee;--muted:#9aa4b2;--line:#2d343d;--card:#171c23;--accent:#6cb2ff;--warn:#e3b341;--warnbg:#3a2f0a}}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:16px}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.75 -apple-system,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC","Segoe UI",sans-serif}
.layout{display:flex;max-width:1280px;margin:0 auto}
nav{position:sticky;top:0;align-self:flex-start;height:100vh;overflow:auto;width:280px;flex:none;padding:24px 16px;border-right:1px solid var(--line);font-size:14px}
nav ul{list-style:none;margin:0;padding-left:14px}
nav>div>ul{padding-left:0}
nav a{color:var(--muted);text-decoration:none;display:block;padding:2px 0}
nav a:hover{color:var(--accent)}
main{flex:1;min-width:0;padding:32px 40px 80px;max-width:960px}
header.top{border-bottom:1px solid var(--line);margin-bottom:24px;padding-bottom:16px}
header.top h1{margin:0 0 8px;font-size:30px;line-height:1.3}
header.top .meta{color:var(--muted);font-size:14px}
h2{margin-top:2.2em;padding-bottom:6px;border-bottom:1px solid var(--line)}
h3{margin-top:1.6em}
table{border-collapse:collapse;width:100%;font-size:14px;margin:12px 0}
th,td{border:1px solid var(--line);padding:6px 10px;text-align:left;vertical-align:top}
th{background:var(--card);position:sticky;top:0}
.tablewrap{overflow-x:auto;max-height:70vh;overflow-y:auto;margin:12px 0}
.tablewrap table{margin:0}
img{max-width:100%;height:auto;display:block;margin:12px auto;border:1px solid var(--line);border-radius:6px;background:#fff}
pre.mermaid{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:16px;overflow-x:auto;text-align:center;white-space:pre}
code{background:var(--card);padding:1px 5px;border-radius:4px;font-size:90%}
blockquote{margin:12px 0;padding:8px 16px;border-left:4px solid var(--accent);background:var(--card);color:var(--muted)}
sup.ev a{color:var(--accent);text-decoration:none;font-size:12px;margin-left:1px}
tr:target td{background:var(--warnbg)}
details{margin:14px 0;border:1px solid var(--line);border-radius:6px;padding:4px 14px}
summary{cursor:pointer;font-weight:600;padding:8px 0}
.warnbox{background:var(--warnbg);color:var(--warn);border:1px solid var(--warn);border-radius:6px;padding:10px 14px;margin:12px 0;font-size:14px}
.small{color:var(--muted);font-size:13px}
@media (max-width:900px){nav{display:none}main{padding:20px 16px 60px}}
@media print{nav{display:none}main{max-width:none;padding:0}.tablewrap{max-height:none;overflow:visible}details{border:none}}
"""


def default_work(base):
    """临时目录放在本机 ~/.industry_research_work/<目录名>，不放进iCloud同步的输出目录。"""
    name = os.path.basename(os.path.abspath(base))
    return os.path.join(os.path.expanduser("~"), ".industry_research_work", name)


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def load_evidence(base, work):
    """优先读workbook里的evidence_log sheet，其次evidence_log.csv。返回DataFrame或None。"""
    wb = os.path.join(base, "industry_workbook.xlsx")
    if os.path.exists(wb):
        try:
            sheets = pd.read_excel(wb, sheet_name=None, dtype=str)
            if "evidence_log" in sheets:
                return sheets["evidence_log"].fillna("")
        except Exception as e:  # noqa: BLE001
            print(f"警告：读取底稿失败：{e}", file=sys.stderr)
    csv_path = os.path.join(work, "evidence_log.csv")
    if os.path.exists(csv_path):
        return pd.read_csv(csv_path, dtype=str, encoding="utf-8-sig").fillna("")
    return None


def df_to_html(df, link_url=True):
    df = df.copy().fillna("")
    cols = list(df.columns)
    out = ['<div class="tablewrap"><table><thead><tr>']
    out += [f"<th>{html.escape(str(c))}</th>" for c in cols]
    out.append("</tr></thead><tbody>")
    for _, row in df.iterrows():
        rid = ""
        if "id" in df.columns and re.fullmatch(r"E\d+", str(row["id"]).strip()):
            rid = f' id="ev-{html.escape(str(row["id"]).strip())}"'
        out.append(f"<tr{rid}>")
        for c in cols:
            v = str(row[c])
            if link_url and str(c).lower() == "url" and v.startswith(("http://", "https://")):
                out.append(f'<td><a href="{html.escape(v)}" target="_blank" rel="noopener">链接</a></td>')
            else:
                out.append(f"<td>{html.escape(v)}</td>")
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def embed_images(body, work, problems):
    def repl(m):
        src = m.group(2)
        if src.startswith(("http://", "https://", "data:")):
            return m.group(0)
        path = os.path.join(work, src)
        if not os.path.exists(path):
            problems.append(f"图片缺失：{src}")
            return f'<div class="warnbox">图片缺失：{html.escape(src)}</div>'
        mime = mimetypes.guess_type(path)[0] or "image/png"
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        return f'{m.group(1)}data:{mime};base64,{data}" data-src="{html.escape(src, quote=True)}{m.group(3)}'

    return re.sub(r'(<img[^>]*?src=")([^"]+)("[^>]*>)', lambda m: repl(m), body)


def link_evidence(body, ev_titles, cited):
    """把正文里的 [E12] 变成可点击上标；跳过 <pre>/<code> 内部。"""
    def sub_text(text):
        def r(m):
            ids = re.findall(r"E\d+", m.group(1))
            parts = []
            for i in ids:
                cited.add(i)
                title = html.escape(ev_titles.get(i, "未在证据台账中找到"), quote=True)
                parts.append(f'<a href="#ev-{i}" title="{title}">{i}</a>')
            return '<sup class="ev">[' + ", ".join(parts) + "]</sup>"
        return EV_PATTERN.sub(r, text)

    pieces = re.split(r"(<pre.*?</pre>|<code>.*?</code>)", body, flags=re.S)
    return "".join(p if i % 2 else sub_text(p) for i, p in enumerate(pieces))


def extract(base, work):
    """从 report.html 还原临时目录下的 report.md 和 figures/。"""
    path = os.path.join(base, "report.html")
    if not os.path.exists(path):
        print(f"找不到：{path}", file=sys.stderr)
        sys.exit(1)
    text = read_text(path)
    m = re.search(r'<script type="text/markdown" id="report-source">(.*?)</script>', text, re.S)
    if not m:
        print("该HTML里没有内嵌的Markdown源码（可能不是本脚本生成的版本）", file=sys.stderr)
        sys.exit(1)
    os.makedirs(work, exist_ok=True)
    md_text = html.unescape(m.group(1))
    with open(os.path.join(work, "report.md"), "w", encoding="utf-8") as f:
        f.write(md_text)
    n = 0
    for mm in re.finditer(r'<img[^>]*?src="data:[^;]+;base64,([^"]+)"[^>]*?data-src="([^"]+)"', text):
        rel = html.unescape(mm.group(2))
        out = os.path.join(work, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as f:
            f.write(base64.b64decode(mm.group(1)))
        n += 1
    print(f"已还原到 {work}：report.md 和 {n} 张图片")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir", help="交付目录（含report.html等；路径含空格需加引号）")
    ap.add_argument("--title", default="行业研究报告")
    ap.add_argument("--cutoff", default="", help="数据截止日，如 2026-09-30")
    ap.add_argument("--work", default="", help="临时目录，默认 ~/.industry_research_work/<目录名>")
    ap.add_argument("--report", default="report.md", help="临时目录下的正文文件名")
    ap.add_argument("--out", default="report.html")
    ap.add_argument("--clean", action="store_true", help="生成成功且无硬性问题时，删除临时目录")
    ap.add_argument("--extract", action="store_true", help="从 report.html 还原临时目录下的 report.md 和 figures/")
    args = ap.parse_args()

    base = args.dir
    work = args.work or default_work(base)
    if args.extract:
        extract(base, work)
        return
    report_path = os.path.join(work, args.report)
    if not os.path.exists(report_path):
        print(f"找不到报告正文：{report_path}", file=sys.stderr)
        sys.exit(1)

    problems = []
    hard = []
    md_text = read_text(report_path)
    raw_md = md_text

    # 1) 保护mermaid围栏
    mermaids = []

    def stash(m):
        mermaids.append(m.group(1).strip("\n"))
        return f"\n\n@@MERMAID{len(mermaids) - 1}@@\n\n"

    md_text = re.sub(r"```mermaid\s*\n(.*?)```", stash, md_text, flags=re.S)

    # 2) Markdown -> HTML
    md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists", "attr_list"],
                           extension_configs={"toc": {"toc_depth": "2-3"}})
    body = md.convert(md_text)
    toc_html = md.toc

    for i, code in enumerate(mermaids):
        body = body.replace(f"<p>@@MERMAID{i}@@</p>", f'<pre class="mermaid">{html.escape(code)}</pre>')

    # 3) 图片内嵌
    body = embed_images(body, work, problems)

    # 4) 证据编号
    ev_df = load_evidence(base, work)
    ev_titles, ev_ids = {}, set()
    if ev_df is not None and "id" in ev_df.columns:
        name_col = next((c for c in ["来源名称", "结论或数据点"] if c in ev_df.columns), None)
        for _, r in ev_df.iterrows():
            i = str(r["id"]).strip()
            ev_ids.add(i)
            label = " | ".join(str(r[c]) for c in ["结论或数据点", "来源名称", "统计期间"] if c in ev_df.columns and str(r[c]))
            ev_titles[i] = label or (str(r[name_col]) if name_col else i)
    else:
        problems.append("未找到证据台账（底稿evidence_log sheet或临时目录的evidence_log.csv）")
    cited = set()
    body = link_evidence(body, ev_titles, cited)
    for i in sorted(cited - ev_ids, key=lambda s: int(s[1:])):
        problems.append(f"正文引用了{i}，但证据台账中没有")

    # 5) 附录：证据表 + 底稿全表
    appendix = ['<h2 id="appendix-evidence">附录A　证据台账</h2>']
    if ev_df is not None:
        appendix.append(f'<p class="small">共{len(ev_df)}条。正文中的 [E编号] 点击后跳转到此表对应行。</p>')
        appendix.append(df_to_html(ev_df))
    appendix.append('<h2 id="appendix-workbook">附录B　数据底稿全表</h2>')
    wb_path = os.path.join(base, "industry_workbook.xlsx")
    sheet_count = 0
    if os.path.exists(wb_path):
        sheets = pd.read_excel(wb_path, sheet_name=None, dtype=str)
        missing = [s for s in EXPECTED_SHEETS if s not in sheets]
        if missing:
            problems.append("底稿缺少sheet：" + "、".join(missing))
        appendix.append('<p class="small">以下为底稿每个sheet的完整内容，与 industry_workbook.xlsx 一致。</p>')
        for name, df in sheets.items():
            if name == "evidence_log":
                continue
            sheet_count += 1
            sid = f"sheet-{sheet_count}"
            appendix.append(f'<details id="{sid}" open><summary>{html.escape(name)}（{len(df)}行 × {len(df.columns)}列）</summary>'
                            f'{df_to_html(df, link_url=False)}</details>')
    else:
        problems.append("未找到 industry_workbook.xlsx，附录B为空")
        appendix.append('<div class="warnbox">未找到 industry_workbook.xlsx</div>')

    # 6) 未被引用的证据
    unused = sorted(ev_ids - cited, key=lambda s: int(s[1:]) if s[1:].isdigit() else 0)
    if unused and ev_ids:
        problems.append(f"证据台账中有{len(unused)}条未在正文引用：{', '.join(unused[:15])}{'…' if len(unused) > 15 else ''}")

    source_escaped = html.escape(raw_md, quote=False)
    today = dt.date.today().isoformat()
    meta = f"研究日期：{today}" + (f"　｜　数据截止：{html.escape(args.cutoff)}" if args.cutoff else "")
    toc_extra = '<ul><li><a href="#appendix-evidence">附录A　证据台账</a></li><li><a href="#appendix-workbook">附录B　数据底稿全表</a></li></ul>'
    page = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(args.title)}</title>
<style>{CSS}</style></head>
<body><div class="layout">
<nav><div>{toc_html}{toc_extra}</div></nav>
<main>
<header class="top"><h1>{html.escape(args.title)}</h1><div class="meta">{meta}</div>
<div class="small">本报告为行业研究参考，不构成个性化投资建议。</div></header>
{body}
{''.join(appendix)}
</main></div>
<script type="text/markdown" id="report-source">{source_escaped}</script>
<script src="{MERMAID_CDN}"></script>
<script>
if (window.mermaid) {{
  mermaid.initialize({{startOnLoad:true, theme: window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'default'}});
}} else {{
  document.querySelectorAll('pre.mermaid').forEach(function(el){{ el.insertAdjacentHTML('beforebegin','<div class="warnbox">图表渲染库未加载（可能离线），以下为图的源代码。</div>'); }});
}}
</script>
</body></html>"""

    out_path = os.path.join(base, args.out)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)

    size_kb = os.path.getsize(out_path) / 1024
    print(f"已生成：{os.path.abspath(out_path)}（{size_kb:.0f} KB）")
    print(f"  Mermaid图 {len(mermaids)} 个｜引用证据 {len(cited)} 条｜底稿sheet {sheet_count + (1 if ev_df is not None else 0)} 个")
    hard = [p for p in problems if p.startswith(("图片缺失", "正文引用了", "未找到证据台账", "未找到 industry_workbook"))]
    soft = [p for p in problems if p not in hard]
    if hard:
        print("需要处理的问题（必须修正）：")
        for p in hard:
            print("  -", p)
    if soft:
        print("提示（建议检查）：")
        for p in soft:
            print("  -", p)
    if args.clean:
        if hard:
            print("存在必须修正的问题，未清理临时目录。")
        elif os.path.isdir(work):
            shutil.rmtree(work)
            print(f"已删除临时目录：{work}（报告源码和图片已内嵌在report.html中，可用 --extract 还原）")


if __name__ == "__main__":
    main()
