"""Explain the trained MARL task-allocation policy's decisions with SHAP.

The greedy baseline (Phase 1) is already transparent by construction — it
literally is "pick the nearest task," nothing to explain. The MARL policy
(Phase 2) is a neural network, a real black box, which is where
explainability actually adds value: this script answers "why did the
policy choose this task for this robot?" in terms of the joint observation
(all robots' battery/idle/candidate-task features).

Usage:
    python explainability/shap_task_allocation.py --robot-index 0 --instances 3
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import shap
import torch
from stable_baselines3 import PPO

from simulation.warehouse_sim.envs.marl_task_env import MARLTaskAllocationEnv


def feature_names(n_robots: int, k: int) -> list:
    per_robot = ["battery", "is_idle"] + [
        f"cand{j}_{ax}" for j in range(k) for ax in ("dx", "dy", "dist")
    ]
    return [f"r{i}_{name}" for i in range(n_robots) for name in per_robot]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--policy", type=str, default="models/marl_policy.zip")
    parser.add_argument("--robot-index", type=int, default=0)
    parser.add_argument("--background", type=int, default=20)
    parser.add_argument("--instances", type=int, default=3)
    parser.add_argument("--nsamples", type=int, default=100)
    parser.add_argument("--out", type=str, default="research/results/shap_explanations.json")
    args = parser.parse_args()

    model = PPO.load(args.policy)
    env = MARLTaskAllocationEnv(n_robots=6, seed=123, max_macro_steps=200)
    obs, _ = env.reset(seed=123)

    buffer = []
    for _ in range(120):
        action, _ = model.predict(obs, deterministic=True)
        obs, _, terminated, truncated, _ = env.step(action)
        buffer.append(obs.copy())
        if terminated or truncated:
            obs, _ = env.reset()
    buffer = np.array(buffer)

    rng = np.random.default_rng(0)
    idx = rng.choice(len(buffer), size=args.background + args.instances, replace=False)
    background = buffer[idx[: args.background]]
    to_explain = buffer[idx[args.background :]]

    names = feature_names(env.n_robots, env.k)
    n_actions = env.k + 1

    def predict_fn(obs_batch: np.ndarray) -> np.ndarray:
        obs_tensor = torch.as_tensor(obs_batch, dtype=torch.float32)
        with torch.no_grad():
            dist = model.policy.get_distribution(obs_tensor)
            probs = dist.distribution[args.robot_index].probs.cpu().numpy()
        return probs

    print(f"Explaining robot {args.robot_index}'s task-choice policy "
          f"({args.instances} instances, {args.background}-sample background, "
          f"nsamples={args.nsamples})...")
    explainer = shap.KernelExplainer(predict_fn, background)
    shap_values = explainer.shap_values(to_explain, nsamples=args.nsamples, silent=True)

    results = []
    for i in range(len(to_explain)):
        probs = predict_fn(to_explain[i : i + 1])[0]
        chosen_action = int(np.argmax(probs))
        if isinstance(shap_values, list):
            # Older SHAP API: list of (n_instances, n_features) arrays, one per output class.
            sv_for_chosen = shap_values[chosen_action][i, :]
        else:
            # Current SHAP API: single ndarray shaped (n_instances, n_features, n_outputs).
            sv_for_chosen = shap_values[i, :, chosen_action]
        top = sorted(zip(names, sv_for_chosen), key=lambda x: -abs(x[1]))[:8]

        print(f"\nInstance {i}: chosen action = {chosen_action} "
              f"({'wait' if chosen_action == env.k else f'take candidate {chosen_action}'}), "
              f"prob={probs[chosen_action]:.3f}")
        for name, val in top:
            print(f"    {name:15s} shap={val:+.4f}")

        results.append({
            "instance": i,
            "chosen_action": chosen_action,
            "action_prob": float(probs[chosen_action]),
            "top_features": [{"feature": n, "shap_value": float(v)} for n, v in top],
        })

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as f:
        json.dump({"robot_index": args.robot_index, "results": results}, f, indent=2)
    print(f"\nSaved to {args.out}")


if __name__ == "__main__":
    main()
