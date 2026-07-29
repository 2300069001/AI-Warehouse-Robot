"""Centralized MARL task-allocation environment (Gymnasium API).

Scope: this environment learns *task allocation* — which pending task each
idle robot should take — as a drop-in replacement for TaskManager's greedy
nearest-task baseline. Low-level movement, collision avoidance, deadlock
recovery, and battery/charging are unchanged (still the deterministic
WarehouseEnv machinery from Phase 1); only the assignment decision is
learned. This keeps the RL problem small enough to train on CPU in minutes
while still being a genuine multi-agent decision: every robot's allocation
choice affects which tasks are available to every other robot next step.

Design notes (why this shape, not PettingZoo):
- The project's stated stack is PyTorch + Stable-Baselines3 (no PettingZoo/
  SuperSuit listed), so we use a single centralized policy over a joint
  MultiDiscrete action space (one discrete choice per robot) — a standard,
  simpler MARL simplification for small, fixed robot counts, trainable
  directly with SB3 PPO without extra multi-agent plumbing.
- Decisions are macro-steps: the policy picks allocations, then the
  environment runs `inner_steps` low-level ticks (movement/collision/
  battery/arrivals) before the policy decides again. This matches how task
  allocation actually operates (assign, then let robots travel) and keeps
  episodes short enough to train quickly.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import gymnasium as gym
import numpy as np

from ..entities import Task
from .warehouse_env import WarehouseEnv, manhattan

Coord = Tuple[int, int]


class MARLTaskAllocationEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(
        self,
        n_robots: int = 6,
        k_candidates: int = 4,
        inner_steps: int = 5,
        max_macro_steps: int = 200,
        seed: Optional[int] = None,
        **env_kwargs,
    ) -> None:
        super().__init__()
        self.n_robots = n_robots
        self.k = k_candidates
        self.inner_steps = inner_steps
        self.max_macro_steps = max_macro_steps
        self._seed = seed
        self.env = WarehouseEnv(n_robots=n_robots, seed=seed, **env_kwargs)

        self._norm = float(self.env.rows + self.env.cols)
        self.per_robot_dim = 2 + self.k * 3  # [battery, is_idle] + k*(dx, dy, dist)
        self.observation_space = gym.spaces.Box(
            low=-1.0, high=1.0, shape=(n_robots * self.per_robot_dim,), dtype=np.float32
        )
        self.action_space = gym.spaces.MultiDiscrete([self.k + 1] * n_robots)

        self.macro_t = 0
        self._last_candidates: List[List[Task]] = []

    # ------------------------------------------------------------------ #
    def reset(self, *, seed: Optional[int] = None, options: Optional[Dict] = None):
        self.env.reset(seed=seed if seed is not None else self._seed)
        self.macro_t = 0
        obs = self._obs()
        return obs, {}

    def step(self, action: np.ndarray):
        candidates_per_robot = self._candidate_tasks()

        for i, robot in enumerate(self.env.robots):
            if not robot.is_available:
                continue
            choice = int(action[i])
            cands = candidates_per_robot[i]
            if choice < len(cands):
                self.env.assign_task(robot, cands[choice])

        tasks_before = len(self.env.metrics.completed_tasks)
        dist_before = self.env.metrics.total_distance
        collisions_before = self.env.metrics.collisions_avoided

        for _ in range(self.inner_steps):
            self.env.tick(allocate=False)

        tasks_done = len(self.env.metrics.completed_tasks) - tasks_before
        dist_used = self.env.metrics.total_distance - dist_before
        collisions = self.env.metrics.collisions_avoided - collisions_before

        reward = float(tasks_done) - 0.001 * dist_used - 0.001 * collisions

        self.macro_t += 1
        terminated = False
        truncated = self.macro_t >= self.max_macro_steps
        info = {"tasks_done": tasks_done, "distance_used": dist_used, "collisions": collisions}
        return self._obs(), reward, terminated, truncated, info

    # ------------------------------------------------------------------ #
    def _candidate_tasks(self) -> List[List[Task]]:
        """For each robot, its k nearest pending tasks by pickup distance
        (ties broken by task_id for determinism). Recomputed every macro
        step since the pending queue changes."""
        pending = self.env.task_manager.pending
        result = []
        for robot in self.env.robots:
            ranked = sorted(
                pending, key=lambda tk: (manhattan(robot.position, tk.pickup), tk.task_id)
            )
            result.append(ranked[: self.k])
        self._last_candidates = result
        return result

    def _obs(self) -> np.ndarray:
        candidates_per_robot = self._candidate_tasks()
        feats = np.zeros((self.n_robots, self.per_robot_dim), dtype=np.float32)
        for i, robot in enumerate(self.env.robots):
            feats[i, 0] = robot.battery / robot.max_battery
            feats[i, 1] = 1.0 if robot.is_available else 0.0
            for j, task in enumerate(candidates_per_robot[i]):
                dx = (task.pickup[0] - robot.position[0]) / self._norm
                dy = (task.pickup[1] - robot.position[1]) / self._norm
                dist = manhattan(robot.position, task.pickup) / self._norm
                base = 2 + j * 3
                feats[i, base] = dx
                feats[i, base + 1] = dy
                feats[i, base + 2] = dist
        return feats.reshape(-1)
