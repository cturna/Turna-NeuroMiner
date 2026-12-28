#!/usr/bin/env python3
"""Budget-matched synthetic benchmark. Calibration seed 41; holdout seeds 42–44."""
import argparse
import json
from pathlib import Path
from statistics import mean
from event_logger import simulated_trace, select, evaluate


def benchmark():
    cal, _ = simulated_trace(41)
    target = len(select(cal, "lif")[0])
    candidates = []
    for threshold in range(75, 351, 5):
        n = len(select(cal, "delta", delta_threshold=threshold)[0])
        candidates.append((abs(n-target), threshold, n))
    _, threshold, matched = min(candidates)
    modes = [
        ("periodic_4hz", "periodic", {"period": .25}),
        ("matched_delta", "delta", {"delta_threshold": threshold}),
        ("lif", "lif", {}),
    ]
    runs = []
    for seed in range(42,45):
        rows, windows = simulated_trace(seed)
        runs.append({"seed": seed, "results": {label: evaluate(rows, *select(rows, method, **kw), windows)
                     for label, method, kw in modes}})
    avg = {label: {
        "mean_retention_pct": round(mean(r["results"][label]["retention_pct"] for r in runs),2),
        "mean_reduction_pct": round(mean(r["results"][label]["reduction_pct"] for r in runs),2),
        "windows_covered": sum(r["results"][label]["event_windows_at_least_90_pct"] for r in runs),
        "windows_total": sum(r["results"][label]["event_windows_total"] for r in runs),
        "missing_samples_preserved": sum(r["results"][label]["missing_preserved"] for r in runs),
        "missing_samples_total": sum(r["results"][label]["missing_total"] for r in runs),
    } for label, _, _ in modes}
    out = {"source": "SYNTHETIC_20HZ_DIFFERENT_NOISE_SEEDS_SAME_EVENT_PATTERN",
           "calibration": {"seed":41, "lif_kept":target, "delta_threshold_rpm":threshold,
                           "delta_kept":matched, "threshold_grid_rpm":[75,350,5]},
           "runs": runs, "summary":avg,
           "limitation":"Synthetic scenarios with same event pattern; not independent hardware trials. No superiority or physical energy claim."}
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path("budget_matched_results.json"))
    a=p.parse_args()
    with a.out.open("x", encoding="utf-8") as f:
        json.dump(benchmark(),f,indent=2)
        f.write("\n")
    print(json.dumps(benchmark()["summary"],indent=2))
