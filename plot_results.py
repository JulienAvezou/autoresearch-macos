#!/usr/bin/env python3
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser(description="Quick plots for autoresearch TSV results")
    parser.add_argument("--tsv", default="results.tsv", help="Path to results TSV")
    parser.add_argument("--out", default="plots", help="Output directory for PNG charts")
    parser.add_argument("--show", action="store_true", help="Show charts interactively")
    args = parser.parse_args()

    tsv_path = Path(args.tsv)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(tsv_path, sep="\t")
    if "run_id" not in df.columns or "mode" not in df.columns:
        raise ValueError("TSV is missing expected columns (run_id, mode, ...)")

    baseline_row = df[df["run_id"] == "BL00"]
    if baseline_row.empty:
        raise ValueError("No BL00 row found in TSV")
    baseline = float(baseline_row["val_score"].iloc[0])

    runs = df[df["run_id"] != "BL00"].copy()
    runs["run_time_sec"] = pd.to_numeric(runs["run_time_sec"], errors="coerce")
    runs["val_score"] = pd.to_numeric(runs["val_score"], errors="coerce")
    runs["iteration_quality"] = pd.to_numeric(runs["iteration_quality"], errors="coerce")
    runs["improved_baseline"] = pd.to_numeric(runs["improved_baseline"], errors="coerce")

    # 1) val_score by run (A/B + baseline line)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for mode, g in runs.groupby("mode"):
        ax.plot(g["run_id"], g["val_score"], marker="o", label=mode)
    ax.axhline(baseline, linestyle="--", linewidth=1, color="gray", label="baseline")
    ax.set_title("Validation bpb by run")
    ax.set_xlabel("run_id")
    ax.set_ylabel("val_bpb (lower is better)")
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "val_score_by_run.png", dpi=160)

    # 2) iteration quality by run
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for mode, g in runs.groupby("mode"):
        ax.plot(g["run_id"], g["iteration_quality"], marker="o", label=mode)
    ax.set_title("Iteration quality by run")
    ax.set_xlabel("run_id")
    ax.set_ylabel("iteration_quality")
    ax.set_ylim(0, 1.05)
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "iteration_quality_by_run.png", dpi=160)

    # 3) improvement ratio by mode
    ratio = runs.groupby("mode", as_index=False)["improved_baseline"].mean()
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    ax.bar(ratio["mode"], ratio["improved_baseline"])
    ax.set_title("Improvement ratio vs baseline by mode")
    ax.set_xlabel("mode")
    ax.set_ylabel("improved ratio")
    ax.set_ylim(0, 1)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_dir / "improvement_ratio_by_mode.png", dpi=160)

    # 4) average runtime by mode
    rt = runs.groupby("mode", as_index=False)["run_time_sec"].mean()
    fig, ax = plt.subplots(figsize=(6.5, 4.5))
    ax.bar(rt["mode"], rt["run_time_sec"])
    ax.set_title("Average runtime by mode")
    ax.set_xlabel("mode")
    ax.set_ylabel("run_time_sec")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_dir / "avg_runtime_by_mode.png", dpi=160)

    if args.show:
        plt.show()
    else:
        plt.close("all")

    print(f"Saved plots to: {out_dir.resolve()}")


if __name__ == "__main__":
    main()
