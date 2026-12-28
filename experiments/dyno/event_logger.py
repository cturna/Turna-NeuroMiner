#!/usr/bin/env python3
"""Offline RC540 RPM event-logging experiment; never controls hardware.

All raw data must remain archived separately. This module selects additional
display/report samples; it is NOT a fault detector, speed limiter or interlock.
"""
import argparse
import csv
import json
import math
import random
from pathlib import Path


def simulated_trace(seed=42, noise_rpm=25):
    """20 Hz synthetic samples with known transitions, impulses and missing data."""
    rng = random.Random(seed)
    windows = [
        ("up_ramp", 10, 12), ("down_ramp", 35, 36),
        ("one_sample_spike", 50.25, 50.25),
        ("oscillation", 75, 79), ("slow_ramp", 95, 98),
        ("missing_signal", 108, 108.45),
    ]
    rows = []
    for i in range(120 * 20):
        t = i / 20
        if t < 10:
            rpm = 6000
        elif t < 12:
            rpm = 6000 + (t - 10) * 7000
        elif t < 35:
            rpm = 20000
        elif t < 36:
            rpm = 20000 - (t - 35) * 8000
        elif t < 95:
            rpm = 12000
        elif t < 98:
            rpm = 12000 - (t - 95) * 2000
        else:
            rpm = 6000
        if i == 1005:
            rpm += 4500
        if 75 <= t <= 79:
            rpm += 1800 * math.sin(2 * math.pi * 3 * (t - 75))
        rpm += rng.gauss(0, noise_rpm)
        rows.append((t, None if 108 <= t <= 108.45 else round(rpm, 2)))
    return rows, windows


def validate(rows):
    prev = -math.inf
    for t, rpm in rows:
        if not math.isfinite(t) or t <= prev:
            raise ValueError("CSV timestamps must be finite and strictly increasing")
        if rpm is not None and (not math.isfinite(rpm) or rpm < 0):
            raise ValueError("RPM must be nonnegative and finite, or blank")
        prev = t
    if len(rows) < 2:
        raise ValueError("At least two samples required")


def read_csv(path):
    with open(path, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not {"t_s", "rpm"} <= set(reader.fieldnames):
            raise ValueError("Required CSV columns: t_s,rpm (blank rpm = invalid)")
        rows = [(float(r["t_s"]), float(r["rpm"]) if r["rpm"].strip() else None)
                for r in reader]
    validate(rows)
    return rows


def write_csv(path, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(["t_s", "rpm"])
        w.writerows(rows)


def select(rows, method, *, period=0.5, pre=0.25, post=0.50,
           delta_threshold=300, lif_scale=350, leak_tau=0.22):
    """Select timestamped preview records, always preserving invalid samples.

    LIF-inspired trigger accumulates absolute RPM deltas with exponential
    leakage. It is not a calibrated biological model. Both event methods
    use the same context and heartbeat. Raw source remains unchanged.
    """
    validate(rows)
    if method not in ("periodic", "delta", "lif"):
        raise ValueError("Unknown selector")
    if min(period, delta_threshold, lif_scale, leak_tau) <= 0 or min(pre, post) < 0:
        raise ValueError("Invalid selector settings")
    selected = set()
    triggers = []
    next_time = rows[0][0]
    prev_t, prev_rpm = rows[0]
    membrane = 0.0
    import bisect
    times = [r[0] for r in rows]

    def context(i):
        t = times[i]
        lo = bisect.bisect_left(times, t - pre - 1e-9)
        hi = bisect.bisect_right(times, t + post + 1e-9)
        selected.update(range(lo, hi))

    for i, (t, rpm) in enumerate(rows):
        if t + 1e-9 >= next_time or i == len(rows) - 1:
            selected.add(i)
            next_time = t + period
        if rpm is None or prev_rpm is None:
            # Missing input and its boundary are not interpreted as zero RPM.
            selected.add(i)
            if i:
                selected.add(i - 1)
            membrane = 0.0
        elif i and method != "periodic":
            delta = abs(rpm - prev_rpm)
            if method == "delta":
                fire = delta >= delta_threshold
            else:
                membrane = math.exp(-(t - prev_t) / leak_tau) * membrane + delta / lif_scale
                fire = membrane >= 1.0
                if fire:
                    membrane = 0.0
            if fire:
                triggers.append(i)
                context(i)
        prev_t, prev_rpm = t, rpm
    return sorted(selected), triggers


def evaluate(rows, kept, triggers, windows=None):
    k = set(kept)
    out = {"raw_samples": len(rows), "kept_samples": len(kept),
           "retention_pct": round(100 * len(kept) / len(rows), 2),
           "reduction_pct": round(100 * (1 - len(kept) / len(rows)), 2),
           "triggers": len(triggers),
           "missing_preserved": sum(rows[i][1] is None for i in kept),
           "missing_total": sum(rpm is None for _, rpm in rows)}
    if windows:
        detail = {}
        for name, a, b in windows:
            ids = {i for i, (t, _) in enumerate(rows) if a - 1e-9 <= t <= b + 1e-9}
            detail[name] = round(100 * len(ids & k) / len(ids), 2)
        out["event_retention_pct"] = detail
        out["event_windows_at_least_90_pct"] = sum(x >= 90 for x in detail.values())
        out["event_windows_total"] = len(detail)
    return out


def run(rows, windows=None):
    return {method: evaluate(rows, *select(rows, method), windows)
            for method in ("periodic", "delta", "lif")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="Real or replay CSV with t_s,rpm columns")
    parser.add_argument("--out", type=Path, default=Path("result.json"))
    parser.add_argument("--export-prefix", type=Path, help="Write raw and selected CSVs (new files only)")
    args = parser.parse_args()
    rows, windows = (read_csv(args.csv), None) if args.csv else simulated_trace()
    result = {"source": "USER_CSV_UNVALIDATED" if args.csv else "SYNTHETIC_20HZ_SEED42",
              "methods": run(rows, windows),
              "limitations": "Offline preview only; not a calibrated sensor or safety control."}
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    if args.export_prefix:
        for mode, samples in [("raw", rows)] + [(m, [rows[i] for i in select(rows, m)[0]]) for m in ("periodic", "delta", "lif")]:
            p = args.export_prefix.with_name(args.export_prefix.name + "_" + mode + ".csv")
            if p.exists():
                raise FileExistsError(p)
            write_csv(p, samples)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
