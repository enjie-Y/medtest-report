"""数据可视化 — 测试统计图表"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from collections import Counter
from data_model import TestRecord, Result

# 中文字体
plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Noto Sans CJK SC"]
plt.rcParams["axes.unicode_minus"] = False


def plot_pass_rate(records: list[TestRecord], save_path: str = "output/pass_rate.png"):
    """各测试项合格率柱状图"""
    items = {}
    for r in records:
        if r.result == Result.NA:
            continue
        if r.test_item not in items:
            items[r.test_item] = {"total": 0, "pass": 0}
        items[r.test_item]["total"] += 1
        if r.result == Result.PASS:
            items[r.test_item]["pass"] += 1

    labels = list(items.keys())
    rates = [items[k]["pass"] / items[k]["total"] * 100 for k in labels]

    fig, ax = plt.subplots(figsize=(8, 4))
    colors = ["#2ecc71" if rate >= 90 else "#f39c12" if rate >= 70 else "#e74c3c" for rate in rates]
    bars = ax.bar(range(len(labels)), rates, color=colors, edgecolor="white", linewidth=0.5)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=20, ha="right", fontsize=9)
    ax.set_ylabel("合格率 (%)")
    ax.set_title("各测试项合格率统计")
    ax.set_ylim(0, 110)
    ax.axhline(y=100, color="green", linestyle="--", alpha=0.3)

    for bar, rate in zip(bars, rates):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                f"{rate:.1f}%", ha="center", va="bottom", fontsize=8)

    plt.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return save_path


def plot_value_distribution(records: list[TestRecord], save_path: str = "output/box_plot.png"):
    """测试值分布箱线图"""
    from data_model import Result
    groups = {}
    for r in records:
        if r.test_item not in groups:
            groups[r.test_item] = []
        groups[r.test_item].append(r.measured_value)

    fig, ax = plt.subplots(figsize=(8, 4))
    data = list(groups.values())
    labels = list(groups.keys())
    bp = ax.boxplot(data, labels=labels, patch_artist=True)
    for patch, color in zip(bp["boxes"], plt.cm.Set3(range(len(labels)))):
        patch.set_facecolor(color)
    ax.set_ylabel("实测值")
    ax.set_title("各测试项实测值分布")
    plt.xticks(rotation=20, ha="right", fontsize=9)
    plt.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return save_path


def plot_result_pie(records: list[TestRecord], save_path: str = "output/result_pie.png"):
    """PASS/FAIL/NA饼图"""
    counter = Counter(r.result for r in records)
    labels = ["PASS (合格)", "FAIL (不合格)", "N/A (不适用)"]
    sizes = [
        counter.get(Result.PASS, 0),
        counter.get(Result.FAIL, 0),
        counter.get(Result.NA, 0),
    ]
    colors = ["#2ecc71", "#e74c3c", "#bdc3c7"]
    explode = (0, 0.05, 0)

    fig, ax = plt.subplots(figsize=(5, 5))
    wedges, texts, autotexts = ax.pie(sizes, explode=explode, labels=labels,
                                       colors=colors, autopct="%1.1f%%",
                                       startangle=90, pctdistance=0.6)
    for t in autotexts:
        t.set_fontsize(11)
    ax.set_title("检测结果汇总")
    plt.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return save_path
