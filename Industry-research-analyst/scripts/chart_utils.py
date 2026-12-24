#!/usr/bin/env python3
"""行业研究常用图表（matplotlib），自动处理中文字体，统一保存为PNG。

在你的绘图代码里：
    import sys; sys.path.insert(0, "scripts")
    from chart_utils import bar, line, stacked_bar, radar

    bar(["2021","2022","2023"], [100, 130, 170], "中国IVD市场规模", "figures/m4_market.png",
        ylabel="亿元人民币", source="E12")

每个函数都会在图下方标注"来源：E.."。图里不要写没有来源的数据。
中文字体：按 PingFang SC、Microsoft YaHei、SimHei、Noto Sans CJK SC、WenQuanYi 的顺序查找；
都没有时打印提示，图中文字会显示为方块——此时请安装一款中文字体后重跑。
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

_CJK_CANDIDATES = ["PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "SimHei",
                   "Noto Sans CJK SC", "Source Han Sans SC", "WenQuanYi Zen Hei", "WenQuanYi Micro Hei",
                   "Arial Unicode MS"]
_PALETTE = ["#0b5cad", "#e07b00", "#2a9d8f", "#c0392b", "#7d5ba6", "#6c757d", "#b8a000", "#17a2b8"]
_font_ready = False


def set_cn_font():
    global _font_ready
    if _font_ready:
        return
    available = {f.name for f in font_manager.fontManager.ttflist}
    chosen = next((n for n in _CJK_CANDIDATES if n in available), None)
    if chosen:
        plt.rcParams["font.sans-serif"] = [chosen] + plt.rcParams.get("font.sans-serif", [])
    else:
        print("提示：未找到中文字体，图中中文会显示为方块。请安装 Noto Sans CJK SC 或微软雅黑后重跑。", file=sys.stderr)
    plt.rcParams["axes.unicode_minus"] = False
    _font_ready = True


def _finish(fig, ax, title, path, source, ylabel=None, xlabel=None):
    ax.set_title(title, fontsize=14, fontweight="bold", loc="left")
    if ylabel:
        ax.set_ylabel(ylabel)
    if xlabel:
        ax.set_xlabel(xlabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    if source:
        fig.text(0.01, 0.01, f"来源：{source}", fontsize=9, color="#666666", ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)
    return path


def bar(categories, values, title, path, ylabel=None, source=None, fmt="{:,.1f}"):
    set_cn_font()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(categories, values, color=_PALETTE[0])
    for b, v in zip(bars, values):
        ax.annotate(fmt.format(v), (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=9)
    return _finish(fig, ax, title, path, source, ylabel)


def line(x, series: dict, title, path, ylabel=None, source=None):
    """series: {"系列名": [y值...]}，每个系列长度须与x一致。"""
    set_cn_font()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for i, (name, ys) in enumerate(series.items()):
        if len(ys) != len(x):
            raise ValueError(f"系列'{name}'长度{len(ys)}与x长度{len(x)}不一致")
        ax.plot(x, ys, marker="o", label=name, color=_PALETTE[i % len(_PALETTE)])
    if len(series) > 1:
        ax.legend(frameon=False)
    return _finish(fig, ax, title, path, source, ylabel)


def stacked_bar(categories, series: dict, title, path, ylabel=None, source=None):
    set_cn_font()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bottom = [0.0] * len(categories)
    for i, (name, vals) in enumerate(series.items()):
        if len(vals) != len(categories):
            raise ValueError(f"系列'{name}'长度与类别数不一致")
        ax.bar(categories, vals, bottom=bottom, label=name, color=_PALETTE[i % len(_PALETTE)])
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.legend(frameon=False, ncol=min(4, len(series)))
    return _finish(fig, ax, title, path, source, ylabel)


def radar(dims, rows: dict, title, path, source=None, vmax=5):
    """rows: {"赛道A": [各维度分值...]}，用于评分对比（1-5分）。"""
    import math
    set_cn_font()
    n = len(dims)
    angles = [i * 2 * math.pi / n for i in range(n)] + [0]
    fig, ax = plt.subplots(figsize=(6.5, 6.5), subplot_kw={"polar": True})
    for i, (name, vals) in enumerate(rows.items()):
        if len(vals) != n:
            raise ValueError(f"'{name}'的分值数量与维度数不一致")
        v = list(vals) + [vals[0]]
        c = _PALETTE[i % len(_PALETTE)]
        ax.plot(angles, v, label=name, color=c)
        ax.fill(angles, v, alpha=0.08, color=c)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(dims, fontsize=10)
    ax.set_ylim(0, vmax)
    ax.legend(loc="upper right", bbox_to_anchor=(1.25, 1.1), frameon=False)
    ax.set_title(title, fontsize=14, fontweight="bold", loc="left", pad=20)
    if source:
        fig.text(0.01, 0.01, f"来源：{source}", fontsize=9, color="#666666")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)
    return path
