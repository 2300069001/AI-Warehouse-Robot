"""Head-to-head evaluation: greedy nearest-robot baseline vs. the trained
MARL task-allocation policy, on identical simulation length and seeds.

Usage:
    python simulation/compare_baseline_vs_marl.py --episodes 10 --policy models/marl_policy.zip
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from stable_baselines3 import PPO

from simulation.warehouse_sim.envs.marl_task_env import MARLTaskAllocationEnv
from simulation.warehouse_sim.envs.warehouse_env import WarehouseEnv


def run_baseline(seed: int, n_robots: int, total_ticks: int) -> dict:
    env = WarehouseEnv(n_robots=n_robots, seed=seed)
    return env.run(total_ticks)


def run_marl(model: PPO, seed: int, n_robots: int, macro_steps: int, inner_steps: int) -> dict:
    env = MARLTaskAllocationEnv(
        n_robots=n_robots, seed=seed, max_macro_steps=macro_steps, inner_steps=inner_steps
    )
    obs, _ = env.reset(seed=seed)
    for _ in range(macro_steps):
        action, _ = model.predict(obs, deterministic=True)
        obs, reward, terminated, truncated, info = env.step(action)
        if terminated or truncated:
            break
    return env.env.metrics.summary()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--episodes", type=int, default=10)
    parser.add_argument("--robots", type=int, default=6)
    parser.add_argument("--macro-steps", type=int, default=200)
    parser.add_argument("--inner-steps", type=int, default=5)
    parser.add_argument("--policy", type=str, default="models/marl_policy.zip")
    parser.add_argument("--out", type=str, default="research/results/baseline_vs_marl.json")
    args = parser.parse_args()

    total_ticks = args.macro_steps * args.inner_steps
    model = PPO.load(args.policy)

    baseline_runs, marl_runs = [], []
    for ep in range(args.episodes):
        seed = 1000 + ep
        baseline_runs.append(run_baseline(seed, args.robots, total_ticks))
        marl_runs.append(run_marl(model, seed, args.robots, args.macro_steps, args.inner_steps))

    def aggregate(runs, key):
        vals = [r[key] for r in runs]
        return {"mean": float(np.mean(vals)), "std": float(np.std(vals))}

    keys = [
        "tasks_completed", "avg_completion_time", "avg_waiting_time",
        "throughput_per_step", "total_distance", "collisions_avoided",
    ]
    summary = {
        "episodes": args.episodes,
        "ticks_per_episode": total_ticks,
        "baseline_greedy": {k: aggregate(baseline_runs, k) for k in keys},
        "marl_ppo": {k: aggregate(marl_runs, k) for k in keys},
    }

    print(json.dumps(summary, indent=2))
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as f:
        json.dump({"summary": summary, "baseline_runs": baseline_runs, "marl_runs": marl_runs}, f, indent=2)
    print(f"Saved to {args.out}")


if __name__ == "__main__":
    main()
