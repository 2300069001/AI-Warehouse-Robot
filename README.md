# AI-Powered Multi-Agent Warehouse Robot Task Allocation and Path Planning

A capstone project simulating an Amazon-Robotics-style automated warehouse: multiple
autonomous mobile robots receive tasks dynamically, coordinate with each other, avoid
collisions, and optimize delivery time and travel distance. Built in phases — see
[docs/roadmap.md](docs/roadmap.md) for what's implemented vs. planned.

## Status

**Phase 1 (this repo, today): core multi-robot simulation engine — implemented and tested.**
Greedy nearest-robot task allocation, A* path planning, deadlock-free collision
avoidance, and battery/charging management, all runnable and covered by automated
tests. Everything else in the full project vision (MARL, ROS2/Gazebo, YOLO, the
FastAPI/React dashboard, the IEEE paper, etc.) is scoped in the roadmap but not yet
built — later phases replace and extend this engine rather than starting over.

## Quickstart

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt

# Run the automated tests
python -m pytest tests/ -v

# Run the simulation and render a GIF + metrics summary
python simulation/demo.py --steps 400 --robots 6 --out simulation/demo_output.gif
```

## What's actually running right now

`simulation/warehouse_sim/` is a self-contained, dependency-light multi-robot
simulation:

- **Grid** ([grid.py](simulation/warehouse_sim/grid.py)) — Kiva-style shelf layout with
  aisles, pickup points, delivery stations, and charging stations, generated
  procedurally.
- **A\* planner** ([planners/astar.py](simulation/warehouse_sim/planners/astar.py)) —
  4-connected shortest-path planning around shelves.
- **Task manager** ([task_manager.py](simulation/warehouse_sim/task_manager.py)) —
  spawns pickup→delivery tasks and greedily assigns each idle robot to its nearest
  pending task. This is the **baseline** that a later MARL allocator is benchmarked
  against.
- **Environment** ([envs/warehouse_env.py](simulation/warehouse_sim/envs/warehouse_env.py)) —
  the simulation loop: task allocation, battery-aware charging dispatch, a
  fixed-point multi-robot collision resolver (provably no two robots ever occupy the
  same cell in the same step — see the tests), and a deadlock-breaking
  sidestep-and-replan heuristic for robots stuck facing off in single-width aisles.
- **Metrics** ([metrics.py](simulation/warehouse_sim/metrics.py)) — task completion
  time, waiting time, throughput, distance/energy, collisions avoided — the exact
  metrics needed later to compare baseline vs. RL, and A* vs. D* Lite.
- **Renderer** ([render.py](simulation/warehouse_sim/render.py)) — matplotlib
  visualization, used by [simulation/demo.py](simulation/demo.py) to produce an
  animated GIF of a run.

Run `python -m pytest tests/ -v` — 8 tests cover grid generation, A* correctness,
the zero-collision invariant under 100+ steps with 8 robots, and battery/charging
consistency.

## Project layout

```
backend/        FastAPI service (Phase 3: task API, inventory DB, dashboard backend)
frontend/       React + Tailwind dashboard (Phase 3)
robot/          ROS2 packages: Navigation2, SLAM, robot-side control (Phase 4)
simulation/     Phase 1 core sim (implemented) + Gazebo/Isaac Sim world files (Phase 4)
models/         Trained model artifacts: MARL policies, YOLOv11 weights, forecasting models
dataset/        Datasets and synthetic data generation scripts
research/       Literature survey, IEEE paper drafts, experiment results
deployment/     Docker Compose, AWS deployment configs
docs/           Architecture docs, diagrams, roadmap
tests/          Automated tests
```

## License

TBD — add a license (MIT/Apache-2.0 recommended for a portfolio project) before
making the GitHub repo public.
