# AI-Powered Multi-Agent Warehouse Robot Task Allocation and Path Planning

[![Tests](https://img.shields.io/badge/tests-25%20passing-brightgreen)](tests/)
[![Python](https://img.shields.io/badge/python-3.11-blue)](requirements.txt)
[![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

A capstone project simulating an Amazon-Robotics-style automated warehouse: multiple
autonomous mobile robots receive tasks dynamically, coordinate with each other, avoid
collisions, and optimize delivery time and travel distance — plus a MARL task-allocation
policy benchmarked (honestly, including where it loses) against a greedy baseline, SHAP
explainability, demand forecasting, a live dashboard, YOLOv11 perception, and a ROS2
reference architecture.

![Warehouse simulation demo](simulation/demo_output.gif)
*(regenerate with `python simulation/demo.py`)*

## Status — what's actually built and tested vs. what's documented-only

| Phase | What | Status |
|---|---|---|
| 1 | Core grid sim: A*, greedy allocation, collision resolution, battery/charging | ✅ Built, tested (8 tests) |
| 2 | MARL task allocation (PPO), D* Lite, RRT*, baseline-vs-MARL comparison | ✅ Built, tested (5 tests), real (incl. negative) results |
| 3 | FastAPI backend + React/Tailwind live dashboard | ✅ Built, tested (6 tests), verified in-browser |
| 4 | YOLOv11 human/object detection | ✅ Built, tested (2 tests), real inference verified |
| 4 | ROS2 nodes (task exec, battery, perception), Gazebo/Isaac Sim | 📝 Written, **not run** — no ROS2 in this dev environment |
| 5 | SHAP explainability, LSTM/Transformer forecasting (4 tests) | ✅ Built, tested, real numbers |
| 5 | Docker + AWS deployment docs | 📝 Written, **not built/run** — no Docker in this dev environment |
| 6 | Literature survey (18 papers), IEEE paper draft | ✅ Real, web-verified citations |
| 7 | Resume bullets, interview prep | ✅ See `docs/` |

Items marked 📝 are real code/config written to a documented standard but
**not executed** — see [docs/roadmap.md](docs/roadmap.md) for exactly why
(mainly: this development environment has no ROS2/Gazebo/Docker installed)
and what to verify before relying on them.

## Quickstart

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt

# Run the core automated tests
python -m pytest tests/ -v

# Run the simulation and render a GIF + metrics summary
python simulation/demo.py --steps 400 --robots 6 --out simulation/demo_output.gif

# Train the MARL policy and compare against the greedy baseline
python simulation/train_marl.py --timesteps 60000
python simulation/compare_baseline_vs_marl.py --episodes 10

# Backend + dashboard (run each in its own terminal, both stay running)
cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload --port 8001
cd frontend && npm install && npm run dev
# then open http://localhost:5173
```

## Architecture

See [docs/architecture/system_architecture.md](docs/architecture/system_architecture.md)
for the full component diagram (Mermaid) and [docs/roadmap.md](docs/roadmap.md) for
the phase-by-phase build plan.

## Real results (not fabricated — see `research/results/`)

- **Planners:** A* and D* Lite produce identical path lengths (9.14 steps avg, 30
  trials); D* Lite's incremental replan after a new obstacle is demonstrated in
  `tests/test_planners.py`, not just claimed.
- **MARL vs. greedy baseline:** the greedy baseline currently wins (0.165 vs 0.144
  tasks/step) at a 60k-timestep training budget — reported honestly, diagnosed with
  SHAP (the policy under-weights task-distance features), not hidden.
- **Forecasting:** LSTM (MAE 1.04) and Transformer (MAE 1.07) both beat a naive
  persistence baseline (MAE 1.37) on held-out synthetic demand data.

Full writeup: [research/results/README.md](research/results/README.md),
[research/paper/draft.md](research/paper/draft.md) (IEEE-format draft).

## Project layout

```
backend/        FastAPI service — live sim state via REST + WebSocket, SQLite task history
frontend/       React + Tailwind + Recharts live dashboard (digital twin)
robot/          ROS2 node skeletons (untested here) + robot/perception/ (YOLOv11, tested)
simulation/     Core grid sim, planners, MARL env, training/comparison scripts
explainability/ SHAP explanation of the MARL policy's decisions
forecasting/    LSTM/Transformer demand forecasters
models/         Trained MARL policy (marl_policy.zip) + YOLO weights (gitignored)
research/       Literature survey, IEEE paper draft, experiment result JSON
deployment/     Docker Compose, AWS deployment docs (not built/run here)
docs/           Architecture docs, roadmap, resume/interview prep
tests/          25 automated tests (root) + 6 more (backend/tests/)
```

## Docs

- [docs/roadmap.md](docs/roadmap.md) — phase-by-phase plan and honest scope notes
- [docs/architecture/system_architecture.md](docs/architecture/system_architecture.md)
- [docs/resume_bullets.md](docs/resume_bullets.md) — ATS-friendly resume content
- [docs/interview_prep.md](docs/interview_prep.md) — technical/HR/viva/system-design Q&A

## License

MIT — see [LICENSE](LICENSE).
