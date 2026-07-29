# Resume Content

## ATS-friendly project description (for a "Projects" section)

**AI-Powered Multi-Agent Warehouse Robot Task Allocation & Path Planning**
*Python, PyTorch, Stable-Baselines3, FastAPI, React, ROS2, YOLOv11, Docker*

Designed and built a multi-agent warehouse robotics simulation platform
implementing task allocation, path planning, reinforcement learning, and
explainable AI, with a live dashboard and 25 automated tests. Benchmarked
a custom MARL (PPO) task-allocation policy against a greedy baseline under
identical conditions and used SHAP to diagnose the learned policy's
shortfall — an evidence-based negative result rather than an unverified
claim.

## Resume bullet points (pick 3–5 depending on space)

- Engineered a multi-robot warehouse simulation (Python) with A* path
  planning, greedy and MARL (PPO/Stable-Baselines3)-based task allocation,
  and a fixed-point collision-resolution algorithm verified
  collision-free across 100+ simulated steps with 8 concurrent agents.
- Debugged and fixed 4 distinct correctness bugs in a multi-agent
  collision-avoidance system (a same-cell collision bug, a resulting
  permanent deadlock, a 2-robot oscillation loop, and a GIF-rendering
  buffer-aliasing bug), each confirmed fixed via before/after long-run
  metrics rather than a single test pass.
- Implemented and benchmarked 3 path-planning algorithms (A*, D* Lite,
  RRT*) on identical start/goal pairs, including a real incremental-replan
  test proving D* Lite reroutes around a newly-blocked cell without a full
  re-search.
- Trained a PPO-based multi-agent RL policy for warehouse task allocation
  and ran a same-conditions comparison against a heuristic baseline;
  applied SHAP explainability to diagnose why the learned policy
  underperformed, turning a negative result into an actionable finding.
- Built a full-stack live digital twin: FastAPI backend (REST + WebSocket
  streaming simulation state) and a React/Tailwind/Recharts dashboard
  showing live robot positions, battery, task queue, and throughput —
  verified end-to-end in-browser with zero console/network errors.
- Integrated YOLOv11 object detection for warehouse human-worker safety
  monitoring, verified with real inference (people/vehicle detection at
  0.62–0.94 confidence) and a documented, honest scope boundary
  (pretrained COCO classes vs. warehouse-specific classes requiring
  fine-tuning).
- Trained and evaluated LSTM and Transformer demand-forecasting models
  against a naive persistence baseline on time-series task-demand data,
  both beating the baseline on held-out data (real MAE reported, not
  estimated).
- Conducted a literature survey of 18 papers (2023–2026) on MARL,
  path planning, and warehouse robotics via live web search, and wrote an
  IEEE-format research paper draft grounded entirely in this project's own
  reproducible experiment results.
- Authored a ROS2 (rclpy) node architecture (task execution, battery
  monitoring, perception) as a deployment-ready reference design,
  clearly scoping what was and wasn't executable in the given dev
  environment rather than overclaiming test coverage.

## Key achievements (for a cover letter / behavioral interview prep)

- **Found real bugs by actually running the system**, not just unit
  testing happy paths: a 2000-step simulation run surfaced a permanent
  deadlock that an 8-test suite alone hadn't caught.
- **Reported a negative result (MARL losing to a heuristic) honestly and
  explained it with data (SHAP)**, instead of only showcasing favorable
  numbers — a habit directly transferable to production ML work where
  unexplained regressions are worse than admitted ones.
- **Scoped work by what's actually verifiable in the environment at
  hand** (e.g., writing ROS2 code without a ROS2 install, and saying so
  explicitly) rather than claiming untested code works.

## Technologies used (for ATS keyword matching)

Python, PyTorch, Stable-Baselines3 (PPO), Gymnasium, FastAPI, SQLAlchemy,
SQLite/PostgreSQL, React, Tailwind CSS, Recharts, WebSocket, Node.js/Vite,
YOLOv11 (Ultralytics), OpenCV, SHAP, A* / D* Lite / RRT* algorithms,
ROS2 (rclpy, Nav2 concepts), Docker/Docker Compose, Git/GitHub, pytest.
