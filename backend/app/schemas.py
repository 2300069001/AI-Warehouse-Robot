from __future__ import annotations

from typing import List, Optional, Tuple

from pydantic import BaseModel


class RobotOut(BaseModel):
    id: int
    position: Tuple[int, int]
    battery: float
    state: str
    tasks_completed: int
    current_task_id: Optional[int] = None


class TaskOut(BaseModel):
    task_id: int
    pickup: Tuple[int, int]
    delivery: Tuple[int, int]
    status: str
    assigned_robot: Optional[int] = None


class MetricsOut(BaseModel):
    tasks_completed: int
    avg_completion_time: float
    avg_waiting_time: float
    throughput_per_step: float
    total_distance: int
    collisions_avoided: int
    steps: int


class GridOut(BaseModel):
    rows: int
    cols: int
    shelves: List[Tuple[int, int]]
    pickup_points: List[Tuple[int, int]]
    delivery_points: List[Tuple[int, int]]
    charging_points: List[Tuple[int, int]]


class StateOut(BaseModel):
    t: int
    robots: List[RobotOut]
    pending_tasks: List[TaskOut]
    metrics: MetricsOut
