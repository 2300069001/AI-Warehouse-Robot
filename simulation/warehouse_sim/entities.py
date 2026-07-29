"""Core entities: Robot and Task."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import List, Optional, Tuple

Coord = Tuple[int, int]


class RobotState(Enum):
    IDLE = auto()
    TO_PICKUP = auto()
    TO_DELIVERY = auto()
    TO_CHARGE = auto()
    CHARGING = auto()


class TaskStatus(Enum):
    PENDING = auto()
    ASSIGNED = auto()
    PICKED_UP = auto()
    COMPLETED = auto()


@dataclass
class Task:
    task_id: int
    pickup: Coord
    delivery: Coord
    created_at: int
    assigned_at: Optional[int] = None
    picked_up_at: Optional[int] = None
    completed_at: Optional[int] = None
    status: TaskStatus = TaskStatus.PENDING
    assigned_robot: Optional[int] = None


@dataclass
class Robot:
    robot_id: int
    position: Coord
    battery: float = 100.0
    max_battery: float = 100.0
    state: RobotState = RobotState.IDLE
    path: List[Coord] = field(default_factory=list)
    current_task: Optional[Task] = None
    distance_traveled: int = 0
    tasks_completed: int = 0
    low_battery_threshold: float = 20.0
    blocked_steps: int = 0

    @property
    def is_available(self) -> bool:
        return self.state == RobotState.IDLE and self.battery > self.low_battery_threshold

    @property
    def needs_charging(self) -> bool:
        return self.battery <= self.low_battery_threshold

    def next_step(self) -> Optional[Coord]:
        return self.path[0] if self.path else None

    def advance(self) -> None:
        if self.path:
            self.position = self.path.pop(0)
            self.distance_traveled += 1
