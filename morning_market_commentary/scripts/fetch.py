"""Parallel fetch with a hard deadline. Writes facts.json and prints a compact brief.
python fetch.py --work DIR [--deadline 75] [--refresh]
"""
import argparse, datetime as dt, json, multiprocessing as mp, os, pathlib, re, time

BJ = dt.timezone(dt.timedelta(hours=8))
FRED = ("DGS3MO DGS6MO DGS1 DGS2 DGS3 DGS5 DGS7 DGS10 DGS20 DGS30 DFII10 T10YIE DFEDTARU VIXCLS "
        "BAMLC0A0CM BAMLH0A0HYM2 CPIAUCSL PCEPILFE UNRATE PAYEMS").split()
CN = {"sse": "sh000001", "csi300": "sh000300", "sse50": "sh000016", "csi500": "sh000905", "csi1000": "sh000852",
      "szse": "sz399001", "chinext": "sz399006", "star50": "sh000688", "bse50": "bj899050"}
HK = {"hsi": "HSI", "hstech": "HSTECH", "hscei": "HSCEI"}
US = {"spx": ".INX", "nasdaq": ".IXIC", "dow": ".DJI"}
GLOBAL = {"nikkei": "日经225指数", "kospi": "首尔综合指数", "taiex": "中国台湾加权指数", "dax": "德国DAX 30种股价指数",
          "cac": "法CAC40指数", "sx5e": "欧洲Stoxx50指数"}
FUT = {"gold": "GC", "silver": "SI", "brent": "OIL", "wti": "CL", "copper": "HG"}
SW = dict(zip(("801010 801030 801040 801050 801080 801110 801120 801130 801140 801150 801160 801170 801180 801200 "
               "801210 801230 801710 801720 801730 801740 801750 801760 801770 801780 801790 801880 801890 801950 "
               "801960 801970 801980").split(),
              ("农林牧渔 基础化工 钢铁 有色金属 电子 家用电器 食品饮料 纺织服饰 轻工制造 医药生物 公用事业 交通运输 房地产 商贸零售 社会服务 综合 "
               "建筑材料 建筑装饰 电力设备 国防军工 计算机 传媒 通信 银行 非银金融 汽车 机械设备 煤炭 石油石化 环保 美容护理").split()))

def key():
    f = pathlib.Path.home() / ".fred_api_key"
    return os.getenv("FRED_API_KEY") or (f.read_text().strip() if f.exists() else "")

def closes(df, date="date", col="close", n=8):
    """Newest first: [[date, value], ...]"""
    df = df[[date, col]].dropna().sort_values(date).tail(n)
    return [[str(d)[:10], float(v)] for d, v in df.values.tolist()][::-1]

def monthly(df, col, n=4):
    rows = []
    for m, v in df[["月份", col]].dropna().values.tolist():
        y, mo = re.findall(r"\d+", str(m))[:2]
        rows.append([f"{y}-{int(mo):02d}", float(v)])
    return sorted(rows, reverse=True)[:n]

def call(ak, *names, **kw):
    """AKShare renames functions between versions: use whichever name this install has."""
    for n in names:
        if hasattr(ak, n): return getattr(ak, n)(**kw)
    raise AttributeError(f"akshare {ak.__version__} has none of {names}")

def task(job):
    kind, name, arg = job
    if kind == "fred":
        import requests
        if not key(): raise RuntimeError("no FRED key")
        r = requests.get("https://api.stlouisfed.org/fred/series/observations", timeout=15, params={
            "series_id": arg, "api_key": key(), "file_type": "json", "sort_order": "desc", "limit": 30})
        if r.status_code != 200: raise RuntimeError(f"HTTP {r.status_code}")  # never echo the URL: it holds the key
        return [[o["date"], float(o["value"])] for o in r.json()["observations"] if o["value"] != "."]
    import akshare as ak
    if kind == "cn": return closes(call(ak, "stock_zh_index_daily", "index_zh_daily_sina", symbol=arg))
    if kind == "hk": return closes(call(ak, "stock_hk_index_daily_sina", "index_hk_daily_sina", symbol=arg))
    if kind == "us": return closes(call(ak, "index_us_stock_sina", "index_us_daily_sina", symbol=arg))
    if kind == "global": return closes(ak.index_global_hist_sina(symbol=arg))
    if kind == "fut": return closes(call(ak, "futures_foreign_hist", "futures_foreign_hist_sina", symbol=arg))
    if kind == "sw":
        c = closes(ak.index_hist_sw(symbol=arg, period="day"), "日期", "收盘", 6)
        return {"name": name, "date": c[0][0], "chg_1d": (c[0][1] / c[1][1] - 1) * 100,
                "chg_5d": (c[0][1] / c[-1][1] - 1) * 100}
    if kind == "bond":
        df = call(ak, "bond_zh_us_rate", "bond_zh_us_yield_em", start_date=(dt.date.today() - dt.timedelta(60)).strftime("%Y%m%d"))
        return {k: closes(df, "日期", c, 10) for k, c in
                (("cgb2", "中国国债收益率2年"), ("cgb5", "中国国债收益率5年"), ("cgb10", "中国国债收益率10年"), ("cgb30", "中国国债收益率30年"))}
    if kind == "lpr":
        df = call(ak, "macro_china_lpr", "interest_rate_lpr_em")
        return {"lpr1y": closes(df, "TRADE_DATE", "LPR1Y", 3), "lpr5y": closes(df, "TRADE_DATE", "LPR5Y", 3)}
    if kind == "fix":
        return [[d, v / 100] for d, v in closes(call(ak, "currency_boc_safe", "fx_central_parity_safe"), "日期", "美元")]
    if kind == "cpi": return monthly(ak.macro_china_cpi(), "全国-同比增长")
    if kind == "ppi": return monthly(ak.macro_china_ppi(), "当月同比增长")
    if kind == "pmi": return monthly(ak.macro_china_pmi(), "制造业-指数")
    raise ValueError(kind)

def jobs():
    out = [("fred", s, s) for s in FRED]
    for kind, table in (("cn", CN), ("hk", HK), ("us", US), ("global", GLOBAL), ("fut", FUT)):
        out += [(kind, n, a) for n, a in table.items()]
    out += [(k, k, None) for k in ("bond", "lpr", "fix", "cpi", "ppi", "pmi")]
    return out + [("sw", n, c) for c, n in SW.items()]

def brief(f):
    print(f"RETRIEVED {f['retrieved']} (Beijing)")
    for group in ("series", "fred", "monthly"):
        for n, rows in f[group].items():
            (d, v), prev = rows[0], rows[1][1] if len(rows) > 1 else None
            print(f"{n} {d} {v:.6g}" + (f" prev {prev:.6g}" if prev is not None else ""))
    sw = sorted(f["china"]["sw"], key=lambda r: -r["chg_1d"])
    if sw: print("SW top/bottom:", ", ".join(f"{r['name']} {r['chg_1d']:+.1f}" for r in sw[:5] + sw[-5:]))
    print("MISSING:", ", ".join(f["errors"]) or "none")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="work"); ap.add_argument("--deadline", type=int, default=75)
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args()
    work = pathlib.Path(a.work); work.mkdir(parents=True, exist_ok=True)
    path = work / "facts.json"
    now = dt.datetime.now(BJ)
    if path.exists() and not a.refresh:
        f = json.loads(path.read_text(encoding="utf-8"))
        if (now - dt.datetime.fromisoformat(f["retrieved"])).total_seconds() < 3600: return brief(f)
    f = {"retrieved": now.isoformat(timespec="minutes"), "series": {}, "fred": {}, "monthly": {},
         "china": {"sw": []}, "errors": {}}
    end = time.time() + a.deadline
    pool = mp.Pool(10)  # processes: AKShare's Sina JS decoder is not thread-safe, and hung calls can be killed
    pending = [(j, pool.apply_async(task, (j,))) for j in jobs()]
    for (kind, name, _), res in pending:
        try:
            v = res.get(max(0.01, end - time.time()))
            if not v: raise RuntimeError("empty")
            if kind == "sw": f["china"]["sw"].append(v)
            elif kind == "fred": f["fred"][name] = v
            elif kind in ("cpi", "ppi", "pmi"): f["monthly"]["cn_" + name] = v
            elif kind in ("bond", "lpr"): f["series"].update({k: x for k, x in v.items() if x})
            else: f["series"]["usdcny_fix" if kind == "fix" else name] = v
        except mp.TimeoutError:
            f["errors"][name] = "timeout"
        except Exception as e:
            f["errors"][name] = f"{type(e).__name__}: {e}"[:80]
    pool.terminate()
    path.write_text(json.dumps(f, ensure_ascii=False), encoding="utf-8")
    brief(f)

if __name__ == "__main__":
    main()
