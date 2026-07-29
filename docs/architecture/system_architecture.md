# System Architecture

This describes the **target** full-system architecture. Components marked
**[Phase 1 — built]** exist in this repo today; everything else is planned (see
[../roadmap.md](../roadmap.md)).

## Component overview

```mermaid
graph TB
    subgraph Physical/Sim Layer
        WH[Warehouse Environment<br/>grid / Gazebo / Isaac Sim]
        ROBOTS[Multi-Agent Robots]
        CAM[Camera System]
    end

    subgraph Perception
        YOLO[YOLOv11 Object Detection]
        CV[OpenCV Pipeline]
        SLAM[SLAM]
    end

    subgraph Intelligence
        TM[Task Manager<br/>Phase 1: greedy baseline]
        MARL[MARL Task Allocation Agent]
        PLAN[Path Planner<br/>Phase 1: A star]
        DSTAR[D* Lite / RRT star]
        NAV2[Navigation2 + Collision-Avoidance DRL]
        FORECAST[Demand Forecasting<br/>Transformer / LSTM]
        XAI[Explainable AI<br/>SHAP / LIME]
    end

    subgraph Data
        INV[(Inventory Database<br/>PostgreSQL)]
        CLOUD[(Cloud Database / AWS)]
    end

    subgraph Comms
        ROS2[ROS2 Communication Bus]
    end

    subgraph Application
        API[FastAPI Backend]
        DASH[React + Tailwind Dashboard]
        TWIN[Digital Twin]
    end

    WH --> ROBOTS
    CAM --> YOLO --> CV
    ROBOTS <--> ROS2
    ROS2 --> SLAM --> NAV2
    TM --> MARL --> ROS2
    PLAN --> DSTAR --> NAV2
    NAV2 --> ROBOTS
    FORECAST --> TM
    TM --> XAI
    ROS2 --> API
    INV --> API
    API --> CLOUD
    API --> DASH
    API --> TWIN
    TWIN --> DASH
```

## Phase 1 — implemented subset

```mermaid
graph LR
    GRID[WarehouseGrid<br/>shelves, pickup, delivery, charging]
    TASKMGR[TaskManager<br/>greedy nearest-robot allocation]
    ASTAR[A* Planner]
    ENV[WarehouseEnv<br/>step loop]
    RESOLVER[Fixed-point collision resolver]
    DEADLOCK[Deadlock breaker<br/>sidestep + replan]
    METRICS[MetricsTracker]
    RENDER[Matplotlib renderer]

    GRID --> ENV
    TASKMGR --> ENV
    ASTAR --> TASKMGR
    ASTAR --> ENV
    ENV --> RESOLVER
    ENV --> DEADLOCK
    ENV --> METRICS
    ENV --> RENDER
```

This is the piece under `simulation/warehouse_sim/` today — see the
[README](../../README.md) for what each module does and how to run it.

## Data flow (target system)

1. Camera feeds → YOLOv11 detects obstacles/humans/inventory → published on ROS2.
2. Task Manager (later: MARL policy) reads warehouse state + demand forecast →
   assigns tasks to robots.
3. Each robot's path planner (A* baseline → D* Lite/RRT* for dynamic replanning)
   computes a route; Navigation2 + a DRL collision-avoidance policy execute it.
4. Robot state (position, battery, task) streams back over ROS2 to the backend.
5. FastAPI persists to PostgreSQL and serves the React dashboard / digital twin in
   real time.
6. SHAP/LIME explain individual task-allocation decisions for the dashboard's admin
   panel.

## Database design (planned — Phase 3)

Core tables: `robots`, `tasks`, `shelves`, `inventory_items`, `stations`
(pickup/delivery/charging), `task_events` (audit trail: assigned/picked_up/completed
timestamps), `robot_telemetry` (time-series position/battery). Indexing: `tasks`
indexed on `(status, created_at)` for queue queries; `robot_telemetry` indexed on
`(robot_id, timestamp)` for time-series lookups. Full DDL will live in
`backend/app/models` once the backend is built.
