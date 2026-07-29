"""Task generation and allocation.

Ships with a greedy nearest-robot baseline allocator. This is the baseline
that later Multi-Agent Reinforcement Learning (MARL) task-allocation policies
(Phase 2) are benchmarked against.
"""

from __future__ import annotations

import random
from typing import List, Optional, Tuple

from .entities import Robot, Task, TaskStatus

Coord = Tuple[int, int]


class TaskManager:
    def __init__(
        self,
        pickup_points: List[Coord],
        delivery_points: List[Coord],
        spawn_probability: float = 0.3,
        max_pending: int = 20,
        rng: Optional[random.Random] = None,
    ) -> None:
        self.pickup_points = pickup_points
        self.delivery_points = delivery_points
        self.spawn_probability = spawn_probability
        self.max_pending = max_pending
        self.rng = rng or random.Random()

        self._next_task_id = 0
        self.pending: List[Task] = []
        self.all_tasks: List[Task] = []

    def maybe_spawn_task(self, t: int) -> Optional[Task]:
        if len(self.pending) >= self.max_pending:
            return None
        if self.rng.random() > self.spawn_probability:
            return None

        pickup = self.rng.choice(self.pickup_points)
        delivery = self.rng.choice(self.delivery_points)
        task = Task(task_id=self._next_task_id, pickup=pickup, delivery=delivery, created_at=t)
        self._next_task_id += 1
        self.pending.append(task)
        self.all_tasks.append(task)
        return task

    def allocate(self, robots: List[Robot], t: int, distance_fn) -> List[Tuple[Robot, Task]]:
        """Greedy nearest-robot-to-task assignment for all currently idle,
        available robots against the pending queue. distance_fn(a, b) should
        return a comparable cost (Manhattan distance is sufficient)."""
        assignments: List[Tuple[Robot, Task]] = []
        available = [r for r in robots if r.is_available]
        if not available or not self.pending:
            return assignments

        remaining_tasks = list(self.pending)
        for robot in available:
            if not remaining_tasks:
                break
            best_task = min(remaining_tasks, key=lambda tk: distance_fn(robot.position, tk.pickup))
            remaining_tasks.remove(best_task)
            best_task.assigned_at = t
            best_task.assigned_robot = robot.robot_id
            best_task.status = TaskStatus.ASSIGNED
            assignments.append((robot, best_task))

        assigned_ids = {tk.task_id for _, tk in assignments}
        self.pending = [tk for tk in self.pending if tk.task_id not in assigned_ids]
        return assignments
