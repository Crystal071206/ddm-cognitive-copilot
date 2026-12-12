#!/usr/bin/env python3
"""检查 DDM 拟合用的 trial-level 数据格式与质量，输出体检报告。

用法:
    python check_trial_data.py <csv_path> [--rt-col rt] [--choice-col choice]
                               [--subj-col subj_id] [--cond-col condition]
                               [--min-rt 0.15] [--max-rt 5.0]

依赖: pandas（可选；缺失时回退到标准库 csv）
"""
import argparse
import sys


def load_csv(path):
    try:
        import pandas as pd
        return pd.read_csv(path), True
    except ImportError:
        import csv
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        return rows, False


def column(rows, name, use_pd):
    return rows[name].tolist() if use_pd else [r.get(name) for r in rows]


def numeric_stats(values):
    nums = []
    for v in values:
        try:
            nums.append(float(v))
        except (TypeError, ValueError):
            pass
    if not nums:
        return None
    nums_sorted = sorted(nums)
    n = len(nums_sorted)

    def pct(p):
        return nums_sorted[min(n - 1, int(p * n))]

    return {
        "n": n,
        "min": nums_sorted[0],
        "p05": pct(0.05),
        "median": pct(0.5),
        "p95": pct(0.95),
        "max": nums_sorted[-1],
        "mean": sum(nums) / n,
    }


def main():
    ap = argparse.ArgumentParser(description="DDM trial-level 数据体检")
    ap.add_argument("csv_path", help="CSV 文件路径")
    ap.add_argument("--rt-col", default="rt")
    ap.add_argument("--choice-col", default="choice")
    ap.add_argument("--subj-col", default="subj_id")
    ap.add_argument("--cond-col", default="condition")
    ap.add_argument("--min-rt", type=float, default=0.15)
    ap.add_argument("--max-rt", type=float, default=5.0)
    args = ap.parse_args()

    rows, use_pd = load_csv(args.csv_path)
    n_rows = len(rows) if use_pd else len(rows)
    print(f"=== DDM 数据体检: {args.csv_path} ===")
    print(f"总试次数: {n_rows}")

    cols = list(rows.columns) if use_pd else (list(rows[0].keys()) if rows else [])
    required = [args.rt_col, args.choice_col, args.subj_col, args.cond_col]
    missing = [c for c in required if c not in cols]
    if missing:
        print(f"[错误] 缺少必需列: {', '.join(missing)}")
        print(f"发现的列: {', '.join(cols)}")
        sys.exit(1)
    print("[通过] 必需列齐全")

    rt_vals = column(rows, args.rt_col, use_pd)
    stats = numeric_stats(rt_vals)
    if stats is None:
        print("[错误] 反应时列没有可解析的数值")
        sys.exit(1)
    print("\n--- 反应时分布 (秒) ---")
    for k, v in stats.items():
        if k == "n":
            print(f"  {k:>8}: {v}")
        else:
            print(f"  {k:>8}: {v:.4f}")

    too_fast = sum(1 for v in rt_vals if _to_float(v) is not None and _to_float(v) < args.min_rt)
    too_slow = sum(1 for v in rt_vals if _to_float(v) is not None and _to_float(v) > args.max_rt)
    missing_rt = sum(1 for v in rt_vals if _to_float(v) is None)
    print("\n--- 异常试次 ---")
    print(f"  过快 (<{args.min_rt}s): {too_fast} ({_pct(too_fast, n_rows)})")
    print(f"  过慢 (>{args.max_rt}s): {too_slow} ({_pct(too_slow, n_rows)})")
    print(f"  缺失/非法 RT: {missing_rt} ({_pct(missing_rt, n_rows)})")
    if too_fast:
        print("  [提示] 过快试次过多会挤压 t0 估计；建议剔除并记录标准")
    if missing_rt:
        print("  [提示] 存在缺失 RT，需在拟合前处理")

    choice_vals = [str(v) for v in column(rows, args.choice_col, use_pd)]
    uniq_choice = sorted(set(choice_vals))
    print(f"\n--- choice 取值 ---\n  {uniq_choice}")
    print("  [提示] 确认编码与似然函数一致（如 1=正确/0=错误）")

    subj_vals = [str(v) for v in column(rows, args.subj_col, use_pd)]
    print(f"\n--- 被试 ---\n  被试数: {len(set(subj_vals))}")
    counts = {}
    for s in subj_vals:
        counts[s] = counts.get(s, 0) + 1
    lo = min(counts.values()) if counts else 0
    hi = max(counts.values()) if counts else 0
    print(f"  每被试试次数: 最少 {lo}, 最多 {hi}")
    if lo < 40:
        print("  [提示] 个别被试试次偏少，逐被试拟合可能不稳；考虑分层模型")

    cond_vals = [str(v) for v in column(rows, args.cond_col, use_pd)]
    print(f"\n--- 条件 ---\n  条件数: {len(set(cond_vals))} -> {sorted(set(cond_vals))}")

    print("\n=== 体检结束 ===")


def _to_float(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _pct(x, total):
    return f"{100.0 * x / total:.1f}%" if total else "n/a"


if __name__ == "__main__":
    main()
