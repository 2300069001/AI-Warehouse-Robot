# Roadmap

Maps the full 20-part project scope to build phases. Each future phase should be
its own session/pass: implement, test, then move on — not all-at-once.

## Phase 1 — Core simulation engine (DONE)

- Warehouse grid, A* planning, greedy task allocation baseline, collision-free
  multi-robot movement, battery/charging, metrics, GIF renderer.
- 8 automated tests passing (`tests/test_warehouse_env.py`).
- Covers requirement #6 (warehouse features) and #13 (performance metrics) at a
  baseline level; the grid/env/metrics are the substrate everything else plugs into.

## Phase 2 — Reinforcement learning + advanced planning (~2-3 weeks)

- Wrap `WarehouseEnv` in a Gymnasium/PettingZoo-compatible API.
- Train a MARL task-allocation policy (Stable-Baselines3 / PettingZoo) and compare
  against the Phase 1 greedy baseline on the metrics already tracked.
- Implement D* Lite (dynamic replanning) and RRT* as alternatives to A*; compare.
- Deep-RL collision avoidance policy as an alternative to the fixed-point resolver.
- Genetic Algorithm / PSO for task-batch optimization.
- Covers requirement #5 (AI algorithms), #12 (model training).

## Phase 3 — Backend, dashboard, database (~2 weeks)

- FastAPI service exposing robot/task/inventory state.
- PostgreSQL schema + migrations (ER diagram in
  [architecture/system_architecture.md](architecture/system_architecture.md)).
- React + Tailwind dashboard: live map, robot status, task queue, heat maps,
  performance graphs, admin panel.
- Covers requirements #8 (dashboard), #9 (database design), #7 (digital twin, partial
  — real-time positions/heatmaps once telemetry streaming exists).

## Phase 4 — Perception + ROS2/Gazebo (~2-3 weeks)

- YOLOv11 object/human detection over the camera feed (real or simulated).
- ROS2 packages: SLAM, Navigation2, robot-side task execution.
- Gazebo (and optionally NVIDIA Isaac Sim) world matching the Phase 1 grid layout,
  so the same task-allocation/planning logic drives both the fast grid sim and the
  physics sim.
- Covers requirements #3 (architecture realized), #6 (human detection, emergency
  stop, robot health monitoring).

## Phase 5 — Explainability, forecasting, deployment (~1-2 weeks)

- SHAP/LIME explanations for task-allocation decisions, surfaced on the dashboard.
- Transformer/LSTM demand forecasting feeding the task manager.
- Dockerize backend/frontend/robot services; AWS deployment.
- Covers requirements #5 (XAI, forecasting), deployment.

## Phase 6 — Research + publication (ongoing alongside the above)

- Literature survey: 15-20 papers, **web-searched and verified**, not fabricated
  from memory — see [research/literature/](../research/literature/).
- Novel contribution writeup (candidate: hybrid MARL + traffic-aware dynamic
  replanning, benchmarked against the Phase 1/2 baselines this repo already
  produces numbers for).
- IEEE-format paper draft using the Phase 2 experiment results as the Results
  section.

## Phase 7 — Packaging for placements/GitHub

- Polished README with architecture images and a recorded demo GIF (Phase 1's
  `simulation/demo_output.gif` is the first draft).
- Resume bullets, ATS-friendly project description.
- Interview-question prep (technical, HR, viva, system design).

---

**Why phased, not all-at-once:** the original request asks for research-grade
citations, a trained RL policy, a working ROS2/Gazebo stack, a deployed dashboard,
and an IEEE paper in one pass. Each of those needs its own verification step
(real papers looked up, RL actually trained and evaluated, code actually run) to be
trustworthy — bundling them would mean shipping unverified claims. Phase 1's own
build surfaced four real bugs (a broken collision resolver, an infinite deadlock, an
oscillation loop, and a GIF-rendering bug) that only showed up by actually running
the simulation for hundreds of steps — the same discipline applies to every later
phase.
