#!/usr/bin/env python3
"""Generate SportsBuddy Beta Sprint progressive Burn-up Charts & Alpha vs Beta metrics chart.

Usage:
    python generate_burnup.py
    python generate_burnup.py --pytest-beta 126 --verify-beta 215 --endpoints-beta 23

Outputs (in the same directory as this script):
    - burnup-day1.png .. burnup-day5.png
    - alpha_vs_beta_metrics.png
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Configure clean Chinese + English typography
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

CHARTS_DIR = Path(__file__).resolve().parent
DATA_CSV = CHARTS_DIR / "burnup_data.csv"

# Sports-tech palette aligned with Falcons Defense PPT
NAVY = "#0F2942"
BLUE = "#2563EB"
ORANGE = "#F97316"
GREEN = "#10B981"
SLATE = "#64748B"
LIGHT_BG = "#F8FAFC"
GRID_COLOR = "#E2E8F0"
DARK_INK = "#1E293B"


def load_burnup_data(csv_path: Path) -> list[dict[str, str]]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def render_progressive_burnup(rows: list[dict[str, str]], up_to_day: int) -> Path:
    """Render Burn-up chart showing Sprint progress from Day 0 through up_to_day."""
    all_days = [int(r["day"]) for r in rows]
    all_labels = [r["label"].replace(" (", "\n(") for r in rows]

    visible = [r for r in rows if int(r["day"]) <= up_to_day]
    v_days = [int(r["day"]) for r in visible]
    v_scope = [float(r["scope_points"]) for r in visible]
    v_actual = [float(r["completed_points"]) for r in visible]

    # Current known target scope on this day
    current_scope = int(float(visible[-1]["scope_points"]))
    # Ideal line across the full 5-day horizon targeting current known scope
    ideal_full = [round(current_scope * d / 5.0, 1) for d in all_days]

    fig, ax = plt.subplots(figsize=(9.6, 5.4), dpi=180)
    fig.patch.set_facecolor("white")
    ax.set_facecolor(LIGHT_BG)

    # Subtle grid
    ax.grid(True, linestyle="--", linewidth=0.8, color=GRID_COLOR, alpha=0.9, zorder=0)
    ax.set_axisbelow(True)

    # Scope line (step/solid line up to current day, dashed projection to Day 5)
    ax.plot(
        v_days,
        v_scope,
        color=NAVY,
        linewidth=2.6,
        marker="s",
        markersize=6.5,
        label=f"总范围线 Scope ({current_scope} pts)",
        zorder=4,
    )
    if up_to_day < 5:
        ax.plot(
            [up_to_day, 5],
            [current_scope, current_scope],
            color=NAVY,
            linewidth=1.8,
            linestyle=":",
            alpha=0.55,
            zorder=3,
        )

    # Ideal progress line
    ax.plot(
        all_days,
        ideal_full,
        color=SLATE,
        linewidth=2.0,
        linestyle="--",
        label="理想进度线 Ideal",
        zorder=2,
    )

    # Actual completed line + soft fill
    ax.fill_between(v_days, 0, v_actual, color=BLUE, alpha=0.12, zorder=1)
    ax.plot(
        v_days,
        v_actual,
        color=BLUE,
        linewidth=3.0,
        marker="o",
        markersize=7.5,
        markerfacecolor="white",
        markeredgewidth=2.4,
        markeredgecolor=BLUE,
        label=f"实际完成线 Actual ({int(v_actual[-1])} pts)",
        zorder=5,
    )

    # Annotate actual points
    for d, val in zip(v_days, v_actual, strict=True):
        if d == 0:
            continue
        offset_y = 2.6
        offset_x = 0.0 if d < 5 else -0.08
        ax.annotate(
            f"{int(val)} pts",
            xy=(d, val),
            xytext=(d + offset_x, val + offset_y),
            fontsize=9.5,
            fontweight="bold",
            color=BLUE,
            ha="center",
        )

    # Highlight scope change on Day 3 if visible
    if up_to_day >= 3:
        ax.annotate(
            "范围变更 +4 pts\n(新增 B7 搜索与分页修复)",
            xy=(3, 52),
            xytext=(1.75, 55.2),
            fontsize=8.8,
            fontweight="bold",
            color=ORANGE,
            bbox={"boxstyle": "round,pad=0.35", "fc": "#FFF7ED", "ec": ORANGE, "lw": 1.1},
            arrowprops={"arrowstyle": "->", "color": ORANGE, "lw": 1.4},
            zorder=6,
        )

    # Summary badge in upper-left or lower-right
    latest = visible[-1]
    completed = int(float(latest["completed_points"]))
    remaining = int(float(latest["remaining_points"]))
    pct = round(completed / current_scope * 100, 1)
    summary_text = (
        f"截至 {latest['date']}（Day {up_to_day}）\n"
        f"总范围：{current_scope} pts  |  已完成：{completed} pts ({pct}%)\n"
        f"剩余待办：{remaining} pts"
    )
    ax.text(
        0.02,
        0.96,
        summary_text,
        transform=ax.transAxes,
        va="top",
        ha="left",
        fontsize=9.2,
        color=DARK_INK,
        bbox={"boxstyle": "round,pad=0.5", "fc": "white", "ec": "#CBD5E1", "lw": 1.0, "alpha": 0.95},
        zorder=7,
    )

    ax.set_title(
        f"Falcons · SportsBuddy Beta Sprint 燃起图（Burn-up Chart · Day {up_to_day}）",
        fontsize=13.5,
        fontweight="bold",
        color=NAVY,
        pad=14,
    )
    ax.set_xlabel("冲刺节点（Beta Sprint: 2026-11-30 ~ 2026-12-10）", fontsize=10.5, color=DARK_INK, labelpad=8)
    ax.set_ylabel("累计故事点（Story Points）", fontsize=10.5, color=DARK_INK, labelpad=8)
    ax.set_xticks(all_days)
    ax.set_xticklabels(all_labels, fontsize=9.2, color=DARK_INK)
    ax.set_xlim(-0.25, 5.35)
    ax.set_ylim(0, 62)

    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color("#94A3B8")

    ax.legend(
        loc="lower right",
        frameon=True,
        facecolor="white",
        edgecolor="#CBD5E1",
        fontsize=9.2,
    )

    out_path = CHARTS_DIR / f"burnup-day{up_to_day}.png"
    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return out_path


def render_alpha_vs_beta_metrics(
    pytest_beta: int,
    verify_beta: int,
    endpoints_beta: int,
    open_defects_beta: int = 0,
    ci_workflows_beta: int = 1,
) -> Path:
    """Render a crisp 2-panel comparison of Alpha vs Beta engineering quality metrics."""
    fig, (ax_left, ax_right) = plt.subplots(
        1,
        2,
        figsize=(10.8, 4.9),
        dpi=180,
        gridspec_kw={"width_ratios": [1.15, 1.0]},
    )
    fig.patch.set_facecolor("white")

    # Left panel: Automated test assertions scale
    test_labels = ["后端 pytest\n自动化用例", "前端 verify.mjs\n自检断言"]
    alpha_tests = [80, 178]
    beta_tests = [pytest_beta, verify_beta]
    x1 = np.arange(len(test_labels))
    w = 0.34

    ax_left.set_facecolor(LIGHT_BG)
    ax_left.grid(axis="y", linestyle="--", color=GRID_COLOR, alpha=0.9, zorder=0)
    ax_left.set_axisbelow(True)

    b1 = ax_left.bar(x1 - w / 2, alpha_tests, w, label="Alpha (v0.1.0)", color="#94A3B8", zorder=3)
    b2 = ax_left.bar(x1 + w / 2, beta_tests, w, label="Beta (v0.2.0-beta)", color=BLUE, zorder=3)

    for bars, col in ((b1, DARK_INK), (b2, BLUE)):
        for bar in bars:
            h = bar.get_height()
            ax_left.text(
                bar.get_x() + bar.get_width() / 2,
                h + 4,
                f"{int(h)}",
                ha="center",
                va="bottom",
                fontsize=10,
                fontweight="bold",
                color=col,
            )

    # Growth percentage callouts
    for idx, (a_val, b_val) in enumerate(zip(alpha_tests, beta_tests, strict=True)):
        gain = (b_val - a_val) / a_val * 100.0
        ax_left.text(
            x1[idx] + w / 2,
            b_val * 0.52,
            f"+{gain:.1f}%",
            ha="center",
            va="center",
            fontsize=9.5,
            fontweight="bold",
            color="white",
        )

    ax_left.set_title("自动化测试规模增长", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    ax_left.set_xticks(x1)
    ax_left.set_xticklabels(test_labels, fontsize=9.8, color=DARK_INK)
    ax_left.set_ylabel("通过用例 / 断言数", fontsize=9.8, color=DARK_INK)
    ax_left.set_ylim(0, max(beta_tests) * 1.2)
    ax_left.legend(loc="upper left", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.8)
    for spine in ("top", "right"):
        ax_left.spines[spine].set_visible(False)

    # Right panel: API endpoints, open defects, CI pipelines
    eng_labels = ["REST API\n业务接口数", "未关闭缺陷\n(越低越好)", "GitHub Actions\nCI 流水线"]
    alpha_eng = [20, 2, 0]
    beta_eng = [endpoints_beta, open_defects_beta, ci_workflows_beta]
    x2 = np.arange(len(eng_labels))

    ax_right.set_facecolor(LIGHT_BG)
    ax_right.grid(axis="y", linestyle="--", color=GRID_COLOR, alpha=0.9, zorder=0)
    ax_right.set_axisbelow(True)

    b3 = ax_right.bar(x2 - w / 2, alpha_eng, w, label="Alpha (v0.1.0)", color="#94A3B8", zorder=3)
    beta_colors = [BLUE, GREEN, ORANGE]
    b4 = ax_right.bar(x2 + w / 2, beta_eng, w, label="Beta (v0.2.0-beta)", color=beta_colors, zorder=3)

    for bar in b3:
        h = bar.get_height()
        ax_right.text(
            bar.get_x() + bar.get_width() / 2,
            h + 0.6,
            f"{int(h)}",
            ha="center",
            va="bottom",
            fontsize=9.8,
            fontweight="bold",
            color=DARK_INK,
        )
    for idx, bar in enumerate(b4):
        h = bar.get_height()
        label_txt = "0\n(清零)" if idx == 1 and h == 0 else f"{int(h)}"
        y_pos = h + 0.8 if not (idx == 1 and h == 0) else 0.7
        ax_right.text(
            bar.get_x() + bar.get_width() / 2,
            y_pos,
            label_txt,
            ha="center",
            va="bottom",
            fontsize=9.2,
            fontweight="bold",
            color=beta_colors[idx],
        )

    ax_right.set_title("接口完备度、缺陷清零与 CI 门禁", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    ax_right.set_xticks(x2)
    ax_right.set_xticklabels(eng_labels, fontsize=9.5, color=DARK_INK)
    ax_right.set_ylabel("数量", fontsize=9.8, color=DARK_INK)
    ax_right.set_ylim(0, max(endpoints_beta, 24) * 1.22)
    ax_right.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.8)
    for spine in ("top", "right"):
        ax_right.spines[spine].set_visible(False)

    fig.suptitle(
        "Falcons · SportsBuddy Alpha vs Beta 工程质量指标对比",
        fontsize=14,
        fontweight="bold",
        color=NAVY,
        y=1.01,
    )

    out_path = CHARTS_DIR / "alpha_vs_beta_metrics.png"
    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Beta Sprint Burn-up & Metrics charts.")
    parser.add_argument("--pytest-beta", type=int, default=115, help="Final Beta pytest passed count")
    parser.add_argument("--verify-beta", type=int, default=234, help="Final Beta verify.mjs passed count")
    parser.add_argument("--endpoints-beta", type=int, default=23, help="Final Beta API endpoints count")
    args = parser.parse_args()

    rows = load_burnup_data(DATA_CSV)
    generated: list[Path] = []
    for day in range(1, 6):
        generated.append(render_progressive_burnup(rows, day))
    generated.append(
        render_alpha_vs_beta_metrics(
            pytest_beta=args.pytest_beta,
            verify_beta=args.verify_beta,
            endpoints_beta=args.endpoints_beta,
        )
    )

    for path in generated:
        size_kb = path.stat().st_size / 1024.0
        print(f"[OK] {path.name} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
