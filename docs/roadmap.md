# Roadmap

Maps the full 20-part project scope to build phases. Status reflects what
was actually built and verified in this repo, not aspirational.

## Phase 1 — Core simulation engine ✅ DONE

Warehouse grid, A* planning, greedy task allocation baseline, collision-free
multi-robot movement, battery/charging, metrics, GIF renderer. 8 tests
(`tests/test_warehouse_env.py`).

## Phase 2 — Reinforcement learning + advanced planning ✅ DONE

- `WarehouseEnv` wrapped in a Gymnasium-compatible MARL env
  (`simulation/warehouse_sim/envs/marl_task_env.py`) — centralized PPO
  policy over a joint action space, not PettingZoo/GNN (see the paper
  draft's methodology section for why).
- MARL policy trained (60k timesteps) and compared against the greedy
  baseline under identical conditions — **honest result: the baseline
  currently wins**, diagnosed with SHAP in Phase 5.
- D* Lite and RRT* implemented alongside A*, benchmarked
  (`simulation/compare_planners.py`), with a real incremental-replan test.
- 5 tests (`tests/test_planners.py`).
- **Not done:** Deep-RL collision avoidance as an alternative to the
  fixed-point resolver, and a standalone GA/PSO task-batch optimizer —
  both still open, see the paper draft's future-work section.

## Phase 3 — Backend, dashboard, database ✅ DONE

- FastAPI backend (`backend/`): REST + WebSocket, SQLite for local dev
  (Postgres supported via `DATABASE_URL`, wired into `docker-compose.yml`,
  but not run against a real Postgres in this dev environment — no
  `psql` installed here).
- React + Tailwind + Recharts dashboard (`frontend/`): live map, robot/
  battery status, task queue, KPI tiles, throughput chart. Verified
  running in-browser against the live backend (no console/network errors).
- 6 backend tests (`backend/tests/test_api.py`).
- **Not done:** a full ER-diagram-backed multi-table schema (only
  `TaskRecord` exists — robots/stations/inventory are in-memory, not
  persisted) and an admin panel.

## Phase 4 — Perception + ROS2/Gazebo — PARTIAL

- YOLOv11 human/object detection ✅ built, tested, verified with real
  inference (`robot/perception/`, 2 tests). Pretrained COCO weights only —
  no warehouse-specific fine-tuning (no labeled warehouse dataset used).
- ROS2 node skeletons (task executor, battery monitor, perception) 📝
  **written, not run** — this development environment has no ROS2
  install; see `robot/README.md` for exactly what's unverified and how to
  actually build/run it.
- Gazebo / NVIDIA Isaac Sim — **not started**. Needs a Linux/WSL2 GPU
  environment this sandbox doesn't have.

## Phase 5 — Explainability, forecasting, deployment ✅ DONE (code) / 📝 PARTIAL (deployment)

- SHAP explanation of the MARL policy's task-choice decisions ✅ real run,
  surfaced a concrete diagnostic (see `research/results/README.md`).
  LIME was not additionally implemented — SHAP alone was sufficient to
  produce an actionable finding.
- LSTM + Transformer demand forecasters ✅ trained, tested, beat a naive
  baseline on held-out data (4 tests, `tests/test_forecaster.py`).
- Dockerfiles + `docker-compose.yml` + AWS deployment docs 📝 **written,
  not built or run** — no Docker installed in this environment, and no
  real AWS deployment was performed (per this session's safety rules,
  real cloud infrastructure changes need your explicit action, not mine).

## Phase 6 — Research + publication ✅ DONE

- Literature survey: 18 papers (2023–2026), found and verified via live
  web search — see [research/literature/survey.md](../research/literature/survey.md).
- IEEE-format paper draft (Markdown, port to `IEEEtran.cls` before
  submission) using this repo's own real experiment numbers as the
  Results section — see [research/paper/draft.md](../research/paper/draft.md).

## Phase 7 — Packaging for placements/GitHub ✅ DONE

- README with status table, real results, architecture links, demo GIF.
- MIT license.
- [docs/resume_bullets.md](resume_bullets.md), [docs/interview_prep.md](interview_prep.md).

---

## What's genuinely left, if you want to keep going

1. **Close the MARL-vs-baseline gap** — the paper draft's Section VI lists
   concrete, specific next steps (reward shaping, attention-based
   candidate encoding, congestion-aware observations), not vague ones.
2. **Fine-tune YOLO on a real warehouse dataset** (SKU-110K or LOCO — see
   `robot/perception/README.md`) instead of pretrained COCO classes.
3. **Actually build and run** the Docker images and ROS2 package on a
   machine that has Docker/ROS2 installed, and fix whatever the first
   real build reveals (there will be something — there always is).
4. **Gazebo/Isaac Sim world** matching the grid layout, to bridge the fast
   grid sim and a physics-accurate one.
