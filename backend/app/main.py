from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import List

from fastapi import Depends, FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db, init_db
from .models_db import TaskRecord
from .schemas import GridOut, MetricsOut, StateOut
from .simulation_service import simulation_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    simulation_service.start()
    yield
    simulation_service.stop()


app = FastAPI(title="Warehouse Robot Simulation API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/grid", response_model=GridOut)
def get_grid() -> dict:
    return simulation_service.grid_snapshot()


@app.get("/api/state", response_model=StateOut)
def get_state() -> dict:
    return simulation_service.state_snapshot()


@app.get("/api/metrics", response_model=MetricsOut)
def get_metrics() -> dict:
    return simulation_service.env.metrics.summary()


@app.get("/api/tasks/history")
def get_task_history(limit: int = 50, db: Session = Depends(get_db)) -> list:
    rows = db.execute(
        select(TaskRecord).order_by(TaskRecord.completed_at.desc()).limit(limit)
    ).scalars().all()
    return [
        {
            "task_id": r.task_id,
            "robot_id": r.robot_id,
            "pickup": [r.pickup_row, r.pickup_col],
            "delivery": [r.delivery_row, r.delivery_col],
            "completion_time": r.completion_time,
            "waiting_time": r.waiting_time,
            "completed_at": r.completed_at,
        }
        for r in rows
    ]


@app.post("/api/reset")
def reset_simulation(seed: int | None = None) -> dict:
    simulation_service.reset(seed=seed)
    return {"ok": True}


class _ConnectionManager:
    def __init__(self) -> None:
        self.active: List[WebSocket] = []

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket) -> None:
        if ws in self.active:
            self.active.remove(ws)


manager = _ConnectionManager()


@app.websocket("/ws/state")
async def ws_state(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        while True:
            await websocket.send_json(simulation_service.state_snapshot())
            await asyncio.sleep(simulation_service.tick_interval)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
