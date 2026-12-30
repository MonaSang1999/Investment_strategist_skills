"""Merge facts.json (numbers) with notes.txt (words) and render the fixed template.
python build.py --work DIR [--outdir DIR]
The note format is in references/notes-format.md. All problems are reported together.
"""
import argparse, json, pathlib, subprocess, sys
from notes import parse
from render import SW_EN

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICLOUD = pathlib.Path.home() / "Library/Mobile Documents/com~apple~CloudDocs/MarketCommentary"
problems, gaps = [], []
F, N, Q = {}, {}, {}

def note(k):
    if k not in N: problems.append(f"notes.txt is missing '{k}'"); return ["Not available", "暂缺"]
    return N[k]

def rows_of(k, ncol, labels=None):
    """Model-written rows; with labels, code supplies the first column."""
    r = note(k)
    if labels:
        if not isinstance(r, list) or len(r) != len(labels):
            problems.append(f"'{k}' needs {len(labels)} rows, in order: {[l[0] for l in labels]}"); return []
        r = [[l] + list(x) for l, x in zip(labels, r)]
    good = [x for x in r if isinstance(x, list) and len(x) == ncol]
    if not good or len(good) != len(r):
        problems.append(f"'{k}': missing or has bad rows ({len(good)} usable)")
    return good

# ---------- numbers: a sourced quote in notes.json overrides the fetched series ----------
def get(k):
    """(value, previous, date, source) or None"""
    if k in Q:
        q = Q[k]
        if len(q) != 4 or not q[2] or not q[3]: problems.append(f"quote '{k}' must be [value, previous|null, date, source]"); return None
        return tuple(q)
    for group, src in (("series", "AKShare"), ("fred", "FRED"), ("monthly", "AKShare")):
        r = F[group].get(k)
        if r: return r[0][1], r[1][1] if len(r) > 1 else None, r[0][0], src
    return None

def miss(label): 
    if label not in gaps: gaps.append(label)

def card(en, zh, k, fmt="{:,.2f}", mode="pct"):
    g = get(k)
    if not g: miss(en); return [en, zh, "n/a", None, "", "not retrieved"]
    v, p, d, s = g
    c, u = None, ""
    if p is not None:
        c, u = ((v / p - 1) * 100, "%") if mode == "pct" else ((v - p) * 100, "bp") if mode == "bp" else (v - p, "pp")
        c = round(c, 2)
    return [en, zh, fmt.format(v), c, u, f"{d} · {s}"]

def yoy(k):
    r = F["fred"].get(k)
    if not r: return None
    hist = {d[:7]: v for d, v in r}
    out = []
    for d, v in r[:2]:
        base = hist.get(f"{int(d[:4]) - 1}{d[4:7]}")
        out.append(round((v / base - 1) * 100, 1) if base else None)
    return (out[0], out[1], r[0][0][:7], "FRED") if out and out[0] is not None else None

def fig(title_en, title_zh, source, **kw):
    if not (kw.get("rows") or kw.get("series")):
        miss(title_en); return {"gap": [f"{title_en}: data not retrieved", f"{title_zh}：数据未获取"]}
    return {"title": [title_en, title_zh], "source": source, **kw}

def moves(spec, title_en, title_zh):
    rows, dates, srcs = [], set(), set()
    for k, en, zh in spec:
        g = get(k)
        if g and g[1]:
            rows.append([en, zh, round((g[0] / g[1] - 1) * 100, 2)]); dates.add(g[2]); srcs.add(g[3])
        else: miss(en)
    rows.sort(key=lambda r: -r[2])
    return fig(title_en, title_zh, f"{', '.join(sorted(srcs))}; {min(dates, default='')} to {max(dates, default='')}", rows=rows, unit="%")

def custom(k, title_en, title_zh, unit="%"):
    c = N.get(k) or {}
    return fig(title_en, title_zh, c.get("source", ""), rows=c.get("rows", []), unit=unit)

def history(k, n=6):
    r = (F["series"].get(k) or F["monthly"].get(k) or [])[:n][::-1]
    return [d[5:] for d, _ in r], [v for _, v in r]

def table(head, rows): return [head] + rows
def T(en, zh): return [en, zh]
def labels(s): return [x.split("|") for x in s.split(";")]

TAKE = labels("Macro|宏观;Equities|股票;Rates/credit|利率信用;FX|外汇;Commodities|商品;China|中国")
QUESTIONS = labels("Global growth?|全球增长？;Inflation?|通胀？;Central banks repricing?|央行重定价？;Liquidity?|流动性？;US and China cycles?|中美周期？")
CCY = labels("EUR|欧元;JPY|日元;GBP|英镑;CNY|人民币")
FXTEST = labels("Rate differential|利率差;Relative growth|相对增长;Inflation gap|通胀差;Flows and balance|资金与收支;Sentiment and policy|情绪与政策")
THEMES = labels("Global growth|全球增长;Inflation|通胀;China credit|中国信贷;Risk appetite|风险偏好")
CHAINS = [("US inflation to global assets", "美国通胀→全球资产", "Inflation|通胀;Fed reprices|美联储重定价;Real yields|实际利率;Dollar|美元;Gold / Asia equities|黄金/亚洲股市"),
          ("China demand to commodities", "中国需求→商品", "Weak credit demand|信贷需求弱;Weak activity|经济活动弱;Metals demand|金属需求;Cyclicals|周期股"),
          ("US fiscal supply", "美国财政供给", "Issuance|发行;Term premium|期限溢价;Financing cost|融资成本"),
          ("Geopolitics to energy", "地缘政治→能源", "Shock|冲击;Oil|油价;Inflation view|通胀预期;Central banks|央行"),
          ("Risk appetite", "风险偏好", "Volatility|波动率;Equities|股票;Credit|信用;FX carry|外汇套息")]
SCEN = labels("Bull|乐观;Base|基准;Bear|悲观")
CAP = labels("ECM|股权融资;2027 outlook / pipeline|项目储备;DCM|债券融资;M&A / SOE|并购/国企;Sectors|行业")
ASSETS = labels("UST 10Y|美债10年;CGB 10Y|中债10年;USD/CNY|美元/人民币;Gold|黄金;Oil|原油;A-share equities|A股")

def slots(slow):
    s = {}
    for k in ("sum", "macro", "eq", "fi", "fx", "cmd", "cross", "cap", "risk"):
        s[f"{k}-0"] = note(f"{k}.title")
    s.update({"sum-1": note("sum.bottom_line"), "sum-2": note("sum.priority"), "sum-3": note("sum.narrative_change"),
              "sum-4": note("sum.confirm_diverge"),
              "sum-7": T("Developments ranked", "要闻排序"),
              "sum-8": table([T("Development", "事件"), T("Why it matters", "为何重要"), T("Market impact", "市场影响"), T("Priority", "优先级")], rows_of("sum.developments", 4)),
              "sum-10": T("For the CIO to decide", "请CIO定夺"), "sum-11": note("sum.decisions")})

    # ---- helpers for the table layout
    def val(k, fmt, i=0):
        g = get(k)
        return fmt.format(g[i]) if g and g[i] is not None else "–"
    def chg(k, n):
        r = F["series"].get(k) or []
        return f"{(r[0][1] / r[n][1] - 1) * 100:+.2f}%" if len(r) > n else "–"
    def free(k, ncol):
        return rows_of(k, ncol)

    # macro: one table
    for k, g in (("us_core_pce", yoy("PCEPILFE")), ("us_cpi", yoy("CPIAUCSL"))):
        if g and k not in Q: Q[k] = list(g)
    rows = []
    for en, zh, k, f in (("US core PCE y/y", "美国核心PCE同比", "us_core_pce", "{:.1f}%"), ("US CPI y/y", "美国CPI同比", "us_cpi", "{:.1f}%"),
                         ("US unemployment", "美国失业率", "UNRATE", "{:.1f}%"), ("China CPI y/y", "中国CPI同比", "cn_cpi", "{:.1f}%"),
                         ("China PPI y/y", "中国PPI同比", "cn_ppi", "{:.1f}%"), ("China mfg PMI", "中国制造业PMI", "cn_pmi", "{:.1f}")):
        g = get(k)
        if not g: miss(en)
        rows.append([T(en, zh), val(k, f), val(k, f, 1), g[2][:7] if g else "–"])
    act = N.get("macro.activity") or {}
    if not act.get("rows"): miss("China activity")
    rows += [[T(e, c), f"{y:g}%", f"{x:g}%", act.get("source", "")[:40]] for e, c, x, y in act.get("rows", [])]
    s["macro-1"] = table([T("Indicator", "指标"), T("Latest", "最新"), T("Previous", "前值"), T("Period / source", "期间/来源")], rows)
    fp = slow.get("fed_projections", {})
    s["macro-2"] = T("Fed projections, medians", "美联储预测中值")
    s["macro-3"] = table([T("Measure", "项目"), fp.get("latest_label") or T("Latest", "最新"), fp.get("prior_label") or T("Prior", "前次")],
                         [[T(e, c), f"{y}%", f"{x}%"] for e, c, x, y in fp.get("rows", [])])
    s["macro-4"] = T("Europe, Japan and daily questions", "欧洲、日本与每日问题")
    s["macro-5"] = table([T("Question", "问题"), T("Answer", "回答")], rows_of("macro.answers", 2, QUESTIONS))

    # equities
    s["eq-1"] = note("eq.take")
    s["eq-2"] = T("1. Performance and style", "一、指数表现与风格")
    idx = (("Shanghai Composite", "上证指数", "sse"), ("Shenzhen Component", "深证成指", "szse"), ("CSI 300", "沪深300", "csi300"), ("SSE 50", "上证50", "sse50"),
           ("CSI 500", "中证500", "csi500"), ("CSI 1000", "中证1000", "csi1000"), ("ChiNext", "创业板指", "chinext"), ("STAR 50", "科创50", "star50"),
           ("Hang Seng", "恒生指数", "hsi"), ("HS Tech", "恒生科技", "hstech"), ("S&P 500", "标普500", "spx"), ("Nikkei 225", "日经225", "nikkei"))
    rows = []
    for en, zh, k in idx:
        r = F["series"].get(k)
        if not r: miss(en)
        rows.append([T(en, zh), chg(k, 1), chg(k, 5), r[0][0][5:] if r else "–"])
    s["eq-3"] = table([T("Index", "指数"), T("1 day", "单日"), T("5 sessions", "近5日"), T("Date", "日期")], rows)
    s["eq-4"] = T("2. A-share sentiment, breadth and leverage", "二、A股情绪、广度与杠杆")
    head = [T("Gauge", "指标"), T("Latest", "最新"), T("Compared with", "对比"), T("Read", "解读")]
    s["eq-5"] = table(head, rows_of("eq.a_sentiment", 4, labels("Market turnover|全市场成交额;Stocks up / down|涨跌家数;Margin balance|两融余额")))
    s["eq-6"] = T("3. Sector rotation (Shenwan)", "三、板块轮动（申万）")
    sw = sorted(F["china"]["sw"], key=lambda r: -r["chg_1d"])
    if not sw: miss("Shenwan sectors")
    pick = sw[:5] + sw[-5:] if len(sw) >= 10 else sw
    s["eq-7"] = table([T("Sector: top and bottom five", "行业：当日前后五"), T("1 day", "单日"), T("5 days", "近5日")],
                      [[T(SW_EN.get(r["name"], r["name"]), r["name"]), f"{r['chg_1d']:+.2f}%", f"{r['chg_5d']:+.2f}%"] for r in pick])
    s["eq-8"] = T("4. ETF money flows by type and theme", "四、ETF资金流（按类型与主题）")
    s["eq-9"] = table([T("ETF group", "ETF类别"), T("Net flow", "净流入"), T("Period", "期间")], free("eq.etf_flows", 3))
    s["eq-10"] = note("eq.southbound")
    s["eq-11"] = T("5. US and global, for context", "五、美股与全球参照")
    us = [[T("VIX", "VIX"), val("VIXCLS", "{:.2f}"), val("VIXCLS", "{:.2f}", 1), T("US volatility", "美股波动率")]]
    us += rows_of("eq.us_sentiment", 4, labels("CNN Fear and Greed|CNN恐惧贪婪;AAII bulls / bears|AAII看多/看空"))
    sec_rows = (N.get("eq.us_sectors") or {}).get("rows", [])
    if sec_rows:
        best, worst = max(sec_rows, key=lambda r: r[2]), min(sec_rows, key=lambda r: r[2])
        us.append([T("US sectors", "美股行业"), T(f"Best: {best[0]} {best[2]:+.2f}%", f"最强：{best[1]} {best[2]:+.2f}%"),
                   T(f"Worst: {worst[0]} {worst[2]:+.2f}%", f"最弱：{worst[1]} {worst[2]:+.2f}%"), T("Rotation", "轮动")])
    else: miss("US sectors")
    s["eq-12"] = table(head, us)
    s["eq-13"] = T("What would change the view", "观点改变条件")
    s["eq-14"] = note("eq.change")
    s["eq-15"] = note("eq.sources")

    # fixed income: one module
    mats = [("3M", "DGS3MO"), ("6M", "DGS6MO"), ("1Y", "DGS1"), ("2Y", "DGS2"), ("3Y", "DGS3"), ("5Y", "DGS5"), ("7Y", "DGS7"), ("10Y", "DGS10"), ("20Y", "DGS20"), ("30Y", "DGS30")]
    have = [(l, F["fred"][k]) for l, k in mats if len(F["fred"].get(k, [])) > 5]
    s["fi-1"] = note("fi.take")
    s["fi-2"] = T("US Treasury curve and 5-session change", "美债收益率曲线与五日变动")
    if have:
        s["fi-3"] = {"title": T("Yield (%) and change (bp)", "收益率（%）与变动（bp）"), "source": "FRED", "labels": [l for l, _ in have],
                     "now": [r[0][1] for _, r in have], "old": [r[5][1] for _, r in have], "d_now": have[0][1][0][0], "d_old": have[0][1][5][0]}
    else:
        miss("US Treasury curve"); s["fi-3"] = {"gap": ["US curve not retrieved", "美债曲线未获取"]}
    s["fi-4"] = T("United States", "美国")
    s["fi-5"] = table([T("Measure", "项目"), T("Level", "水平")], [
        [T("2Y / 10Y / 30Y", "2年/10年/30年"), " / ".join(val(k, "{:.2f}%") for k in ("DGS2", "DGS10", "DGS30"))],
        [T("10Y real yield / breakeven", "10年实际利率/通胀补偿"), val("DFII10", "{:.2f}%") + " / " + val("T10YIE", "{:.2f}%")],
        [T("IG / HY spread", "投资级/高收益利差"), val("BAMLC0A0CM", "{:.2f}%") + " / " + val("BAMLH0A0HYM2", "{:.2f}%")]])
    s["fi-6"] = T("China", "中国")
    cn = [[T("CGB 10Y / 30Y", "中债10年/30年"), val("cgb10", "{:.3f}%") + " / " + val("cgb30", "{:.3f}%")],
          [T("LPR 1Y / 5Y+", "LPR 1年/5年以上"), val("lpr1y", "{:.2f}%") + " / " + val("lpr5y", "{:.2f}%")]]
    cr = N.get("ficn.credit_curve") or {}
    for en, zh, ys in cr.get("series", []):
        cn.append([T(en, zh), ", ".join(f"{l} {v:.2f}%" for l, v in zip(cr.get("labels", []), ys))])
    u, c10 = get("DGS10"), get("cgb10")
    if u and c10: cn.append([T("China minus US 10Y", "中美10年利差"), f"{(c10[0] - u[0]) * 100:+.0f}bp"])
    s["fi-7"] = table([T("Measure", "项目"), T("Level", "水平")], cn)
    s["fi-8"] = T("FRED, AKShare; credit curve: " + (cr.get("source") or "not retrieved"), "FRED、AKShare；信用曲线：" + (cr.get("source") or "未获取"))

    # FX
    s["fx-1"] = [card("DXY", "美元指数", "dxy"), card("EUR/USD", "欧元/美元", "eurusd", "{:.4f}"), card("USD/JPY", "美元/日元", "usdjpy"), card("GBP/USD", "英镑/美元", "gbpusd", "{:.4f}"),
                 card("AUD/USD", "澳元/美元", "audusd", "{:.4f}"), card("USD/KRW", "美元/韩元", "usdkrw"), card("USD/CNY fix", "人民币中间价", "usdcny_fix", "{:.4f}")]
    pr = slow.get("policy_rates", {})
    s["fx-2"] = fig("Policy rates", "主要央行政策利率", f"{pr.get('source', '')} {pr.get('as_of', '')}", rows=pr.get("rows", []), unit="%")
    s["fx-3"] = table([T("Currency", "货币"), T("Driver", "驱动"), T("Signal to watch", "关注信号")], rows_of("fx.currencies", 3, CCY))
    s["fx-4"] = T("USD/CNY: five-part test", "美元/人民币：五维检验")
    s["fx-5"] = table([T("Factor", "因素"), T("Pushes CNY", "方向"), T("Evidence", "证据")], rows_of("fx.cny_test", 3, FXTEST))

    # commodities
    s["cmd-1"] = [card("Brent", "布伦特原油", "brent", "${:,.2f}"), card("WTI", "WTI原油", "wti", "${:,.2f}"), card("Gold", "黄金", "gold", "${:,.0f}"),
                  card("Silver", "白银", "silver", "${:,.2f}"), card("Copper", "铜", "copper", "{:,.2f}")]
    s["cmd-2"] = note("cmd.text")

    # cross-asset
    s["cross-1"] = note("cross.regime")
    s["cross-2"] = table([T("Theme", "主题"), T("Evidence for", "支持数据"), T("Evidence against", "反对数据"), T("Read", "解读")], rows_of("cross.scorecard", 4, THEMES))
    chains = note("cross.chains")
    for i, (en, zh, links) in enumerate(CHAINS):
        links = labels(links)
        r = chains[i] if isinstance(chains, list) and len(chains) == 5 else []
        if len(r) != len(links) or any(len(x) != 3 or x[0] not in "ypn" for x in r):
            problems.append(f"'cross.chains' chain {i + 1} needs {len(links)} links of [y|p|n, en, zh]"); r = []
        s[f"cross-{4 + 2 * i}"] = T(f"Chain {i + 1}: {en}", f"传导链{i + 1}：{zh}")
        s[f"cross-{5 + 2 * i}"] = [[a, b, *x] for (a, b), x in zip(links, r)]
    s["cross-14"] = T("Scenarios, next month (judgmental)", "未来一个月情景（主观判断）")
    s["cross-15"] = table([T("Case", "情景"), T("Trigger", "触发"), T("Assets", "资产走向")], rows_of("cross.scenarios", 3, SCEN))
    s["cross-16"] = note("cross.take")

    ipo = N.get("cap.ipo") or {}
    s["cap-1"] = fig("HK IPO fundraising (HK$bn)", "港股IPO募资（十亿港元）", ipo.get("source", ""), rows=ipo.get("rows", []), a=ipo.get("a"), b=ipo.get("b"), unit="")
    s["cap-2"] = table([T("Area", "领域"), T("Update", "动态"), T("So what", "含义")], rows_of("cap.rows", 3, CAP))
    s["views-0"] = T("Views tied to the evidence", "有据可依的观点")
    s["views-1"] = table([T("Asset", "资产"), T("View", "观点"), T("Horizon / conviction", "期限/信心"), T("Because", "理由"), T("Wrong if", "失效条件")], rows_of("views.rows", 5, ASSETS))
    s["risk-1"] = table([T("Date", "时间"), T("Event", "事件"), T("Region", "地区"), T("Why it matters", "为何重要"), T("Priority", "优先级")], rows_of("risk.calendar", 5))
    s["risk-2"] = note("risk.watch")
    s["src-0"] = T("Sources and data gaps", "来源与数据缺口")
    src = note("sources")
    s["src-1"] = [f"{src[0]} Not investment advice.", f"{src[1]} 本文不构成投资建议。"]
    extra = note("gaps")
    listed = ", ".join(gaps) or "none"
    s["src-2"] = [f"{extra[0]} Numbers not retrieved: {listed}.", f"{extra[1]} 未获取的数据：{listed}。"]
    return s

def main():
    global F, N, Q
    ap = argparse.ArgumentParser(); ap.add_argument("--work", default="work"); ap.add_argument("--outdir")
    ap.add_argument("--force", action="store_true", help="build anyway; broken blocks are left blank")
    a = ap.parse_args()
    work = pathlib.Path(a.work)
    load = lambda p: json.loads(p.read_text(encoding="utf-8"))
    try:
        F, slow = load(work / "facts.json"), load(ROOT / "references/slow.json")
        N, bad = parse((work / "notes.txt").read_text(encoding="utf-8-sig"))
        problems.extend(bad)
    except (OSError, ValueError) as e:
        sys.exit(f"Cannot read input: {e}")
    Q = dict(N.get("quotes", {}))
    s = slots(slow)
    if "<en>" in json.dumps(N): problems.append("template placeholders <en> are still in notes.txt")
    if "TODO" in json.dumps(N): problems.append("notes.txt still contains TODO")
    if problems:
        report = "- " + "\n- ".join(dict.fromkeys(problems))
        if not a.force: sys.exit("Fix these lines, then run once more with --force:\n" + report)
        print("Built with these problems left blank:\n" + report)
    date = F["retrieved"][:10]
    content = work / "content.json"
    content.write_text(json.dumps({"date": date, "slots": s}, ensure_ascii=False), encoding="utf-8")
    outdir = pathlib.Path(a.outdir) if a.outdir else ICLOUD if ICLOUD.exists() else work / "out"
    outdir.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, str(ROOT / "scripts/render.py"), str(content), "--data", str(work / "facts.json"),
                        "--out", str(outdir / f"morning-commentary-{date}.html")])
    if r.returncode == 0: print(f"{len(gaps)} numeric gaps: {', '.join(gaps) or 'none'}")
    sys.exit(r.returncode)

if __name__ == "__main__":
    main()
