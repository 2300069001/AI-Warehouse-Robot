# Experiment Results (Phase 2)

Raw data: [planner_comparison.json](planner_comparison.json),
[baseline_vs_marl.json](baseline_vs_marl.json). Regenerate with
`simulation/compare_planners.py` and `simulation/compare_baseline_vs_marl.py`.

## Planner comparison (A* vs D* Lite vs RRT*, 30 trials)

| Planner | Success rate | Avg path length | Avg planning time |
|---|---|---|---|
| A* | 96.7% | 9.14 steps | 0.26 ms |
| D* Lite (one-shot) | 96.7% | 9.14 steps | 1.22 ms |
| RRT* | 96.7% | 7.23 units (continuous) | 1734 ms |

A* and D* Lite produce **identical** path lengths, as expected — both are
shortest-path algorithms on the same uniform-cost grid. D* Lite costs more
per *one-shot* call here because this benchmark doesn't exploit its actual
advantage: incremental replanning after a local change, without discarding
prior search state. That's demonstrated separately in
`tests/test_planners.py::test_dstar_lite_incremental_replan_after_new_obstacle`
— D* Lite reroutes around a newly-blocked cell without a full re-search.
RRT* explores continuous space (shorter Euclidean paths possible) but is
~1300x slower to plan on this grid size; it's included as the continuous-space
planner family relevant once the project moves to Gazebo/Isaac Sim, not
because it's competitive with grid search here.

## Task allocation: greedy baseline vs. MARL (PPO, 60k timesteps, 10 episodes)

| Metric | Greedy baseline | MARL (PPO) |
|---|---|---|
| Tasks completed | 164.6 ± 12.0 | 144.4 ± 11.6 |
| Avg completion time (steps) | 102.2 ± 11.4 | 126.7 ± 10.5 |
| Avg waiting time (steps) | 75.7 ± 10.0 | 95.0 ± 8.2 |
| Throughput (tasks/step) | 0.165 ± 0.012 | 0.144 ± 0.012 |
| Distance traveled | 3784 ± 165 | 3423 ± 155 |
| Collisions avoided | 1928 ± 186 | 2033 ± 200 |

**Honest finding: the greedy nearest-robot baseline currently outperforms
the MARL policy** on throughput and completion time, at this training
budget. This is a real result, not a bug — 60k timesteps (≈235 PPO
iterations, ~10 minutes CPU) is a small training budget, greedy
nearest-task assignment is already a strong heuristic for this problem size
(6 robots, single warehouse), and the reward function only weakly penalizes
distance/collisions relative to task completions. This is left as an
explicit open problem for Phase 6 (research contribution), with concrete
next steps: longer training, reward shaping that better balances
completion-speed vs. congestion, and testing at higher robot counts /
denser task loads where a heuristic's short-sightedness should hurt more
than a learned policy's.

## SHAP explanation of the MARL policy's decisions

`explainability/shap_task_allocation.py` explains individual task-choice
decisions with SHAP (KernelExplainer over the joint 84-feature observation).
Raw output: [shap_explanations.json](shap_explanations.json). Across 5
explained instances, the top contributing features are dominated by
`is_idle` and `battery` flags — including flags belonging to *other*
robots, not just the robot making the decision — while the deciding
robot's own candidate-task `dx`/`dy`/`dist` features rarely rank in the top
3. This is a useful diagnostic, not just a curiosity: it's consistent with
the throughput gap above — a policy leaning mainly on coarse idle/battery
flags rather than sharply on task-distance is exactly what would
under-perform a purely distance-based greedy allocator. This narrows the
Phase 6 next step: reward shaping or observation changes that push the
policy to weight task distance more strongly are a concrete, falsifiable
thing to try next, not a vague "train longer" hope.
