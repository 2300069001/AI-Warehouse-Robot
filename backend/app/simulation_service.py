"""Runs WarehouseEnv continuously in a background thread and exposes a
thread-safe snapshot for the API layer. Completed tasks are persisted to the
DB as they finish (audit trail); live robot/task state stays in memory since
it's read many times per second and doesn't need durability."""

from __future__ import annotations

import sys
import threading
import time
from pathlib import Path
from typing import Dict, List, Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from simulation.warehouse_sim.envs.warehouse_env import WarehouseEnv  # noqa: E402

from .database import SessionLocal  # noqa: E402
from .models_db import TaskRecord  # noqa: E402


class SimulationService:
    def __init__(self, n_robots: int = 6, tick_interval: float = 0.3, seed: int = 42) -> None:
        self.n_robots = n_robots
        self.seed = seed
        self.tick_interval = tick_interval
        self.env = WarehouseEnv(n_robots=n_robots, seed=seed)
        self._lock = threading.RLock()
        self._persisted_count = 0
        self._thread: Optional[threading.Thread] = None
        self._running = False

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=2.0)

    def reset(self, seed: Optional[int] = None) -> None:
        with self._lock:
            self.env.reset(seed=seed if seed is not None else self.seed)
            self._persisted_count = 0

    def _loop(self) -> None:
        while self._running:
            with self._lock:
                self.env.step()
                self._persist_new_completions()
            time.sleep(self.tick_interval)

    def _persist_new_completions(self) -> None:
        completed = self.env.metrics.completed_tasks
        new = completed[self._persisted_count :]
        if not new:
            return
        db = SessionLocal()
        try:
            for task in new:
                db.add(
                    TaskRecord(
                        task_id=task.task_id,
                        robot_id=task.assigned_robot if task.assigned_robot is not None else -1,
                        pickup_row=task.pickup[0],
                        pickup_col=task.pickup[1],
                        delivery_row=task.delivery[0],
                        delivery_col=task.delivery[1],
                        created_at=task.created_at,
                        assigned_at=task.assigned_at or 0,
                        picked_up_at=task.picked_up_at or 0,
                        completed_at=task.completed_at or 0,
                        completion_time=(task.completed_at - task.created_at)
                        if task.completed_at
                        else 0,
                        waiting_time=(task.assigned_at - task.created_at)
                        if task.assigned_at
                        else 0,
                    )
                )
            db.commit()
        finally:
            db.close()
        self._persisted_count = len(completed)

    # ------------------------------------------------------------------ #
    def grid_snapshot(self) -> Dict:
        g = self.env.grid
        return {
            "rows": g.rows,
            "cols": g.cols,
            "shelves": sorted(g.shelves),
            "pickup_points": g.pickup_points,
            "delivery_points": g.delivery_points,
            "charging_points": g.charging_points,
        }

    def state_snapshot(self) -> Dict:
        with self._lock:
            robots = [
                {
                    "id": r.robot_id,
                    "position": r.position,
                    "battery": round(r.battery, 1),
                    "state": r.state.name,
                    "tasks_completed": r.tasks_completed,
                    "current_task_id": r.current_task.task_id if r.current_task else None,
                }
                for r in self.env.robots
            ]
            pending_tasks: List[Dict] = [
                {
                    "task_id": t.task_id,
                    "pickup": t.pickup,
                    "delivery": t.delivery,
                    "status": t.status.name,
                    "assigned_robot": t.assigned_robot,
                }
                for t in self.env.task_manager.pending
            ]
            metrics = self.env.metrics.summary()
            return {
                "t": self.env.t,
                "robots": robots,
                "pending_tasks": pending_tasks,
                "metrics": metrics,
            }


simulation_service = SimulationService()
