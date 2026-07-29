"""Train a centralized PPO policy for warehouse task allocation and save it.

Usage:
    python simulation/train_marl.py --timesteps 50000 --out models/marl_policy.zip

This is a CPU-trainable, short-horizon policy meant to demonstrate the
pipeline end-to-end (env -> training -> evaluation -> comparison against the
Phase 1 greedy baseline), not a publication-scale training run. See
simulation/compare_baseline_vs_marl.py for the head-to-head evaluation.
"""

from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stable_baselines3 import PPO
from stable_baselines3.common.monitor import Monitor

from simulation.warehouse_sim.envs.marl_task_env import MARLTaskAllocationEnv


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--timesteps", type=int, default=50_000)
    parser.add_argument("--robots", type=int, default=6)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", type=str, default="models/marl_policy.zip")
    args = parser.parse_args()

    def make_env():
        env = MARLTaskAllocationEnv(n_robots=args.robots, seed=args.seed, max_macro_steps=200)
        return Monitor(env)

    env = make_env()
    model = PPO("MlpPolicy", env, verbose=1, seed=args.seed, n_steps=256, batch_size=64)
    model.learn(total_timesteps=args.timesteps)

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    model.save(args.out)
    print(f"Saved policy to {args.out}")


if __name__ == "__main__":
    main()
