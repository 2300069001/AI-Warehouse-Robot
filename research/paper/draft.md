# AI-Powered Multi-Agent Warehouse Robot Task Allocation and Path Planning Using Deep Reinforcement Learning and Digital Twin

**Status: working draft**, written in Markdown for editing convenience —
port to the official IEEE conference/journal LaTeX template
(`IEEEtran.cls`) before submission. All numbers below are pulled directly
from `research/results/*.json`, produced by actually running this
project's code (`simulation/compare_planners.py`,
`simulation/compare_baseline_vs_marl.py`,
`explainability/shap_task_allocation.py`,
`forecasting/train_forecaster.py`) — not fabricated. Author names,
affiliation, and venue are left as placeholders for you to fill in.

---

## Abstract

Warehouse automation increasingly relies on fleets of autonomous mobile
robots (AMRs) coordinating task allocation and path planning under real
operational constraints — congestion, battery limits, and dynamic
obstacles. This paper presents an open, testable multi-agent warehouse
simulation platform combining a greedy nearest-robot task-allocation
baseline, three path-planning algorithms (A*, D* Lite, RRT*), a centralized
multi-agent reinforcement learning (MARL) task-allocation policy trained
with Proximal Policy Optimization (PPO), and SHAP-based explainability for
the learned policy's decisions. Unlike much of the literature, which
reports MARL results in isolation, we report a direct, same-conditions
comparison against a strong heuristic baseline: at a modest training
budget (60,000 timesteps), our MARL policy achieves 0.144 ± 0.012
tasks/step versus 0.165 ± 0.012 for the greedy baseline — a negative
result we analyze rather than hide, using SHAP to show the learned policy
under-weights task-distance features relative to coarse idle/battery
flags. We further show D* Lite matches A*'s path length exactly on a
static grid (9.14 steps average) while enabling genuine incremental
replanning after obstacle changes (demonstrated, not just claimed, via a
unit test), and that both an LSTM and a small Transformer forecaster beat
a naive persistence baseline on synthetic seasonal task-demand data (MAE
1.04 and 1.07 respectively, vs. 1.37 for the baseline). We argue the
project's most useful contribution is methodological: a fully reproducible
pipeline where every reported number comes from committed, runnable code
and automated tests (25 passing), providing a template for honestly
evaluating — not just proposing — MARL-based warehouse coordination.

**Index Terms** — multi-agent reinforcement learning, task allocation,
path planning, D* Lite, digital twin, explainable AI, warehouse robotics

---

## I. Introduction

Modern fulfillment warehouses (e.g., Amazon Robotics-style operations)
deploy hundreds to thousands of AMRs that must be assigned tasks and
routed without collisions, all while managing finite battery life and
fluctuating demand. Two problems dominate: **task allocation** — which
robot should perform which pickup-delivery task — and **path planning** —
how each robot should move through a shared, partially congested space.
Both problems are increasingly addressed with learning-based methods
(MARL for allocation, deep RL for collision avoidance), but the literature
disproportionately reports positive results for learned methods without
consistently benchmarking them against strong, simple baselines under
identical conditions — see Section II. This makes it hard to tell whether
a proposed MARL method is actually necessary for a given problem scale, or
whether a well-tuned heuristic would suffice.

This paper's contribution is not a claim that MARL beats heuristics — our
own experiment shows the opposite at this scale and training budget. The
contribution is a fully reproducible, tested simulation and evaluation
platform (Sections III–IV) that makes such comparisons possible and
repeatable, plus a concrete, evidence-based diagnosis (Section V, via
SHAP) of *why* the learned policy underperforms here, turning a negative
result into an actionable finding rather than a dead end.

## II. Related Work

We surveyed 18 papers from 2023–2026 spanning MARL task allocation,
DRL-based collision avoidance, D* Lite/RRT* path planning, YOLO-based
warehouse object detection, digital twins, SHAP/LIME explainability,
Transformer/LSTM demand forecasting, GA/PSO scheduling, and GNN-based
coordination (full annotated list in `research/literature/survey.md`).
Representative examples: Krnjaic et al. [1] scale MARL to warehouses with
human co-workers; Calvo and Capitan [2] formulate battery-constrained
allocation as an optimization problem; Agrawal et al.'s RTAW [3] uses
attention mechanisms for warehouse task allocation; MAGNNET [4] reports a
92.5% conflict-free success rate for GNN-based decentralized allocation
scaling to 20 agents. Across this survey, we found no paper combining (a)
a same-conditions MARL-vs-heuristic comparison, (b) SHAP-based explanation
of the specific allocation decisions, and (c) a fully open, tested
codebase reproducing the reported numbers — the gap this paper targets.

## III. System Architecture

The platform (Fig. 1, see `docs/architecture/system_architecture.md` for
the full diagram) consists of: a procedurally generated Kiva-style
warehouse grid (shelves, aisles, pickup/delivery/charging stations); a
task manager supporting both a greedy nearest-robot allocator and a
pluggable external allocator (`WarehouseEnv.assign_task()`); three
interchangeable path planners (A*, D* Lite, RRT*); a fixed-point
multi-robot collision resolver with a provable no-same-cell-collision
invariant (verified over 100+ simulated steps with 8 robots in
`tests/test_warehouse_env.py`); a battery/charging subsystem with
proactive and mid-task critical-battery abort-to-charge logic; a FastAPI
backend streaming live simulation state over WebSocket; a React dashboard
digital twin; a YOLOv11 perception module for human-worker detection; and
a ROS2 node skeleton for eventual deployment on Nav2-driven hardware or
Gazebo.

## IV. Methodology

### A. Baseline task allocation
For each idle, available robot, the nearest pending task (by pickup-point
Manhattan distance) is assigned greedily, one robot at a time
(`task_manager.py`).

### B. MARL task allocation
We formulate task allocation as a centralized policy over a joint
`MultiDiscrete` action space — one discrete choice per robot, each
selecting among its *k*=4 nearest candidate tasks or a "wait" action — 
trained with PPO (Stable-Baselines3). This is a deliberate simplification
versus a fully decentralized PettingZoo/GNN formulation (matching this
project's stated PyTorch + Stable-Baselines3 stack, without adding
untested extra dependencies), trading some expressiveness for a
directly-trainable, reproducible setup. Decisions are macro-steps: the
policy re-allocates every 5 low-level simulation ticks, during which
robots move under the existing A*+collision-resolution machinery
unchanged. Reward: `+1` per task completed in the macro-step window,
`-0.001` per unit distance traveled, `-0.001` per collision-avoidance
event, over 200 macro-steps per episode (1,000 low-level ticks).

### C. Path planning
A* is the default planner. D* Lite (`dstar_lite.py`) reimplements the
Koenig & Likhachev [5] algorithm with an explicit `update_obstacles()` for
incremental replanning without discarding prior search state. RRT*
(`rrt_star.py`) plans in continuous 2D space with inflated-square obstacle
checking, included as the representative continuous-space planner for a
future Gazebo/Isaac Sim transition.

### D. Explainability
SHAP's `KernelExplainer` is applied to the trained PPO policy's action
distribution for a given robot, over the full 84-dimensional joint
observation, using a 20-sample background set drawn from real rollout
observations (`explainability/shap_task_allocation.py`).

### E. Demand forecasting
An LSTM and a small Transformer encoder (2 layers, `d_model=32`) are
trained on a synthetic task-arrival time series with daily seasonality
(`forecasting/`), predicting the next 10-step bucket's task count from a
12-bucket window.

## V. Results

### A. Planner comparison (30 trials, Table I)

| Planner | Success rate | Avg. path length | Avg. planning time |
|---|---|---|---|
| A* | 96.7% | 9.14 steps | 0.26 ms |
| D* Lite (one-shot) | 96.7% | 9.14 steps | 1.22 ms |
| RRT* | 96.7% | 7.23 units (continuous) | 1734 ms |

A* and D* Lite produce identical path lengths, as expected for two
shortest-path algorithms on the same uniform-cost graph. D* Lite's
one-shot cost exceeds A*'s here because this benchmark doesn't exploit its
actual advantage — incremental replanning. We demonstrate that advantage
directly in `tests/test_planners.py`, where D* Lite reroutes around a
newly-blocked cell using `update_obstacles()` without a full re-search.

### B. Task allocation: baseline vs. MARL (10 episodes, 1,000 ticks each, Table II)

| Metric | Greedy baseline | MARL (PPO, 60k steps) |
|---|---|---|
| Tasks completed | 164.7 ± 11.8 | 144.4 ± 11.6 |
| Throughput (tasks/step) | 0.165 ± 0.012 | 0.144 ± 0.012 |
| Avg. completion time | 102.2 ± 11.4 steps | 126.7 ± 10.5 steps |
| Avg. waiting time | 75.7 ± 10.0 steps | 95.0 ± 8.2 steps |
| Distance traveled | 3784 ± 165 | 3423 ± 155 |

The greedy baseline outperforms the MARL policy at this training budget.
We report this directly rather than omit it, and analyze why in the next
subsection.

### C. SHAP diagnosis of the MARL policy

Across 5 explained decisions, the top-contributing features by mean
|SHAP value| were dominated by `is_idle` and `battery` flags — frequently
belonging to robots *other* than the one making the decision — while the
deciding robot's own candidate-task `dx`/`dy`/`dist` features rarely
ranked in the top 3 (full output in
`research/results/shap_explanations.json`). This is consistent with, and a
plausible causal explanation for, the throughput gap in Table II: a policy
that has not learned to weight task-distance sharply cannot be expected to
match a purely distance-based greedy allocator. This reframes "MARL
underperforms" from an inconclusive negative result into a specific,
falsifiable hypothesis for future work: reward shaping or observation
changes that sharpen the policy's sensitivity to task distance should
narrow or close this gap.

### D. Demand forecasting (Table III)

| Model | MAE | RMSE | Naive persistence MAE |
|---|---|---|---|
| LSTM | 1.044 | 1.320 | 1.372 |
| Transformer | 1.069 | 1.348 | 1.372 |

Both models beat the naive persistence baseline on held-out data (398
validation windows, 80/20 split), with the LSTM slightly ahead — plausibly
because the Transformer's larger parameter count is under-served by this
dataset's size, consistent with Transformers' typically higher data
requirements relative to recurrent models on small time series.

## VI. Discussion and Future Work

The central finding is not that MARL "fails" at warehouse task allocation
— it is that naively applying MARL does not automatically beat a
well-tuned heuristic, and that this can be diagnosed, not just observed,
using explainability tooling. Concrete next steps, informed directly by
Section V-C: (1) reward shaping that more strongly penalizes travel
distance relative to task completion, (2) training at higher robot
counts/denser task loads where a greedy heuristic's short-sightedness
should hurt more, (3) replacing the fixed-*k*-candidate observation
encoding with an attention mechanism (as in RTAW [3]) to remove the
manual feature-engineering step entirely, and (4) combining traffic/
congestion signals into the policy's observation space (informed by
GNN-based approaches like MAGNNET [4], without requiring full GNN
machinery), which is this project's strongest candidate novel
contribution going forward — see `research/literature/survey.md` for the
full articulation.

## VII. Conclusion

We presented a fully reproducible multi-agent warehouse simulation and
evaluation platform, and used it to run a direct, same-conditions
comparison between a greedy task-allocation baseline and a MARL policy —
finding, and explaining via SHAP, that the learned policy underperforms at
this scale and training budget. We view this negative-but-diagnosed result
as more useful to the field than an unexplained positive one, and provide
the full codebase, tests, and raw result data for independent
verification.

## References

[1] A. Krnjaic et al., "Scalable multi-agent reinforcement learning for
warehouse logistics with robotic and human co-workers," in *Proc.
IEEE/RSJ Int. Conf. Intelligent Robots and Systems (IROS)*, 2024.

[2] J. Calvo and J. Capitan, "Optimal Task Allocation for Heterogeneous
Multi-robot Teams with Battery Constraints," in *Proc. IEEE Int. Conf.
Robotics and Automation (ICRA)*, 2024.

[3] S. Agrawal, A. S. Bedi, and D. Manocha, "RTAW: An attention inspired
reinforcement learning method for multi-robot task allocation in
warehouse environments," in *Proc. IEEE Int. Conf. Robotics and
Automation (ICRA)*, 2023.

[4] "MAGNNET: Multi-Agent Graph Neural Network-based Efficient Task
Allocation for Autonomous Vehicles with Deep Reinforcement Learning,"
arXiv:2502.02311, 2025.

[5] S. Koenig and M. Likhachev, "D* Lite," in *Proc. AAAI Conf. Artificial
Intelligence*, 2002.

[6] J. Schulman, F. Wolski, P. Dhariwal, A. Radford, and O. Klimov,
"Proximal Policy Optimization Algorithms," arXiv:1707.06347, 2017.

[7–18] See `research/literature/survey.md` entries 6–18 for the remaining
surveyed papers (task allocation, digital twins, YOLO safety detection,
SHAP/LIME, forecasting, GA/PSO scheduling, ROS2/SLAM, battery-aware
scheduling) — condensed here for space; expand to full numbered entries
before submission.
