# Literature Survey

18 papers (2023–2026), found and verified via web search — titles, venues, and
years below are as reported by the source; author lists are given only where
the search results actually surfaced them (marked "authors as credited by
[venue]" otherwise, rather than invented). Summaries below are syntheses from
abstracts/search results, not full-text reviews — treat them as a starting
map of the field, not a substitute for reading the papers before citing them
in a submitted manuscript.

---

### 1. Task allocation with human co-workers
A. Krnjaic et al., "Scalable multi-agent reinforcement learning for
warehouse logistics with robotic and human co-workers," in *Proc. IEEE/RSJ
Int. Conf. Intelligent Robots and Systems (IROS)*, 2024.
- **Summary:** Scales MARL task allocation to warehouses where robots and
  human workers share the floor, addressing coordination between learned
  robot policies and less-predictable human behavior.
- **Advantages:** Directly tackles human-robot shared-space coordination,
  a gap most pure-robot MARL papers ignore.
- **Limitations:** Scalability claims are typically validated in simulation;
  real human-behavior variability is harder to capture than simulated humans.
- **Gap this project addresses:** Our Phase 1 sim doesn't yet model human
  workers as dynamic obstacles — flagged in docs/roadmap.md Phase 4.

### 2. Heterogeneous team scheduling with dependencies
R. Ferreira et al., "Distributed Allocation and Scheduling of Tasks With
Cross-Schedule Dependencies for Heterogeneous Multi-Robot Teams," *IEEE
Access*, vol. 12, 2024.
- **Summary:** Distributed scheduling for heterogeneous robot teams where
  tasks have cross-dependencies (task B can't start until task A elsewhere
  finishes).
- **Advantages:** Distributed (no single point of failure), handles
  dependency chains our greedy baseline doesn't model at all.
- **Limitations:** Added coordination overhead vs. centralized scheduling.
- **Gap:** Our TaskManager treats tasks as fully independent; dependency
  chains are unhandled — a concrete extension point.

### 3. Battery-constrained heterogeneous allocation
J. Calvo and J. Capitan, "Optimal Task Allocation for Heterogeneous
Multi-robot Teams with Battery Constraints," in *Proc. IEEE Int. Conf.
Robotics and Automation (ICRA)*, 2024.
- **Summary:** Formulates task allocation as an optimization problem with
  explicit battery-life constraints per robot.
- **Advantages:** Optimal (not just heuristic) allocation under energy
  constraints.
- **Limitations:** Optimal formulations typically don't scale to large
  fleets in real time — usually validated at small-to-moderate robot counts.
- **Gap:** Directly relevant to our `critical_battery_threshold` abort-and-
  recharge logic (`envs/warehouse_env.py`), which is a heuristic, not an
  optimal formulation.

### 4. End-to-end DRL modular allocation
Y. Ma et al., "An End-to-End Deep Reinforcement Learning Based Modular Task
Allocation Framework for Autonomous Mobile Systems," *IEEE Trans. Automation
Science and Engineering*, vol. 22, pp. 1519–1533, 2025.
- **Summary:** Modular DRL framework for task allocation, published in a
  top-tier IEEE automation journal — strong benchmark target.
- **Advantages:** Modularity should ease swapping allocation strategies,
  similar in spirit to our `assign_task()`/`tick(allocate=False)` hook.
- **Limitations:** Modular ≠ free — decomposition can lose cross-module
  optimality vs. a monolithic policy.
- **Gap:** Our MARL wrapper (Phase 2) is a single centralized policy, not
  modular; comparing against a modular framework is future work.

### 5. Attention-based warehouse allocation
S. Agrawal, A. S. Bedi, and D. Manocha, "RTAW: An attention inspired
reinforcement learning method for multi-robot task allocation in warehouse
environments," in *Proc. IEEE Int. Conf. Robotics and Automation (ICRA)*,
2023.
- **Summary:** Uses attention mechanisms (as in transformers) within the RL
  policy to weigh which pending tasks matter most per robot.
- **Advantages:** Attention naturally handles variable numbers of pending
  tasks — our own MARL env instead hand-picks a fixed top-K candidate list
  (`marl_task_env.py`), a simpler but less expressive design.
- **Limitations:** Attention adds model complexity/training cost.
- **Gap:** Swapping our fixed-K candidate encoding for an attention-based
  variable-length encoder is a concrete Phase 2 follow-up.

### 6. Coordinated heterogeneous plays for real-time allocation
"Together We Rise: Optimizing Real-Time Multi-Robot Task Allocation using
Coordinated Heterogeneous Plays," arXiv:2502.16079, 2025.
- **Summary:** Real-time allocation via coordinated "plays" (pre-defined
  coordination patterns) across heterogeneous robots.
- **Advantages:** Real-time focus matches our macro-step design goal.
- **Limitations:** Preprint (not yet peer-reviewed at time of writing).
- **Gap:** Our system uses a learned joint policy rather than predefined
  coordination "plays" — different point on the learned-vs-scripted spectrum.

### 7. Systematic review of the field
"A Systematic Literature Review on Multi-Robot Task Allocation," *ACM
Computing Surveys*, 2024.
- **Summary:** Broad survey covering the MRTA problem taxonomy — useful for
  correctly positioning this project's contribution within the field's
  standard vocabulary (e.g., single-task/multi-robot vs.
  multi-task/multi-robot classifications).
- **Advantages:** Comprehensive, recent, peer-reviewed taxonomy.
- **Limitations:** Surveys summarize, don't innovate — used here for
  framing, not as a comparison baseline.
- **Gap:** Use this to correctly classify our own MRTA formulation in the
  IEEE paper draft's related-work section.

### 8. Dynamic coalition formation
"Learning Policies for Dynamic Coalition Formation in Multi-Robot Task
Allocation," arXiv:2412.20397, Dec. 2024.
- **Summary:** Learns policies for robots to dynamically form coalitions
  (groups) for tasks requiring more than one robot.
- **Advantages:** Handles multi-robot tasks (e.g. moving a heavy shelf) —
  our system only models single-robot tasks.
- **Limitations:** Coalition formation adds combinatorial complexity.
- **Gap:** Our task model (`Task` in `entities.py`) is strictly one
  robot per task — multi-robot coalition tasks are unimplemented.

### 9. Human-aware allocation in shared spaces
"Efficient Human-Aware Task Allocation for Multi-Robot Systems in Shared
Environments," arXiv:2508.19731, 2025.
- **Summary:** Task allocation that explicitly accounts for human presence
  and safety margins in the shared workspace.
- **Advantages:** Directly relevant to the "human worker detection" /
  "emergency stop" requirements in this project's Phase 4.
- **Limitations:** Preprint.
- **Gap:** Our YOLOv11 module (Phase 4) detects humans but doesn't yet feed
  that signal back into task allocation — this paper's exact gap.

### 10. Warehouse robot detection for human safety
"Warehouse Robot Detection for Human Safety Using YOLOv8," *IEEE
Conference Publication*, IEEE Xplore doc. 10500278, 2024.
- **Summary:** YOLOv8 model tracking warehouse robots specifically to keep
  humans safe around them, reporting 98.9% detection accuracy.
- **Advantages:** Directly warehouse-domain, real reported accuracy figure.
- **Limitations:** Detecting *robots* is an easier, more visually
  consistent target than detecting humans in varied poses/occlusion.
- **Gap:** Our Phase 4 YOLO module (this repo) targets general object/human
  detection with pretrained COCO weights, not a warehouse-robot-specific
  fine-tune — fine-tuning on a warehouse-specific dataset is future work.

### 11. YOLOv8 vs. YOLOv9 comparison for safety
"Enhancing workplace safety using YOLOv8: A comparative study,"
*ScienceDirect*, 2025.
- **Summary:** Reports YOLOv9 edging out YOLOv8 (66.70% vs 65.73% mAP@0.5;
  76.15% vs 75.66% F1) on a workplace-safety detection task.
- **Advantages:** Direct, quantified version comparison useful for choosing
  a detector version.
- **Limitations:** Margins are small — the "better" model is dataset/task
  dependent, not universal.
- **Gap:** This project specifies YOLOv11 (newer than both); no equivalent
  head-to-head figures were found for v11 vs v8/v9 in this search pass —
  worth re-benchmarking directly (see Phase 4 module).

### 12. Digital twin warehouse platform
"Digital Twin Warehouse Management Platform Developed Based on Unity3D,"
*Proc. 2024 Int. Conf. Internet of Things and Machine Learning (IoTML)*,
ACM, 2024.
- **Summary:** Unity3D-based digital twin for warehouse management,
  mirroring physical warehouse state in a 3D virtual environment.
- **Advantages:** Full 3D visualization vs. our 2D grid dashboard.
- **Limitations:** Unity3D is a heavier, license-encumbered stack vs. our
  web-based React dashboard.
- **Gap:** Our Phase 3 dashboard is a 2D live map, not a 3D digital twin —
  a legitimate simplification tracked explicitly in docs/roadmap.md.

### 13. Simulation-based digital twin standardization
"A simulation-based Digital Twin for smart warehouse: Towards
standardization," *ScienceDirect*, 2024.
- **Summary:** Proposes standardized approaches for building warehouse
  digital twins from discrete-event simulation.
- **Advantages:** Standardization improves reproducibility/comparability
  across warehouse digital-twin projects.
- **Limitations:** Standardization proposals take time to see field-wide
  adoption.
- **Gap:** Our Phase 1 sim (`WarehouseEnv`) is a custom discrete-time
  simulation, not built against any published standard — worth revisiting
  once such standards mature.

### 14. Improved D* Lite for mobile robot path planning
"Path planning of mobile robot based on improved D* Lite_TEB algorithm,"
*IET Conference Proceedings*, 2024.
- **Summary:** Notes plain D* Lite paths can be jagged and hug obstacles
  too closely; combines D* Lite with the Timed Elastic Band (TEB) local
  planner to smooth the resulting trajectory.
- **Advantages:** Directly addresses a known D* Lite weakness.
- **Limitations:** Adds a second planning stage (more tuning, more compute).
- **Gap:** Our `dstar_lite.py` implementation plans on the grid graph only
  and doesn't post-smooth paths — a direct, concrete improvement to adopt.

### 15. SHAP and LIME comparison
M. H. Salih et al., "A Perspective on Explainable Artificial Intelligence
Methods: SHAP and LIME," *Advanced Intelligent Systems* (Wiley), 2025.
- **Summary:** Systematic comparison of SHAP (game-theoretic, globally
  consistent) vs. LIME (faster, local-only) explainability methods.
- **Advantages:** Directly informs which method to use for explaining task-
  allocation decisions (Phase 5).
- **Limitations:** General-purpose ML comparison, not robotics-specific —
  no robotics/MRTA case study found in this search pass.
- **Gap:** No paper surfaced applying SHAP/LIME specifically to warehouse
  task-allocation decisions — this is close to open territory, a candidate
  angle for this project's own novel contribution.

### 16. Transformer-based demand forecasting
"Forecasting Demand and Controlling Inventory Using Transformer-Based
Neural Network Optimized by Whale Optimization Algorithm," *Proc. 2024
Greater Bay Area Int. Conf. Digital Economy and AI*, ACM, 2024.
- **Summary:** Combines a Transformer forecaster with a metaheuristic
  (whale optimization) for hyperparameter tuning, applied to
  inventory/demand forecasting.
- **Advantages:** Automated hyperparameter search vs. manual tuning.
- **Limitations:** Metaheuristic optimization adds training-time overhead.
- **Gap:** Our Phase 5 forecasting model uses manual hyperparameters on
  synthetic task-arrival data — real inventory data and automated tuning
  are both future work.

### 17. Energy-aware meta-heuristic scheduling
"Energy-aware multi-robot task scheduling using meta-heuristic optimization
methods for ambiently-powered robot swarms," *Robotics and Autonomous
Systems*, 2024.
- **Summary:** Meta-heuristic (GA/PSO-family) scheduling under energy
  constraints for robot swarms without traditional battery packs.
- **Advantages:** Directly combines two of this project's required
  techniques (GA/PSO optimization + battery/energy awareness) in one paper.
- **Limitations:** Ambient-power robots are a narrower case than
  battery-powered warehouse AMRs; transfer isn't automatic.
- **Gap:** This project's GA/PSO optimization module (Phase 2 roadmap item,
  not yet built) should benchmark against this paper's formulation.

### 18. Graph neural network task allocation
"MAGNNET: Multi-Agent Graph Neural Network-based Efficient Task Allocation
for Autonomous Vehicles with Deep Reinforcement Learning," arXiv:2502.02311,
2025.
- **Summary:** GNN-based decentralized task allocation for UAV/UGV teams,
  reporting a 92.5% conflict-free success rate and only a 7.49% performance
  gap versus centralized allocation, scaling to 20 agents.
- **Advantages:** Decentralized (no single point of failure) with strong
  reported numbers close to a centralized upper bound.
- **Limitations:** UAV/UGV domain, not warehouse-specific; 3D grid vs. our
  2D warehouse grid.
- **Gap:** Directly informs this project's strongest candidate novel
  contribution — see below.

---

## Overall research gap → this project's candidate contribution

Across these 18 papers, three threads rarely appear **together** in one
system: (1) learned task allocation (MARL/GNN), (2) traffic-aware dynamic
replanning under real congestion (most path-planning papers assume the
allocation is already fixed), and (3) explainability of the allocation
decision itself (papers #15 found no robotics-specific SHAP/LIME
application). This project's own Phase 1–2 build already demonstrates why
that gap matters empirically: our greedy allocator initially caused a
genuine **permanent deadlock** under heavy congestion (documented in the
session's own debugging — a real 3-robot swap-deadlock at a single-width
aisle chokepoint, fixed with a sidestep-and-replan heuristic), and our
first MARL policy (60k timesteps) **underperformed** the greedy baseline
(see `research/results/README.md`) — showing that naively bolting MARL onto
allocation isn't sufficient; it needs to be traffic-aware to actually beat a
strong heuristic.

**Candidate novel contribution:** *Traffic-Aware MARL Task Allocation with
Explainable Decisions* — extend the Phase 2 MARL policy's observation space
with local congestion signals (informed by paper #18's GNN approach, without
requiring full GNN machinery) so the policy learns to route around
congestion rather than just minimizing distance, then apply SHAP (paper
#15) to explain individual allocation decisions on the dashboard — an
explicit combination not found in this search pass.
