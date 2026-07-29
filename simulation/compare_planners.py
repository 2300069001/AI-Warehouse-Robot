"""Benchmark A*, D* Lite, and RRT* on the same warehouse grid start/goal pairs.

Usage:
    python simulation/compare_planners.py --trials 30 --out research/results/planner_comparison.json
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulation.warehouse_sim.grid import WarehouseGrid
from simulation.warehouse_sim.planners.astar import astar
from simulation.warehouse_sim.planners.dstar_lite import dstar_lite_path
from simulation.warehouse_sim.planners.rrt_star import RRTStar


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=30)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", type=str, default="research/results/planner_comparison.json")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    grid = WarehouseGrid(rows=12, cols=16)
    free_cells = [
        (r, c) for r in range(grid.rows) for c in range(grid.cols) if grid.is_free((r, c))
    ]
    targets = grid.delivery_points + grid.pickup_points

    results = {"astar": [], "dstar_lite": [], "rrt_star": []}

    for _ in range(args.trials):
        start = rng.choice(free_cells)
        goal = rng.choice(targets)
        if start == goal:
            continue

        t0 = time.perf_counter()
        a_path = astar(start, goal, grid.neighbors)
        t_astar = time.perf_counter() - t0
        if a_path is not None:
            results["astar"].append({"steps": len(a_path) - 1, "time_s": t_astar})

        t0 = time.perf_counter()
        d_path = dstar_lite_path(start, goal, grid.neighbors)
        t_dstar = time.perf_counter() - t0
        if d_path is not None:
            results["dstar_lite"].append({"steps": len(d_path) - 1, "time_s": t_dstar})

        t0 = time.perf_counter()
        planner = RRTStar(
            start=(float(start[0]), float(start[1])),
            goal=(float(goal[0]), float(goal[1])),
            bounds=(0, grid.rows - 1, 0, grid.cols - 1),
            obstacles=grid.shelves,
            max_iters=1500,
            seed=rng.randint(0, 1_000_000),
        )
        rrt_path = planner.plan()
        t_rrt = time.perf_counter() - t0
        if rrt_path is not None:
            results["rrt_star"].append(
                {"length_units": planner.path_length(rrt_path), "time_s": t_rrt}
            )

    summary = {}
    for name, trials in results.items():
        if not trials:
            summary[name] = {"success_rate": 0.0}
            continue
        key = "steps" if "steps" in trials[0] else "length_units"
        summary[name] = {
            "success_rate": len(trials) / args.trials,
            f"avg_{key}": sum(t[key] for t in trials) / len(trials),
            "avg_time_s": sum(t["time_s"] for t in trials) / len(trials),
            "n_trials_succeeded": len(trials),
        }

    print(json.dumps(summary, indent=2))
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as f:
        json.dump({"summary": summary, "raw": results}, f, indent=2)
    print(f"Saved to {args.out}")


if __name__ == "__main__":
    main()
