#!/usr/bin/env python3
"""Analyze SportsBuddy Beta user survey CSV and generate Markdown summary + survey_results.png.

Usage:
    # Run against real collected responses (ignores rows where is_demo_row == true):
    python analyze_survey.py real_responses.csv

    # Verify script pipeline against the template CSV (explicitly opt-in to DEMO rows):
    python analyze_survey.py sample_responses_template.csv --include-demo
"""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

SURVEY_DIR = Path(__file__).resolve().parent

NAVY = "#0F2942"
BLUE = "#2563EB"
ORANGE = "#F97316"
GREEN = "#10B981"
LIGHT_BG = "#F8FAFC"
GRID_COLOR = "#E2E8F0"
DARK_INK = "#1E293B"

LIKERT_FIELDS = [
    ("q3_nlp", "Q3 一句话NLP匹配"),
    ("q4_credit", "Q4 信用分防爽约"),
    ("q5_reminder_search", "Q5 站内提醒与搜索"),
    ("q6_closed_loop", "Q6 报名签到闭环"),
    ("q7_stats_log", "Q7 运动统计与流水"),
    ("q8_sus_easy", "Q8 SUS 易用性(正向)"),
    ("q9_sus_complex", "Q9 SUS 复杂度(反向)"),
    ("q10_nps_willing", "Q10 持续使用与推荐"),
]


def load_rows(csv_path: Path, include_demo: bool) -> tuple[list[dict[str, str]], bool]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        all_rows = list(csv.DictReader(f))
    if include_demo:
        has_demo = any(r.get("is_demo_row", "").strip().lower() == "true" for r in all_rows)
        return all_rows, has_demo
    real_rows = [r for r in all_rows if r.get("is_demo_row", "").strip().lower() != "true"]
    return real_rows, False


def compute_sus_lite(rows: list[dict[str, str]]) -> float:
    """Compute 0-100 normalized SUS-Lite score from Q8 (pos), Q9 (neg), Q10 (pos)."""
    scores: list[float] = []
    for r in rows:
        q8 = float(r["q8_sus_easy"])
        q9 = float(r["q9_sus_complex"])
        q10 = float(r["q10_nps_willing"])
        # Each item contributes 0..4 points; max 12 -> scale to 100
        raw = (q8 - 1.0) + (5.0 - q9) + (q10 - 1.0)
        scores.append(raw / 12.0 * 100.0)
    return round(statistics.mean(scores), 1) if scores else 0.0


def render_chart(
    rows: list[dict[str, str]],
    means: dict[str, float],
    feature_counts: Counter[str],
    sus_score: float,
    is_demo_mode: bool,
    out_path: Path,
) -> None:
    fig, (ax_left, ax_right) = plt.subplots(
        1,
        2,
        figsize=(11.2, 5.2),
        dpi=180,
        gridspec_kw={"width_ratios": [1.25, 1.0]},
    )
    fig.patch.set_facecolor("white")

    # Left panel: Feature & Usability Likert scores (1-5)
    labels = [label for _, label in LIKERT_FIELDS]
    values = [means[key] for key, _ in LIKERT_FIELDS]
    y_pos = np.arange(len(labels))
    bar_colors = [ORANGE if key == "q9_sus_complex" else BLUE for key, _ in LIKERT_FIELDS]

    ax_left.set_facecolor(LIGHT_BG)
    ax_left.grid(axis="x", linestyle="--", color=GRID_COLOR, alpha=0.9, zorder=0)
    ax_left.set_axisbelow(True)

    bars = ax_left.barh(y_pos, values, height=0.6, color=bar_colors, zorder=3)
    ax_left.invert_yaxis()
    ax_left.set_yticks(y_pos)
    ax_left.set_yticklabels(labels, fontsize=9.2, color=DARK_INK)
    ax_left.set_xlim(0, 5.65)
    ax_left.set_xlabel("平均分（1–5 分制；Q9 为反向题，越低越好）", fontsize=9.2, color=DARK_INK)
    ax_left.set_title("各核心功能满意度与可用性均分", fontsize=11.8, fontweight="bold", color=NAVY, pad=10)

    for bar, val in zip(bars, values, strict=True):
        ax_left.text(
            val + 0.08,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.2f}",
            va="center",
            ha="left",
            fontsize=9.2,
            fontweight="bold",
            color=DARK_INK,
        )
    for spine in ("top", "right"):
        ax_left.spines[spine].set_visible(False)

    # Right panel: Q11 Next-version feature demand ranking
    ax_right.set_facecolor(LIGHT_BG)
    ax_right.grid(axis="x", linestyle="--", color=GRID_COLOR, alpha=0.9, zorder=0)
    ax_right.set_axisbelow(True)

    top_items = feature_counts.most_common(6)
    f_labels = [k for k, _ in top_items] or ["暂无数据"]
    f_vals = [v for _, v in top_items] or [0]
    y_f = np.arange(len(f_labels))

    bars_r = ax_right.barh(y_f, f_vals, height=0.55, color=GREEN, zorder=3)
    ax_right.invert_yaxis()
    ax_right.set_yticks(y_f)
    ax_right.set_yticklabels(f_labels, fontsize=9.2, color=DARK_INK)
    ax_right.set_xlim(0, max(f_vals) * 1.28 + 0.5)
    ax_right.set_xlabel("提名票数（多选）", fontsize=9.2, color=DARK_INK)
    ax_right.set_title("Q11 下一版本优先需求投票", fontsize=11.8, fontweight="bold", color=NAVY, pad=10)

    for bar, val in zip(bars_r, f_vals, strict=True):
        ax_right.text(
            val + 0.08,
            bar.get_y() + bar.get_height() / 2,
            f"{val} 票",
            va="center",
            ha="left",
            fontsize=9.2,
            fontweight="bold",
            color=DARK_INK,
        )
    for spine in ("top", "right"):
        ax_right.spines[spine].set_visible(False)

    mode_banner = "【DEMO 模板联调示意 — 非真实回收样本】" if is_demo_mode else f"有效样本 N = {len(rows)}"
    fig.suptitle(
        f"SportsBuddy Beta 用户使用调查统计（{mode_banner} | SUS-Lite = {sus_score} / 100）",
        fontsize=12.8,
        fontweight="bold",
        color=ORANGE if is_demo_mode else NAVY,
        y=1.01,
    )

    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze SportsBuddy Beta survey CSV.")
    parser.add_argument(
        "csv_path",
        nargs="?",
        default=str(SURVEY_DIR / "sample_responses_template.csv"),
        help="Path to survey responses CSV.",
    )
    parser.add_argument(
        "--include-demo",
        action="store_true",
        help="Include DEMO template rows (for pipeline verification only).",
    )
    parser.add_argument(
        "--out",
        default=str(SURVEY_DIR / "survey_results.png"),
        help="Output path for generated chart PNG.",
    )
    args = parser.parse_args()

    csv_path = Path(args.csv_path)
    if not csv_path.exists():
        print(f"[ERROR] CSV file not found: {csv_path}", file=sys.stderr)
        return 1

    rows, has_demo = load_rows(csv_path, include_demo=args.include_demo)
    if not rows:
        print(
            "[WARN] No real survey rows found (all rows marked is_demo_row=true). "
            "Pass --include-demo to verify pipeline on template data.",
            file=sys.stderr,
        )
        return 1

    means: dict[str, float] = {}
    stdevs: dict[str, float] = {}
    for key, _ in LIKERT_FIELDS:
        vals = [float(r[key]) for r in rows]
        means[key] = statistics.mean(vals)
        stdevs[key] = statistics.pstdev(vals) if len(vals) > 1 else 0.0

    sus_score = compute_sus_lite(rows)
    freq_counts = Counter(r["q1_freq"].strip() for r in rows if r.get("q1_freq"))
    sport_counts: Counter[str] = Counter()
    feature_counts: Counter[str] = Counter()
    for r in rows:
        for item in r.get("q2_sports", "").split(";"):
            if item.strip():
                sport_counts[item.strip()] += 1
        for item in r.get("q11_next_features", "").split(";"):
            if item.strip():
                feature_counts[item.strip()] += 1

    out_path = Path(args.out)
    render_chart(rows, means, feature_counts, sus_score, has_demo, out_path)

    print("=== SportsBuddy Beta Survey Analysis Summary ===")
    if has_demo:
        print("> [WARNING] Running in DEMO TEMPLATE verification mode (NOT real user data).")
    print(f"- Sample Size (N): {len(rows)}")
    print(f"- SUS-Lite Usability Score: {sus_score} / 100")
    print()
    print("| 维度 | 均值 (1-5) | 标准差 |")
    print("| --- | ---: | ---: |")
    for key, label in LIKERT_FIELDS:
        print(f"| {label} | {means[key]:.2f} | {stdevs[key]:.2f} |")
    print()
    print("Top Sports (Q2):", ", ".join(f"{k}({v})" for k, v in sport_counts.most_common(5)))
    print("Exercise Frequency (Q1):", ", ".join(f"{k}({v})" for k, v in freq_counts.most_common()))
    print("Top Requested Features (Q11):", ", ".join(f"{k}({v})" for k, v in feature_counts.most_common(5)))
    print(f"[OK] Chart written to: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
