"""Simulation-wide performance metrics.

Tracks the metrics needed to evaluate and compare allocation/planning
strategies later (baseline greedy vs. MARL, A* vs. D* Lite, etc.):
task completion time, waiting time, throughput, distance/energy, collisions
avoided.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from .entities import Task


@dataclass
class MetricsTracker:
    completed_tasks: List[Task] = field(default_factory=list)
    collisions_avoided: int = 0
    total_distance: int = 0
    steps: int = 0

    def record_step(self, distance_this_step: int, collisions_this_step: int) -> None:
        self.steps += 1
        self.total_distance += distance_this_step
        self.collisions_avoided += collisions_this_step

    def record_completion(self, task: Task) -> None:
        self.completed_tasks.append(task)

    def summary(self) -> Dict[str, float]:
        n = len(self.completed_tasks)
        if n == 0:
            return {
                "tasks_completed": 0,
                "avg_completion_time": 0.0,
                "avg_waiting_time": 0.0,
                "throughput_per_step": 0.0,
                "total_distance": self.total_distance,
                "collisions_avoided": self.collisions_avoided,
                "steps": self.steps,
            }

        completion_times = [
            (t.completed_at - t.created_at) for t in self.completed_tasks if t.completed_at is not None
        ]
        waiting_times = [
            (t.assigned_at - t.created_at)
            for t in self.completed_tasks
            if t.assigned_at is not None
        ]

        return {
            "tasks_completed": n,
            "avg_completion_time": sum(completion_times) / n,
            "avg_waiting_time": sum(waiting_times) / n if waiting_times else 0.0,
            "throughput_per_step": n / self.steps if self.steps else 0.0,
            "total_distance": self.total_distance,
            "collisions_avoided": self.collisions_avoided,
            "steps": self.steps,
        }
