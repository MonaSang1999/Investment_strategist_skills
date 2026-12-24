#!/usr/bin/env python3
"""行业研究计算工具：CAGR、历史分位、赛道/细分行业评分与分档。

用法：
  python calc.py cagr 100 180 5
      期初值100，期末值180，年数间隔5（如2020→2025，n=5，不是数据点个数）
  python calc.py percentile values.csv 38.5
      values.csv含一列数值（或名为value的列），计算38.5在历史序列中的分位
  python calc.py score tracks.csv [--weights weights.json]
      tracks.csv列：name,市场空间,增长确定性,商业化与盈利兑现,壁垒与格局友好度,
                    政策与产业趋势,国产替代空间,风险可控度（分值1-5）
      输出加权总分、分档，并做权重±5个百分点的敏感性检查。

分档规则见 references/scoring.md。
"""
import argparse
import csv
import json
import sys

DIMS = ["市场空间", "增长确定性", "商业化与盈利兑现", "壁垒与格局友好度",
        "政策与产业趋势", "国产替代空间", "风险可控度"]
DEFAULT_WEIGHTS = dict(zip(DIMS, [0.20, 0.15, 0.20, 0.10, 0.10, 0.10, 0.15]))


def cagr(begin: float, end: float, n: float) -> float:
    if begin <= 0 or end <= 0:
        raise ValueError("CAGR要求期初值和期末值均为正数")
    if n <= 0:
        raise ValueError("n必须为正的年数间隔")
    return (end / begin) ** (1.0 / n) - 1.0


def percentile_rank(values, current) -> float:
    """current在历史序列中的分位（0-100），严格小于的比例加上等于的一半。"""
    vals = [float(v) for v in values if v is not None]
    if not vals:
        raise ValueError("历史序列为空")
    below = sum(1 for v in vals if v < current)
    equal = sum(1 for v in vals if v == current)
    return 100.0 * (below + 0.5 * equal) / len(vals)


def load_weights(path):
    if not path:
        return dict(DEFAULT_WEIGHTS)
    with open(path, encoding="utf-8") as f:
        w = json.load(f)
    missing = [d for d in DIMS if d not in w]
    if missing:
        raise ValueError(f"权重文件缺少维度：{missing}")
    total = sum(w[d] for d in DIMS)
    if abs(total - 1.0) > 1e-6:
        raise ValueError(f"权重总和应为1，当前为{total:.4f}")
    return {d: float(w[d]) for d in DIMS}


def weighted(scores: dict, weights: dict) -> float:
    return sum(scores[d] * weights[d] for d in DIMS)


def tier(scores: dict, total: float) -> str:
    # 顺序判断，先满足者先归档（references/scoring.md）
    if total >= 3.8 and scores["商业化与盈利兑现"] >= 3 and scores["风险可控度"] >= 3:
        return "重点关注"
    if scores["商业化与盈利兑现"] <= 2 and (scores["市场空间"] >= 4 or scores["政策与产业趋势"] >= 4):
        return "早期观察"
    if total < 2.8:
        return "暂不纳入"
    return "持续跟踪"


def sensitivity(scores: dict, weights: dict):
    """每个维度权重±5个百分点（其余维度按比例缩放），看分档是否变化。"""
    base = tier(scores, weighted(scores, weights))
    changed = set()
    for d in DIMS:
        for delta in (-0.05, 0.05):
            nw = dict(weights)
            nw[d] = max(0.0, weights[d] + delta)
            rest = [k for k in DIMS if k != d]
            rest_sum = sum(weights[k] for k in rest)
            scale = (1.0 - nw[d]) / rest_sum if rest_sum else 0.0
            for k in rest:
                nw[k] = weights[k] * scale
            t = tier(scores, weighted(scores, nw))
            if t != base:
                changed.add(t)
    return sorted(changed)


def cmd_score(args):
    weights = load_weights(args.weights)
    rows = []
    with open(args.csv, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            scores = {}
            for d in DIMS:
                if d not in r or r[d] == "":
                    raise ValueError(f"{r.get('name', '?')}缺少维度：{d}")
                v = float(r[d])
                if not 1 <= v <= 5:
                    raise ValueError(f"{r.get('name', '?')}的{d}={v}超出1-5范围")
                scores[d] = v
            total = weighted(scores, weights)
            rows.append((r.get("name", "?"), total, tier(scores, total), sensitivity(scores, weights)))
    rows.sort(key=lambda x: -x[1])
    print("名称,加权总分,分档,敏感性提示")
    for name, total, t, sens in rows:
        note = "边界：权重变动可能变为" + "/".join(sens) if sens else "稳定"
        print(f"{name},{total:.2f},{t},{note}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("cagr")
    c.add_argument("begin", type=float)
    c.add_argument("end", type=float)
    c.add_argument("n", type=float, help="年数间隔")

    q = sub.add_parser("percentile")
    q.add_argument("csv")
    q.add_argument("current", type=float)

    s = sub.add_parser("score")
    s.add_argument("csv")
    s.add_argument("--weights")

    args = p.parse_args()
    try:
        if args.cmd == "cagr":
            print(f"CAGR = {cagr(args.begin, args.end, args.n) * 100:.2f}%")
        elif args.cmd == "percentile":
            with open(args.csv, encoding="utf-8-sig") as f:
                reader = list(csv.DictReader(f))
            col = "value" if reader and "value" in reader[0] else list(reader[0].keys())[-1]
            vals = [float(r[col]) for r in reader if r[col] not in ("", None)]
            print(f"当前值{args.current}在{len(vals)}个历史观测中的分位：{percentile_rank(vals, args.current):.1f}%")
        elif args.cmd == "score":
            cmd_score(args)
    except (ValueError, FileNotFoundError) as e:
        print(f"错误：{e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
