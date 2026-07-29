"""Generate a synthetic task-demand time series with daily seasonality +
noise, using the same per-step coin-flip spawn mechanism as
TaskManager.maybe_spawn_task (a time-varying spawn probability instead of
TaskManager's constant one, to produce a genuinely forecastable seasonal
pattern for the model below to learn). No public warehouse demand dataset
is used here — see forecasting/README.md for real-dataset options for a
future pass.

Usage:
    python forecasting/generate_demand_data.py --steps 20000 --out forecasting/demand_series.csv
"""

from __future__ import annotations

import argparse
import csv
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=20_000)
    parser.add_argument("--period", type=int, default=200, help="steps per simulated 'day'")
    parser.add_argument("--base-rate", type=float, default=0.25)
    parser.add_argument("--amplitude", type=float, default=0.20)
    parser.add_argument("--bucket-size", type=int, default=10)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", type=str, default="forecasting/demand_series.csv")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    pickup_points = [(r, c) for r in range(1, 11) for c in range(1, 15)]
    delivery_points = [(11, 2), (11, 7), (11, 12)]

    counts_per_step = []
    for t in range(args.steps):
        daily_phase = 2 * math.pi * (t % args.period) / args.period
        spawn_prob = max(0.0, args.base_rate + args.amplitude * math.sin(daily_phase))
        # Independent lightweight spawn draw (mirrors TaskManager.maybe_spawn_task's
        # own coin-flip, without needing a full TaskManager/pending-queue instance).
        spawned = 1 if rng.random() < spawn_prob else 0
        counts_per_step.append(spawned)

    buckets = [
        sum(counts_per_step[i : i + args.bucket_size])
        for i in range(0, len(counts_per_step), args.bucket_size)
    ]

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["bucket_index", "task_count"])
        for i, c in enumerate(buckets):
            writer.writerow([i, c])

    print(f"Wrote {len(buckets)} buckets ({args.bucket_size} steps each) to {args.out}")


if __name__ == "__main__":
    main()
