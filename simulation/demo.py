"""Runnable demo: simulate the baseline warehouse env and save a GIF + metrics.

Usage:
    python simulation/demo.py --steps 200 --robots 6 --out demo.gif
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import imageio.v2 as imageio
import matplotlib.pyplot as plt

from simulation.warehouse_sim.envs.warehouse_env import WarehouseEnv
from simulation.warehouse_sim.render import render_rgb_array


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=200)
    parser.add_argument("--robots", type=int, default=6)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=str, default="simulation/demo_output.gif")
    parser.add_argument("--frame-every", type=int, default=2)
    args = parser.parse_args()

    env = WarehouseEnv(n_robots=args.robots, seed=args.seed)

    fig = plt.figure(figsize=(8, 6))
    frames = []
    for step in range(args.steps):
        env.step()
        if step % args.frame_every == 0:
            frames.append(render_rgb_array(env, fig=fig))
    plt.close(fig)

    summary = env.metrics.summary()
    print(json.dumps(summary, indent=2))

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    imageio.mimsave(args.out, frames, fps=10)
    print(f"Saved animation to {args.out}")

    metrics_path = os.path.splitext(args.out)[0] + "_metrics.json"
    with open(metrics_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"Saved metrics to {metrics_path}")


if __name__ == "__main__":
    main()
