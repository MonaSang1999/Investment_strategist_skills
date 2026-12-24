#!/usr/bin/env python3
"""把 ppt_outline.md（固定格式的PPT大纲）转成可编辑的 .pptx 初稿。

目录约定与 build_report_html.py 相同：<目录>/ppt_outline.md 是大纲，图片在临时目录 ~/.industry_research_work/<目录名>/figures/。
如果临时目录已被清理，先还原图片：
  python build_report_html.py <目录> --extract

用法：
  python build_pptx.py "<交付目录>" [--outline ppt_outline.md] [--out report_deck.pptx]   # 路径含空格需加引号
  生成后不再需要临时目录时：rm -r ~/.industry_research_work/<目录名>

大纲格式（每页一个二级标题，字段名固定，详见 assets/ppt_outline_template.md）：
  ## 第3页｜结论句标题
  - 核心结论：一句话
  - 主要内容：
    - 要点1
    - 要点2
  - 图表：figures/xxx.png      （在临时目录下存在则插入图片；否则作为"建议图表"备注显示在页面底部）
  - 来源：E12, E15             （自动从底稿evidence_log sheet或临时目录的evidence_log.csv查来源名称，写在页脚）

第1页按封面处理（标题取"封面："之后的文字，副标题取核心结论）。
这是一份初稿：版式简洁统一，方便你在PowerPoint里再调整。

依赖：pip install python-pptx
"""
import argparse
import csv
import os
import re
import sys

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Inches, Pt
    from PIL import Image
except ImportError:
    print("缺少依赖，请先运行：pip install python-pptx", file=sys.stderr)
    sys.exit(1)

FONT = "Microsoft YaHei"
NAVY = RGBColor(0x14, 0x2B, 0x4D)
ACCENT = RGBColor(0x0B, 0x5C, 0xAD)
LIGHT = RGBColor(0xEA, 0xF2, 0xFB)
GRAY = RGBColor(0x66, 0x66, 0x66)
SLIDE_W, SLIDE_H = Inches(13.333), Inches(7.5)

HEAD_RE = re.compile(r"^##\s*第\s*(\d+)\s*页\s*[｜|]\s*(.+?)\s*$")
FIELD_RE = re.compile(r"^-\s*(核心结论|主要内容|图表|来源)\s*[：:]\s*(.*)$")
SUB_RE = re.compile(r"^\s{1,}[-*]\s+(.*)$")


def parse_outline(text):
    slides, cur, field = [], None, None
    for raw in text.splitlines():
        line = raw.rstrip()
        m = HEAD_RE.match(line)
        if m:
            cur = {"page": int(m.group(1)), "title": m.group(2), "takeaway": "", "bullets": [], "chart": "", "sources": []}
            slides.append(cur)
            field = None
            continue
        if cur is None:
            continue
        f = FIELD_RE.match(line)
        if f:
            field, val = f.group(1), f.group(2).strip()
            if field == "核心结论":
                cur["takeaway"] = val
            elif field == "图表":
                cur["chart"] = val
            elif field == "来源":
                cur["sources"] = re.findall(r"E\d+", val)
            elif field == "主要内容" and val:
                cur["bullets"].append(val)
            continue
        s = SUB_RE.match(line)
        if s and field == "主要内容":
            cur["bullets"].append(s.group(1).strip())
    return slides


def default_work(base):
    """临时目录放在本机 ~/.industry_research_work/<目录名>，不放进iCloud同步的输出目录。"""
    name = os.path.basename(os.path.abspath(base))
    return os.path.join(os.path.expanduser("~"), ".industry_research_work", name)


def load_evidence_names(base, work):
    """优先读底稿里的evidence_log sheet，其次临时目录的evidence_log.csv。"""
    names = {}
    wb = os.path.join(base, "industry_workbook.xlsx")
    if os.path.exists(wb):
        try:
            import pandas as pd
            df = pd.read_excel(wb, sheet_name="evidence_log", dtype=str).fillna("")
            for _, r in df.iterrows():
                names[str(r.get("id", "")).strip()] = str(r.get("来源名称", "")).strip()
            return names
        except Exception:  # noqa: BLE001  没有该sheet或没装pandas，回退到csv
            pass
    path = os.path.join(work, "evidence_log.csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                names[r.get("id", "").strip()] = r.get("来源名称", "").strip()
    return names


def set_font(run, size, bold=False, color=None, italic=False):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = FONT
    rpr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = rpr.makeelement(qn(tag), {})
            rpr.append(el)
        el.set("typeface", FONT)
    if color is not None:
        run.font.color.rgb = color


def add_text(slide, x, y, w, h, text, size, bold=False, color=NAVY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    set_font(p.add_run(), size, bold, color, italic)
    p.runs[0].text = text
    return tb


def build_cover(prs, s):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_W, SLIDE_H)
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()
    title = re.sub(r"^封面[：:]\s*", "", s["title"])
    add_text(slide, Inches(0.9), Inches(2.4), Inches(11.5), Inches(1.6), title, 40, True, RGBColor(255, 255, 255), anchor=MSO_ANCHOR.BOTTOM)
    sub = s["takeaway"] or (s["bullets"][0] if s["bullets"] else "")
    if sub:
        add_text(slide, Inches(0.9), Inches(4.2), Inches(11.5), Inches(1.0), sub, 18, False, RGBColor(0xC9, 0xD8, 0xEE))


def build_content(prs, s, base, ev_names):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    # 标题
    add_text(slide, Inches(0.6), Inches(0.35), Inches(12.1), Inches(1.0), s["title"], 26, True, NAVY, anchor=MSO_ANCHOR.MIDDLE)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.38), Inches(1.2), Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()

    top = Inches(1.6)
    # 核心结论框
    if s["takeaway"]:
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), top, Inches(12.1), Inches(0.85))
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT
        box.line.fill.background()
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.2)
        p = tf.paragraphs[0]
        r1 = p.add_run()
        r1.text = "核心结论　"
        set_font(r1, 14, True, ACCENT)
        r2 = p.add_run()
        r2.text = s["takeaway"]
        set_font(r2, 16, False, NAVY)
        top += Inches(1.05)

    content_h = SLIDE_H - top - Inches(0.8)
    img_path = ""
    note = ""
    if s["chart"]:
        cand = os.path.join(base, s["chart"])
        if re.search(r"\.(png|jpe?g)$", s["chart"], re.I) and os.path.exists(cand):
            img_path = cand
        else:
            note = f"建议图表：{s['chart']}"

    text_w = Inches(6.0) if img_path else Inches(12.1)
    total_chars = sum(len(b) for b in s["bullets"])
    size = 18 if total_chars < 200 else 16 if total_chars < 360 else 14 if total_chars < 560 else 12
    if s["bullets"]:
        tb = slide.shapes.add_textbox(Inches(0.6), top, text_w, content_h)
        tf = tb.text_frame
        tf.word_wrap = True
        for i, b in enumerate(s["bullets"]):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(8)
            r = p.add_run()
            r.text = "• " + b
            set_font(r, size, False, RGBColor(0x22, 0x22, 0x22))

    if img_path:
        with Image.open(img_path) as im:
            iw, ih = im.size
        max_w, max_h = Inches(6.0), content_h
        scale = min(max_w / iw, max_h / ih)
        w, h = int(iw * scale), int(ih * scale)
        slide.shapes.add_picture(img_path, Inches(6.9), top, width=w, height=h)

    if note:
        add_text(slide, Inches(0.6), SLIDE_H - Inches(1.15), Inches(12.1), Inches(0.4), note, 12, False, GRAY, italic=True)

    # 页脚：来源
    if s["sources"]:
        parts = [f"{i}（{ev_names[i]}）" if ev_names.get(i) else i for i in s["sources"]]
        foot = "来源：" + "；".join(parts)
    else:
        foot = ""
    if foot:
        add_text(slide, Inches(0.6), SLIDE_H - Inches(0.7), Inches(11.4), Inches(0.5), foot, 10, False, GRAY)
    add_text(slide, Inches(12.0), SLIDE_H - Inches(0.7), Inches(0.8), Inches(0.5), str(s["page"]), 10, False, GRAY, align=PP_ALIGN.RIGHT)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir")
    ap.add_argument("--outline", default="ppt_outline.md")
    ap.add_argument("--out", default="report_deck.pptx")
    ap.add_argument("--work", default="", help="临时目录，默认 ~/.industry_research_work/<目录名>（用于找图片）")
    args = ap.parse_args()
    work = args.work or default_work(args.dir)

    outline_path = os.path.join(args.dir, args.outline)
    if not os.path.exists(outline_path):
        print(f"找不到大纲文件：{outline_path}", file=sys.stderr)
        sys.exit(1)
    with open(outline_path, encoding="utf-8") as f:
        slides = parse_outline(f.read())
    if not slides:
        print("没有解析到任何页面。每页需要以 '## 第N页｜标题' 开头，格式见 assets/ppt_outline_template.md", file=sys.stderr)
        sys.exit(1)

    ev_names = load_evidence_names(args.dir, work)
    prs = Presentation()
    prs.slide_width, prs.slide_height = SLIDE_W, SLIDE_H
    for s in slides:
        if s["page"] == 1:
            build_cover(prs, s)
        else:
            build_content(prs, s, work, ev_names)

    out = os.path.join(args.dir, args.out)
    prs.save(out)
    no_chart = [s["page"] for s in slides if s["page"] != 1 and not (s["chart"] and re.search(r"\.(png|jpe?g)$", s["chart"], re.I)
                                                                    and os.path.exists(os.path.join(work, s["chart"])))]
    print(f"已生成：{os.path.abspath(out)}（{len(slides)}页）")
    if no_chart:
        print(f"以下页面没有插入图片（图表字段为空、不是图片文件或文件不存在）：{no_chart}")


if __name__ == "__main__":
    main()
