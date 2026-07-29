"""SQLAlchemy ORM models. Only completed-task history is persisted here —
live robot/task-queue state lives in memory in SimulationService (it changes
many times per second and doesn't need durability; the audit trail of
*completed* tasks does)."""

from __future__ import annotations

from sqlalchemy import Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class TaskRecord(Base):
    __tablename__ = "task_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_id: Mapped[int] = mapped_column(Integer, index=True)
    robot_id: Mapped[int] = mapped_column(Integer, index=True)
    pickup_row: Mapped[int] = mapped_column(Integer)
    pickup_col: Mapped[int] = mapped_column(Integer)
    delivery_row: Mapped[int] = mapped_column(Integer)
    delivery_col: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[int] = mapped_column(Integer)
    assigned_at: Mapped[int] = mapped_column(Integer)
    picked_up_at: Mapped[int] = mapped_column(Integer)
    completed_at: Mapped[int] = mapped_column(Integer)
    completion_time: Mapped[int] = mapped_column(Integer)
    waiting_time: Mapped[int] = mapped_column(Integer)
