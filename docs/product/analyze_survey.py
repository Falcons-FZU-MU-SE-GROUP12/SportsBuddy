"""Automated cleaner & analyzer for SportsBuddy User Survey v2 (Issue #34 / B9).

Usage:
    python docs/product/analyze_survey.py <responses.csv> [--out-md report_stats.md] [--out-png chart.png]

Cleaning rules (matches docs/product/survey-v2-questionnaire.md):
  1. Drops comment/blank rows and responses with duration_sec < 30.
  2. Flags/drops Q10 mutual-exclusion conflicts ("没遇到明显问题" combined with another issue).
  3. Deduplicates identical responses submitted with the same core answers.
"""

from __future__ import annotations

import argparse
import csv
import statistics
from collections import Counter
from pathlib import Path

NO_ISSUE_LABEL = "没遇到明显问题"


def _parse_int(value: str) -> int | None:
    text = (value or "").strip()
    if not text:
        return None
    try:
        return int(float(text))
    except ValueError:
        return None


def _split_multi(value: str) -> list[str]:
    if not value:
        return []
    raw = value.replace("；", ";")
    return [part.strip() for part in raw.split(";") if part.strip()]


def load_and_clean(csv_path: Path) -> tuple[list[dict[str, str]], dict[str, int]]:
    stats = {"raw": 0, "too_fast": 0, "q10_conflict": 0, "duplicate": 0, "valid": 0}
    valid_rows: list[dict[str, str]] = []
    seen_signatures: set[tuple[str, ...]] = set()

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rid = (row.get("respondent_id") or "").strip()
            if not rid or rid.startswith("#"):
                continue
            stats["raw"] += 1

            duration = _parse_int(row.get("duration_sec", ""))
            if duration is not None and duration < 30:
                stats["too_fast"] += 1
                continue

            q10_items = _split_multi(row.get("q10_issues", ""))
            if NO_ISSUE_LABEL in q10_items and len(q10_items) > 1:
                stats["q10_conflict"] += 1
                continue

            sig = (
                (row.get("q1_channel") or "").strip(),
                (row.get("q3_device") or "").strip(),
                (row.get("q4_auth") or "").strip(),
                (row.get("q5_find") or "").strip(),
                (row.get("q11_satisfaction") or "").strip(),
                (row.get("q12_top_improvement") or "").strip(),
            )
            if sig in seen_signatures:
                stats["duplicate"] += 1
                continue
            seen_signatures.add(sig)
            valid_rows.append(row)

    stats["valid"] = len(valid_rows)
    return valid_rows, stats


def _render_single_table(title: str, counter: Counter[str], total: int) -> list[str]:
    lines = [f"### {title}", "", "| 选项 | 人数 | 占比 |", "| --- | --- | --- |"]
    for option, count in counter.most_common():
        pct = f"{(count / total * 100):.1f}%" if total else "0.0%"
        lines.append(f"| {option} | {count} | {pct} |")
    lines.append("")
    return lines


def build_markdown(rows: list[dict[str, str]], clean_stats: dict[str, int]) -> str:
    n = len(rows)
    lines = [
        "# SportsBuddy 用户调研统计输出（v2）",
        "",
        "## 一、样本清洗汇总",
        "",
        f"- 原始回收份数：{clean_stats['raw']}",
        f"- 剔除过快作答（<30s）：{clean_stats['too_fast']}",
        f"- 剔除 Q10 互斥冲突：{clean_stats['q10_conflict']}",
        f"- 剔除重复提交：{clean_stats['duplicate']}",
        f"- **最终有效样本量**：**{n}**（目标 ≥ 20 份）",
        "",
    ]
    if n == 0:
        lines.append("> 当前有效样本为 0，尚未导入真实外部答卷。")
        return "\n".join(lines) + "\n"

    sat_scores = [s for r in rows if (s := _parse_int(r.get("q11_satisfaction", ""))) is not None]
    read_scores = [s for r in rows if (s := _parse_int(r.get("q6_readability", ""))) is not None]
    search_scores = [s for r in rows if (s := _parse_int(r.get("q7_search_ease", ""))) is not None]

    sat_mean = f"{statistics.mean(sat_scores):.2f}" if sat_scores else "N/A"
    sat_median = f"{statistics.median(sat_scores):.1f}" if sat_scores else "N/A"
    sat_pos = sum(1 for s in sat_scores if s >= 4)
    reuse_pos = sum(
        1
        for r in rows
        if (r.get("q11b_reuse_intent") or "").strip() in {"非常可能", "比较可能"}
    )

    lines.extend(
        [
            "## 二、核心量化指标",
            "",
            "| 指标 | 数值 |",
            "| --- | --- |",
            f"| 有效样本量 n | {n} |",
            f"| 整体满意度均值 / 中位数（1–5） | {sat_mean} / {sat_median} |",
            f"| 满意度 ≥ 4 分比例 | {sat_pos}/{len(sat_scores) or n} "
            f"({sat_pos / (len(sat_scores) or n) * 100:.1f}%) |",
            f"| 继续使用正向率（非常可能+比较可能） | {reuse_pos}/{n} ({reuse_pos / n * 100:.1f}%) |",
            f"| 信息可读性均分（Q6） | "
            f"{statistics.mean(read_scores):.2f} |" if read_scores else "| 信息可读性均分（Q6） | N/A |",
            f"| 找局筛选便捷均分（Q7） | "
            f"{statistics.mean(search_scores):.2f} |" if search_scores else "| 找局筛选便捷均分（Q7） | N/A |",
            "",
        ]
    )

    for col, label in [
        ("q1_channel", "Q1 来源渠道"),
        ("q3_device", "Q3 体验设备"),
        ("q4_auth", "Q4 登录/注册顺畅度"),
        ("q5_find", "Q5 找局命中情况"),
        ("q8_join_flow", "Q8 报名/取消流程"),
        ("q9_create_flow", "Q9 发起/管理流程"),
        ("q11b_reuse_intent", "Q11b 继续使用意愿"),
    ]:
        counter = Counter((r.get(col) or "未填").strip() or "未填" for r in rows)
        lines.extend(_render_single_table(label, counter, n))

    q10_counter: Counter[str] = Counter()
    for r in rows:
        for item in _split_multi(r.get("q10_issues", "")):
            q10_counter[item] += 1
    lines.extend(_render_single_table("Q10 遇到的问题（多选提及率）", q10_counter, n))

    improvements = [
        (r.get("q12_top_improvement") or "").strip()
        for r in rows
        if (r.get("q12_top_improvement") or "").strip()
    ]
    lines.append("## 三、开放题 Q12 原声摘录")
    lines.append("")
    for idx, text in enumerate(improvements, 1):
        lines.append(f"{idx}. {text}")
    lines.append("")
    return "\n".join(lines)


def maybe_render_chart(rows: list[dict[str, str]], out_png: Path) -> bool:
    if not rows:
        return False
    try:
        import matplotlib.pyplot as plt
    except Exception:
        return False

    plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    sat_counts = Counter(_parse_int(r.get("q11_satisfaction", "")) for r in rows)
    q10_counts: Counter[str] = Counter()
    for r in rows:
        for item in _split_multi(r.get("q10_issues", "")):
            q10_counts[item] += 1

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))
    xs = [1, 2, 3, 4, 5]
    ys = [sat_counts.get(x, 0) for x in xs]
    ax1.bar([str(x) for x in xs], ys, color="#f97316")
    ax1.set_title(f"整体满意度分布 (n={len(rows)})")
    ax1.set_xlabel("评分（1-5）")
    ax1.set_ylabel("人数")

    top_issues = q10_counts.most_common(6)
    if top_issues:
        labels, counts = zip(*reversed(top_issues), strict=False)
        ax2.barh(list(labels), list(counts), color="#0ea5e9")
    ax2.set_title("试用问题提及频次（Q10）")
    ax2.set_xlabel("提及人数")

    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=150)
    plt.close(fig)
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze SportsBuddy v2 survey CSV.")
    parser.add_argument("csv_file", type=Path, help="Path to exported CSV responses.")
    parser.add_argument("--out-md", type=Path, default=None, help="Optional Markdown output path.")
    parser.add_argument("--out-png", type=Path, default=None, help="Optional chart PNG output path.")
    args = parser.parse_args()

    rows, clean_stats = load_and_clean(args.csv_file)
    report = build_markdown(rows, clean_stats)
    if args.out_md:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(report, encoding="utf-8")
        print(f"Wrote Markdown summary to {args.out_md} (valid={clean_stats['valid']})")
    else:
        print(report)

    if args.out_png:
        ok = maybe_render_chart(rows, args.out_png)
        print(f"Chart generated={ok}: {args.out_png}")


if __name__ == "__main__":
    main()
