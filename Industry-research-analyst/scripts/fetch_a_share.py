#!/usr/bin/env python3
"""批量拉取A股公司的基础信息、财务指标、三大报表、估值历史（akshare，免费，无需token）。

用法：
  python fetch_a_share.py 600519 000858 --out ~/.industry_research_work/半导体_20261201/data --start-year 2021

每个代码、每类数据独立try/except：某个接口失败不影响其他，失败原因记录到
<out>/fetch_log.csv。成功的数据存为CSV。估值部分额外输出当前值与历史分位。

注意：
- akshare接口会变（改名、字段变化、限流）。失败时看fetch_log.csv里的错误信息，
  用 python -c "import akshare as ak; help(ak.函数名)" 核对参数。
- 接口数据只用于批量筛选与初步比较，进入报告的关键数字要回到公司公告核对，
  并登记到临时目录的 evidence_log.csv。原始数据放在临时目录（~/.industry_research_work/<目录名>/）下，研究结束时一起清理；需要保留的数据应已汇总进底稿。
"""
import argparse
import csv
import datetime as dt
import os
import sys
import time

try:
    import akshare as ak
    import pandas as pd
except ImportError:
    print("缺少依赖，请先运行：pip install akshare pandas --upgrade", file=sys.stderr)
    sys.exit(1)

LOG_ROWS = []


def log(code, item, interface, status, detail=""):
    LOG_ROWS.append({
        "获取日期": dt.date.today().isoformat(),
        "代码": code, "数据": item, "接口": interface,
        "状态": status, "详情": str(detail)[:200],
    })


def market_prefix(code: str) -> str:
    """新浪等接口需要的带交易所前缀代码。"""
    if code.startswith(("6", "9")):
        return "sh" + code
    if code.startswith(("4", "8")):
        return "bj" + code
    return "sz" + code


def save(df, out_dir, code, name):
    path = os.path.join(out_dir, f"{code}_{name}.csv")
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def try_fetch(code, item, interface, fn, out_dir, save_name=None):
    """调用fn()，成功则落盘并记录；失败只记录，不中断。"""
    try:
        df = fn()
        if df is None or len(df) == 0:
            log(code, item, interface, "空结果")
            return None
        save(df, out_dir, code, save_name or item)
        log(code, item, interface, "成功", f"{len(df)}行")
        return df
    except Exception as e:  # noqa: BLE001  取数脚本需要容错
        log(code, item, interface, "失败", f"{type(e).__name__}: {e}")
        return None


def percentile_rank(values, current):
    vals = [float(v) for v in values if pd.notna(v)]
    if not vals:
        return None
    below = sum(1 for v in vals if v < current)
    equal = sum(1 for v in vals if v == current)
    return 100.0 * (below + 0.5 * equal) / len(vals)


def fetch_valuation(code, out_dir, summary):
    """估值历史（百度）：PE-TTM、PB、PS，计算当前值与近五年分位。"""
    for indicator in ["市盈率(TTM)", "市净率", "市销率"]:
        interface = f"stock_zh_valuation_baidu[{indicator}]"
        df = try_fetch(
            code, f"valuation_{indicator}", interface,
            lambda ind=indicator: ak.stock_zh_valuation_baidu(symbol=code, indicator=ind, period="近五年"),
            out_dir,
        )
        if df is not None and {"date", "value"}.issubset(df.columns):
            series = pd.to_numeric(df["value"], errors="coerce").dropna()
            # 亏损公司的PE为负或缺失，统计分位时只用正值，并在摘要里说明
            if indicator.startswith("市盈率"):
                positive = series[series > 0]
                if len(positive) == 0:
                    summary.append({"代码": code, "指标": indicator, "当前值": None, "近五年分位%": None,
                                    "说明": "无正值PE（亏损或数据缺失）"})
                    continue
                current = float(series.iloc[-1])
                pct = percentile_rank(positive, current) if current > 0 else None
                note = f"分位仅基于{len(positive)}/{len(series)}个正值观测" + ("；当前PE非正" if current <= 0 else "")
            else:
                current = float(series.iloc[-1])
                pct = percentile_rank(series, current)
                note = f"{len(series)}个观测"
            summary.append({"代码": code, "指标": indicator, "当前值": round(current, 2),
                            "近五年分位%": None if pct is None else round(pct, 1), "说明": note})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("codes", nargs="+", help="6位A股代码，如 600519")
    p.add_argument("--out", default="data", help="输出目录")
    p.add_argument("--start-year", default=str(dt.date.today().year - 4), help="财务指标起始年份")
    p.add_argument("--sleep", type=float, default=1.0, help="每次请求间隔秒数，避免限流")
    args = p.parse_args()

    args.out = os.path.expanduser(args.out)
    os.makedirs(args.out, exist_ok=True)
    summary = []

    for code in args.codes:
        if not (code.isdigit() and len(code) == 6):
            log(code, "代码检查", "-", "失败", "需要6位数字代码")
            continue
        prefix = market_prefix(code)

        try_fetch(code, "basic_info", "stock_individual_info_em",
                  lambda c=code: ak.stock_individual_info_em(symbol=c), args.out)
        time.sleep(args.sleep)

        try_fetch(code, "fin_indicator", "stock_financial_analysis_indicator",
                  lambda c=code: ak.stock_financial_analysis_indicator(symbol=c, start_year=args.start_year),
                  args.out)
        time.sleep(args.sleep)

        for sheet, short in [("利润表", "income"), ("资产负债表", "balance"), ("现金流量表", "cashflow")]:
            try_fetch(code, f"report_{short}", f"stock_financial_report_sina[{sheet}]",
                      lambda s=sheet, px=prefix: ak.stock_financial_report_sina(stock=px, symbol=s),
                      args.out, save_name=f"report_{short}")
            time.sleep(args.sleep)

        fetch_valuation(code, args.out, summary)
        time.sleep(args.sleep)

    if summary:
        path = os.path.join(args.out, "valuation_summary.csv")
        pd.DataFrame(summary).to_csv(path, index=False, encoding="utf-8-sig")
        print(f"估值摘要：{path}")

    log_path = os.path.join(args.out, "fetch_log.csv")
    with open(log_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["获取日期", "代码", "数据", "接口", "状态", "详情"])
        w.writeheader()
        w.writerows(LOG_ROWS)

    ok = sum(1 for r in LOG_ROWS if r["状态"] == "成功")
    print(f"完成：{ok}/{len(LOG_ROWS)}项成功，日志：{log_path}")
    failed = [r for r in LOG_ROWS if r["状态"] != "成功"]
    if failed:
        print(f"有{len(failed)}项失败或为空，详见日志；这些数据在报告中应标注'未获取'或改用公告原文。")


if __name__ == "__main__":
    main()
