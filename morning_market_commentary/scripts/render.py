"""Fill the fixed template. The layout never changes; only content does.

python render.py content.json --data data.json --out morning-commentary-YYYY-MM-DD.html

content.json = {"date": "YYYY-MM-DD", "slots": {slot_id: value}}. T = [english, chinese].
h2 h3 p take alert : T
kpis   : [[en, zh, value_text, change_number_or_null, unit, note], ...]
table  : [[cell, ...], ...]  first row is the header; cell = text or T
two    : [{"title": T, "rows": table}, {"title": T, "rows": table}]
card   : {"title": T, "rows": table}
chain  : [[en, zh, "y"|"p"|"n", detail_en, detail_zh], ...]
figure : {"title": T, "source": text, plus by chart kind:
          bars : "rows": [[en, zh, number]], "unit": "%"
          pairs: "rows": [[en, zh, a, b]], "a": T, "b": T, "unit": "%"
          line : "labels": [..], "series": [[en, zh, [numbers]]], "dec": 2}
Slot eq-sw is filled from data.json. Any other slot without data: {"gap": T}.
"""
import argparse, collections, html, json, pathlib, sys
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parent.parent
SW_EN = dict(zip(
    "农林牧渔 基础化工 钢铁 有色金属 电子 家用电器 食品饮料 纺织服饰 轻工制造 医药生物 公用事业 交通运输 房地产 商贸零售 社会服务 综合 建筑材料 建筑装饰 电力设备 国防军工 计算机 传媒 通信 银行 非银金融 汽车 机械设备 煤炭 石油石化 环保 美容护理".split(),
    ["Agriculture","Basic chemicals","Steel","Non-ferrous metals","Electronics","Home appliances","Food & beverage","Textiles & apparel",
     "Light manufacturing","Pharma & biotech","Utilities","Transport","Real estate","Retail","Consumer services","Conglomerates",
     "Building materials","Construction","Power equipment","Defence","Computers","Media","Telecom","Banks","Non-bank financials",
     "Autos","Machinery","Coal","Oil & petrochemicals","Environmental","Beauty care"]))

def E(x): return html.escape(str(x)).replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")
def L(e, z=None): return f'<span class="en">{E(e)}</span><span class="zh">{E(e if z is None else z)}</span>'
def C(c): return L(*c) if isinstance(c, list) else E(c)
def cl(v): return "up" if v > 0 else "down" if v < 0 else ""

def table(rows):
    out = ""
    for i, r in enumerate(rows):
        tag = "th" if i == 0 else "td"
        out += "<tr>" + "".join(f"<{tag}>{C(c)}</{tag}>" for c in r) + "</tr>"
    return f"<table>{out}</table>"

def bars(rows, unit):
    m = max(abs(r[2]) for r in rows) or 1
    return "".join(
        f'<div class="row"><span>{L(e, z)}</span><span class="track"><i class="{cl(v)}" '
        f'style="{"right" if v < 0 else "left"}:50%;width:{abs(v)/m*50:.1f}%"></i></span>'
        f'<span class="{cl(v)}">{v:+g}{unit}</span></div>' for e, z, v in rows)

def pairs(f):
    m = max(max(r[2], r[3]) for r in f["rows"]) or 1
    u = f.get("unit", "%")
    bar = lambda v, c: f'<div class="hb"><i class="{c}" style="width:{max(v, 0)/m*80:.1f}%"></i>{v}{u}</div>'
    key = f'<div class="key"><i class="s1"></i>{L(*f["a"])}<i class="s2"></i>{L(*f["b"])}</div>'
    return key + "".join(f'<div class="pair"><span>{L(e, z)}</span><div>{bar(a, "s1")}{bar(b, "s2")}</div></div>'
                         for e, z, a, b in f["rows"])

def line(f):
    labels, series, dec = f["labels"], f["series"], f.get("dec", 2)
    vals = [v for s in series for v in s[2]]
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * .12 or 1
    lo, hi = lo - pad, hi + pad
    X = lambda i: 50 + i * 530 / max(len(labels) - 1, 1)
    Y = lambda v: 170 - (v - lo) / (hi - lo) * 150
    s = '<svg viewBox="0 0 600 205" role="img">'
    for k in range(4):
        v = lo + (hi - lo) * k / 3
        s += f'<line class="grid" x1="45" x2="590" y1="{Y(v):.0f}" y2="{Y(v):.0f}"/><text x="0" y="{Y(v)+4:.0f}">{v:.{dec}f}</text>'
    s += "".join(f'<text x="{X(i):.0f}" y="198" text-anchor="middle">{E(l)}</text>' for i, l in enumerate(labels))
    for n, (_, _, ys) in enumerate(series):
        pts = " ".join(f"{X(i):.0f},{Y(v):.1f}" for i, v in enumerate(ys))
        s += f'<polyline class="l{n+1}" points="{pts}"/>'
    keys = "".join(f'<i class="s{n+1}"></i>{L(e, z)}' for n, (e, z, _) in enumerate(series))
    return s + f'</svg><div class="key">{keys}</div>'

def curve(f):
    lab, now, old = f["labels"], f["now"], f["old"]
    lo, hi = min(now + old), max(now + old)
    pad = (hi - lo) * .12 or .2
    lo, hi = lo - pad, hi + pad
    chg = [round((a - b) * 100) for a, b in zip(now, old)]
    k = 60 / (max(map(abs, chg)) or 1)
    X = lambda i: 55 + i * 540 / max(len(lab) - 1, 1)
    Y = lambda v: 170 - (v - lo) / (hi - lo) * 150
    s = '<svg viewBox="0 0 620 350" role="img">'
    for n in range(4):
        v = lo + (hi - lo) * n / 3
        s += f'<line class="grid" x1="45" x2="605" y1="{Y(v):.0f}" y2="{Y(v):.0f}"/><text x="0" y="{Y(v)+4:.0f}">{v:.2f}%</text>'
    for cls, ys in (("l1", now), ("l2", old)):
        s += f'<polyline class="{cls}" points="' + " ".join(f"{X(i):.0f},{Y(v):.1f}" for i, v in enumerate(ys)) + '"/>'
    s += '<text x="0" y="262">bp</text><line class="grid" x1="45" x2="605" y1="258" y2="258"/>'
    for i, (m, b) in enumerate(zip(lab, chg)):
        h = abs(b) * k
        y = 258 - h if b >= 0 else 258
        s += (f'<rect x="{X(i)-11:.0f}" y="{y:.0f}" width="22" height="{h:.0f}" style="fill:var(--b)"/>'
              f'<text x="{X(i):.0f}" y="{y-4 if b >= 0 else y+h+12:.0f}" text-anchor="middle">{b:+d}</text>'
              f'<text x="{X(i):.0f}" y="342" text-anchor="middle">{E(m)}</text>')
    return s + f'</svg><div class="key"><i class="s1"></i>{E(f["d_now"])}<i class="s2"></i>{E(f["d_old"])}</div>'

def figure(kind, v):
    body = bars(v["rows"], v.get("unit", "%")) if kind == "bars" else pairs(v) if kind == "pairs" else curve(v) if kind == "curve" else line(v)
    return f'<h3>{L(*v["title"])}</h3>{body}<figcaption>{E(v["source"])}</figcaption>'

def gap(t): return f'<p><em>{L(*t)}</em></p>'

def shenwan(data):
    rows = data.get("china", {}).get("sw") or []
    if not rows:
        return f'<h3>{L("Shenwan level-1 industries", "申万一级行业涨跌")}</h3>' + gap(["Data not retrieved", "数据未获取"])
    date = collections.Counter(r["date"] for r in rows).most_common(1)[0][0]
    rows = [r for r in rows if r["date"] == date]
    out = ""
    for key, en, zh in (("chg_1d", "1 day", "单日"), ("chg_5d", "5 days", "近5日")):
        ranked = sorted(rows, key=lambda r: -r[key])
        chart = bars([(SW_EN.get(r["name"], r["name"]), r["name"], round(r[key], 2)) for r in ranked], "%")
        title = L(f"Shenwan level-1 industries, {en}", f"申万一级行业涨跌（{zh}）")
        out += f"<h3>{title}</h3>{chart}" if key == "chg_1d" else f"<details><summary>{title}</summary>{chart}</details>"
    return out + f'<figcaption>AKShare / SWS Research, {E(date)}, {len(rows)}/31</figcaption>'

def render(kind, chart, v, data):
    if chart == "sw": return shenwan(data)
    if isinstance(v, dict) and "gap" in v: return gap(v["gap"])
    if kind in ("h2", "h3", "p"): return L(*v)
    if kind == "take": return L(*v)
    if kind == "alert": return f"<p>{L(*v)}</p>"
    if kind == "kpis":
        return "".join(
            f'<div class="kpi"><small>{L(e, z)}</small><b>{E(val)}</b>'
            + (f'<span class="{cl(c)}">{c:+g}{E(u)}</span>' if c is not None else "")
            + f"<em>{E(note)}</em></div>" for e, z, val, c, u, note in v)
    if kind == "table": return table(v)
    if kind == "two": return "".join(f'<div><h3>{L(*t["title"])}</h3>{table(t["rows"])}</div>' for t in v)
    if kind == "card": return f'<summary><b>{L(*v["title"])}</b></summary>{table(v["rows"])}'
    if kind == "chain":
        st = {"y": ("Confirmed", "已验证", "ok"), "p": ("Partial", "部分", "mid"), "n": ("Not yet", "未发生", "no")}
        return "".join(f'<div class="link {st[s][2]}"><b>{L(e, z)}</b><small>{L(de, dz)}</small><em>{L(*st[s][:2])}</em></div>'
                       for e, z, s, de, dz in v)
    if kind == "figure": return figure(chart, v)
    raise ValueError(kind)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("content", nargs="?")
    ap.add_argument("--data", default="data.json")
    ap.add_argument("--out")
    a = ap.parse_args()
    page = BeautifulSoup((ROOT / "assets/template.html").read_text(encoding="utf-8"), "html.parser")
    slots = page.select("[data-slot]")
    if not a.content or not a.out: ap.error("content.json and --out are required")
    content = json.loads(pathlib.Path(a.content).read_text(encoding="utf-8"))
    data = json.loads(pathlib.Path(a.data).read_text(encoding="utf-8")) if pathlib.Path(a.data).exists() else {}
    given = content["slots"]
    need = {el["data-slot"] for el in slots if el.get("data-chart") != "sw"}
    if need - given.keys() or given.keys() - need:
        sys.exit(f"Missing slots: {sorted(need - given.keys())}\nUnknown slots: {sorted(given.keys() - need)}")
    for el in slots:
        try:
            out = render(el["data-type"], el.get("data-chart"), given.get(el["data-slot"]), data)
        except Exception as e:
            sys.exit(f"Bad content in slot {el['data-slot']}: {type(e).__name__}: {e}")
        el.append(BeautifulSoup(out, "html.parser"))
    y, m, d = content["date"].split("-")
    page.h1.append(BeautifulSoup(L(f"China Morning Commentary, {content['date']}", f"中国市场晨报 {y}年{int(m)}月{int(d)}日"), "html.parser"))
    pathlib.Path(a.out).write_text(str(page), encoding="utf-8")
    print("written", a.out)

if __name__ == "__main__":
    main()
