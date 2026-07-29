# Interview Preparation

Answers are grounded in what this project actually contains — file paths
are real, results are the real numbers from `research/results/`. Use these
as talking points, not a script to memorize verbatim.

---

## A. Project / Viva Questions (architecture & design decisions)

**1. Walk me through your system architecture.**
A layered system: `simulation/warehouse_sim/` is a fast grid simulation
(grid, planners, task manager, collision resolver) used for algorithm
development; `backend/` (FastAPI) runs that simulation continuously and
streams state over REST/WebSocket; `frontend/` (React) renders it as a
live dashboard; `robot/perception/` adds YOLOv11 detection;
`robot/ros2_ws/` is a reference ROS2 layer for eventual real/Gazebo
robots. See `docs/architecture/system_architecture.md`.

**2. Why build a custom grid simulation instead of using Gazebo from the start?**
Iteration speed. The grid sim runs thousands of steps in seconds, which is
what let me actually find and fix 4 real bugs (collision resolver,
deadlock, oscillation, GIF renderer) by running long simulations —
impossible to iterate that fast in a physics simulator. Gazebo/Isaac Sim
is the natural next layer once the algorithms are validated.

**3. Describe a real bug you found and how you found it.**
My first collision-resolution pass processed robots in priority order and
greedily claimed cells — sound-looking, but a robot that got blocked
reserved its cell too late, letting a lower-priority robot move into a
cell that was actually still occupied. I found it by writing an invariant
test (`test_no_two_robots_ever_occupy_the_same_cell`, run for 100 steps
with 8 robots) plus manually tracing robot positions step-by-step until I
found the exact step (16) where two robots landed on the same cell.

**4. Your MARL policy lost to the greedy baseline. Isn't that a failure?**
No — it's a result. Publishing only favorable numbers would be less
useful than an honest, diagnosed comparison. I used SHAP to show the
policy leans on idle/battery flags more than task-distance features,
which plausibly explains the gap and gives a concrete next step (reward
shaping) rather than a vague "needs more training."

**5. How do you know your collision-avoidance algorithm is actually correct, not just "usually works"?**
`_resolve_and_move()` uses a fixed-point iteration: robots are locked
(forced to stay) if their target is provably occupied by an
already-locked robot or lost priority to another robot wanting the same
cell, or if they'd swap positions with another robot in one step
(physically impossible for two robots moving through each other). The
loop repeats until no new locks occur, which provably terminates (each
round locks at least one more robot or stops) and provably prevents
same-cell collisions by construction — verified, not just hoped, via the
invariant test.

**6. What would you do differently if you started over?**
Design the fixed-point collision resolver first, before the "obviously
correct" priority-greedy version — the greedy version's bug (processing
order determining correctness) is a known class of mistake in multi-agent
planning, and I'd have saved the debugging cycle by starting with the
provably-correct approach.

**7. Why FastAPI + React instead of Django/Flask or a simpler stack?**
FastAPI's native WebSocket support made streaming live simulation state
trivial, and it's async by default, matching the "background thread
ticking a simulation while serving requests" pattern. React + Tailwind +
Recharts is a fast path to a real-time dashboard with minimal boilerplate.

**8. Why SQLite instead of PostgreSQL for the backend?**
No PostgreSQL server was available in the dev environment. The
`DATABASE_URL` env var swap is the only thing that changes for production
Postgres — SQLAlchemy abstracts the rest, and `docker-compose.yml` already
wires up a Postgres service for that path.

**9. How does your task allocator decide which robot gets which task?**
The Phase 1 baseline is greedy: for each idle robot, assign the nearest
pending task by Manhattan distance to its pickup point, processed one
robot at a time. The Phase 2 MARL policy replaces this with a learned
joint-action policy over the same task queue.

**10. What's the difference between your A*, D* Lite, and RRT* implementations?**
A* replans from scratch every call. D* Lite maintains search state across
calls, so after an obstacle changes, `update_obstacles()` only re-expands
the affected part of the search tree instead of a full re-search — I
proved this with a test where a cell is blocked mid-plan and the new path
is confirmed to route around it. RRT* plans in continuous 2D space
(not the grid graph) and is the placeholder for the eventual Gazebo/Isaac
Sim continuous-motion planning layer.

**11. Why does D* Lite look slower than A* in your benchmark?**
Because the benchmark calls it once per start/goal pair — a fresh
`DStarLite` object each time — which doesn't exploit its actual advantage
(reusing prior search state across *changes*, not across different
goals). That's an honest limitation of the benchmark design, which I
documented rather than hid.

**12. How do you prevent robots from starving/deadlocking forever?**
Two mechanisms: (1) the fixed-point resolver prevents same-cell
collisions but can still produce standoffs; (2) a deadlock-breaking
heuristic tracks `blocked_steps` per robot and, once a robot's been stuck
past a jittered threshold (`deadlock_threshold + robot_id % 3`, to
desynchronize two robots stuck in lockstep), it sidesteps to a free
neighbor and replans. Both bugs (a permanent deadlock, then a 2-robot
oscillation) were found and fixed by running the sim for thousands of
steps and watching throughput freeze or the same two positions repeat.

**13. What metrics does your system track, and why those?**
Task completion time, waiting time, throughput, distance traveled,
collisions avoided — exactly what's needed to compare allocation/planning
strategies against each other (`metrics.py`), and what the Phase 2
baseline-vs-MARL comparison actually reports.

**14. How would you scale this to 100+ robots?**
The fixed-point collision resolver is O(n²) per round in the worst case
(each robot checks every other robot) — fine for ~10 robots, not for 100+.
I'd move to spatial partitioning (only check robots within some radius)
and likely a decentralized allocation scheme (GNN-based, per the
literature survey's MAGNNET reference) instead of the centralized MARL
policy, which doesn't scale its action space gracefully either
(`MultiDiscrete` grows with robot count).

**15. What's the honest weakest part of this project?**
The MARL policy underperforming the baseline, and the fact that
ROS2/Gazebo/Docker layers are written but not executed — I was explicit
about both rather than glossing over them, because a reviewer/interviewer
finding an unstated gap is worse than one I already flagged.

---

## B. AI / Machine Learning Questions

**16. What is MARL and how did you apply it here?**
Multi-Agent Reinforcement Learning — multiple agents learning policies in
a shared environment. I used a *centralized* simplification: one PPO
policy over a joint `MultiDiscrete` action space (one discrete choice per
robot), rather than fully independent per-robot policies, trading some
realism for a directly trainable setup with Stable-Baselines3.

**17. Why PPO and not another RL algorithm?**
PPO is stable, sample-efficient relative to vanilla policy gradient, and
is the algorithm explicitly named in this project's tech stack
(Stable-Baselines3's most reliable default). For a CPU-only training
budget, PPO's clipped objective avoids the instability that can come with
larger, unclipped policy updates.

**18. What does your reward function look like, and why?**
`+1` per task completed in a macro-step window, `-0.001` per unit distance
traveled, `-0.001` per collision-avoidance event, summed over 200
macro-steps. It's weighted to strongly favor completions with mild
efficiency penalties — the SHAP analysis suggests this weighting may be
part of why the policy under-uses distance information; stronger distance
penalties are a documented next step.

**19. What's a "macro-step" and why did you design it that way?**
The RL policy re-allocates tasks every 5 low-level simulation ticks, and
robots move under the *existing* A*+collision-resolution machinery in
between. This is a Semi-MDP-style design: it isolates "which task to
take" (learned) from "how to move safely" (already solved, deterministic),
which keeps the action/observation space small and training fast.

**20. Why a fixed top-K candidate list instead of all pending tasks?**
Gym/SB3 need fixed-size observation and action spaces. Each robot's
action picks among its K=4 nearest pending tasks or "wait" — a
hand-engineered simplification. RTAW (Agrawal et al., ICRA 2023, in the
literature survey) uses attention instead, which naturally handles
variable-length task lists — a concrete improvement I documented but
didn't implement.

**21. How did you validate the MARL environment before training?**
Manual smoke tests confirming observation/action shapes, then a short
(2048-timestep) training smoke test to confirm the pipeline ran without
errors before committing to a full 60k-timestep run.

**22. What is SHAP and why use it here instead of LIME?**
SHAP (SHapley Additive exPlanations) attributes a model's output to each
input feature using game-theoretic Shapley values — globally consistent,
unlike LIME's faster but more locally-approximate explanations. Since the
goal was diagnosing a specific black-box neural policy's decisions rather
than needing speed at scale, SHAP's consistency was the better fit.

**23. Walk me through how you applied SHAP to a reinforcement learning policy.**
I ran the trained policy for ~120 macro-steps to collect real observation
vectors, used `shap.KernelExplainer` with the policy's action-probability
function (extracted via `model.policy.get_distribution`) as the black-box
model being explained, and looked at which of the 84 joint-observation
features most influenced a specific robot's chosen action.

**24. Why explain the MARL policy but not the greedy baseline?**
The greedy baseline is already fully transparent — it's *defined* as
"pick the nearest task." There's nothing to explain; explainability tools
add value specifically for the black-box neural policy.

**25. What did the SHAP analysis actually tell you?**
That the policy's top-contributing features were dominated by `is_idle`
and `battery` flags — often belonging to *other* robots — while the
deciding robot's own candidate-task distance features rarely ranked in
the top 3. That's consistent with (and a plausible cause of) it losing to
a purely distance-based baseline.

**26. How did you choose between LSTM and Transformer for forecasting?**
I trained and compared both rather than assuming one wins. On this
dataset (2000 buckets, small by deep-learning standards), the LSTM edged
out the Transformer (MAE 1.04 vs 1.07) — plausible because Transformers
typically need more data than recurrent models to show their advantage.

**27. What's a naive baseline and why did you bother comparing against one?**
Persistence: predict the next value equals the last observed value. Any
model claiming forecasting skill has to beat this trivial baseline to be
worth the added complexity — both my models did (MAE 1.04/1.07 vs. 1.37),
which is the actual bar that matters, not just "the loss went down."

**28. How would you detect if your MARL policy overfit to the training seed/scenario?**
Evaluate across multiple seeds (which `compare_baseline_vs_marl.py`
already does — 10 episodes with different seeds) and report variance
(std), not just a mean. A policy that only works on the training seed
would show high variance or a large gap between training and held-out
episode performance.

**29. What is PPO's clipped objective, briefly?**
It restricts how much the policy can change in one update by clipping the
probability ratio between new and old policy within `[1-ε, 1+ε]`,
preventing destructively large policy updates — the key stability
mechanism versus vanilla policy gradient methods.

**30. If given more compute, what would you try first?**
Longer training (60k timesteps is small — a few hundred PPO iterations),
then reward shaping to more strongly weight distance, informed directly
by the SHAP diagnostic rather than blind hyperparameter search.

---

## C. Robotics Questions

**31. What is A* and why is it optimal?**
Best-first search using `f(n) = g(n) + h(n)`, where `g` is cost-so-far
and `h` is an admissible (never-overestimating) heuristic — here,
Manhattan distance, which is admissible on a 4-connected grid since it's
a lower bound on true path cost. Admissibility guarantees optimality.

**32. What is D* Lite and when would you use it over A*?**
An incremental replanning algorithm (Koenig & Likhachev, 2002) that
reuses prior search state when the environment changes, instead of a full
re-search. Use it when a robot needs to replan repeatedly as it discovers
new obstacles — exactly the "dynamic obstacle" warehouse scenario.

**33. What is RRT* and why is it different from grid-based planners?**
Rapidly-exploring Random Tree Star — samples random points in continuous
space, incrementally builds a tree, and rewires nearby nodes to
asymptotically approach the optimal path, rather than searching a
discretized graph. Relevant once the project moves beyond the grid
abstraction to continuous robot motion (Gazebo/Isaac Sim).

**34. What is SLAM and where does it fit in your system?**
Simultaneous Localization and Mapping — building a map of an unknown
environment while tracking the robot's position within it. It's part of
the ROS2 reference architecture (`robot/README.md`) for a real/Gazebo
robot that doesn't have a pre-built map, unlike the grid sim which has a
known layout by construction.

**35. What is ROS2 Navigation2 (Nav2), and how does your task executor use it?**
Nav2 is ROS2's navigation stack — global/local planners, recovery
behaviors, costmaps. My `task_executor_node.py` sends `NavigateToPose`
action goals to Nav2 rather than reimplementing path following, so the
same task-allocation decision (pickup/delivery coordinates) can drive
either the fast grid sim or a real Nav2-equipped robot.

**36. Why didn't you actually run the ROS2 code?**
This development environment has no ROS2 install (checked explicitly at
the start), and ROS2 targets Linux — installing a full desktop ROS2 stack
wasn't practical here. Rather than claim untested code works, I labeled
it explicitly and documented exactly what to verify (`colcon build`, then
run) on a real setup.

**37. How do you handle battery management for warehouse robots?**
Two thresholds: a low-battery threshold triggers charging dispatch when a
robot goes idle; a critical threshold aborts an in-progress task (returns
it to the pending queue) and reroutes to the nearest charging station even
mid-task — added specifically because without it, robots could drain to
0% while still mid-delivery, a bug I found by running the sim long enough
to see battery readings floor out.

**38. How would you add human-robot collision safety to this system?**
`robot/perception/detector.py`'s `humans_present()` is the building
block; the ROS2 `perception_node.py` sketch publishes an `emergency_stop`
signal when a detected person's bounding box exceeds a size threshold (a
crude proximity proxy) — a real system would fuse this with depth/lidar
rather than relying on bounding-box size alone.

**39. What's the difference between centralized and decentralized multi-robot coordination?**
Centralized: one policy/planner sees all robots' state and decides
jointly (what my MARL policy does). Decentralized: each robot decides
using local/communicated information only (e.g., the GNN-based MAGNNET
paper in my literature survey). Centralized is simpler to implement and
train but doesn't scale as gracefully or tolerate a single point of
failure as well.

**40. What would break first if you deployed this on real hardware tomorrow?**
The path planners assume perfect, instantaneous knowledge of every
robot's position — real robots have localization noise and communication
latency. The collision resolver's "no two robots on the same cell"
guarantee assumes synchronized, discrete time steps, which doesn't hold
for asynchronous real robots with independent control loops.

---

## D. System Design Questions

**41. How does your dashboard get live data — polling or push?**
Push, via WebSocket (`/ws/state`) — the backend sends a full state
snapshot every `tick_interval` (0.3s). The frontend also has a REST
fallback (`/api/state`) and reconnects automatically if the WebSocket
drops (`useWarehouse.js`).

**42. How do you keep the simulation thread-safe with concurrent API requests?**
A single `threading.RLock` guards all reads/writes to the `WarehouseEnv`
instance in `SimulationService` — the background tick loop and every API
handler acquire it before touching simulation state, preventing a request
from reading a torn mid-tick state.

**43. How would you horizontally scale the backend to support many concurrent dashboard viewers?**
The current design runs one simulation per process, broadcasting to all
WebSocket clients from that process — fine for one warehouse. For many
warehouses/viewers, I'd move the simulation to a separate worker process
publishing state to a message broker (Redis pub/sub or similar), with
stateless API replicas subscribing and fanning out to their own
WebSocket clients.

**44. Why is `assign_task()` a public method on `WarehouseEnv` instead of keeping allocation private?**
It's the seam between the deterministic simulation and any *external*
allocator — the MARL wrapper calls it directly instead of duplicating the
astar-planning-plus-state-update logic that `_allocate_tasks()` already
does internally, avoiding two divergent copies of the same logic.

**45. How would you design the database schema for production (not just SQLite dev)?**
Tables for `robots`, `tasks`, `stations` (typed pickup/delivery/charging),
`inventory_items`, `task_events` (audit trail with per-state timestamps),
and `robot_telemetry` (time-series). Index `tasks` on `(status,
created_at)` for queue queries and `robot_telemetry` on `(robot_id,
timestamp)` for time-series lookups — sketched in
`docs/architecture/system_architecture.md`.

**46. What would you monitor in production that you don't track now?**
API latency/error rates, WebSocket connection counts and drop rate,
simulation tick duration (to catch the sim thread falling behind
real-time), and battery-critical event frequency as an operational health
signal, not just a simulation metric.

**47. How do you handle a WebSocket client disconnecting mid-stream?**
`WebSocketDisconnect` is caught explicitly in `ws_state()`, removing the
connection from the manager's active list — the background simulation
loop is unaffected either way, since it doesn't depend on any client being
connected.

**48. Why didn't you containerize and actually deploy this?**
No Docker was installed in this development environment, and a real AWS
deployment requires credentials and infrastructure decisions that are the
user's to make, not something to do unprompted on their behalf. I wrote
Dockerfiles/compose/deployment docs to the point where someone with
Docker/AWS access could pick them up directly, and said so explicitly
rather than claiming they'd been verified.

**49. How would you add authentication to this dashboard?**
None exists today (fine for a local dev demo). For production: JWT-based
auth on the FastAPI routes plus a WebSocket handshake that validates a
token on connect (`websocket.accept()` after checking, not before),
since query-string/cookie auth is the standard pattern for browser
WebSocket clients that can't set custom headers.

**50. What's a heat map in this context and how would you build one from your data?**
A visualization of cumulative robot traffic/dwell time per grid cell —
you'd accumulate a `rows x cols` visit-count array by incrementing the
cell each robot occupies per tick (data already available in
`_obs()`/`state_snapshot()`), then render it as a color-intensity overlay
on the existing `WarehouseMap` component — not yet built, a natural
dashboard extension.

---

## E. Coding / Technical Questions

**51. Explain the fixed-point algorithm you wrote for collision resolution, in plain terms.**
Start by assuming every robot with a path will move. Repeatedly check: is
any robot's target cell already claimed by a robot that's been forced to
stay, or lost priority to a same-target competitor, or in a same-step
swap? If so, force it to stay too — which might newly block *another*
robot next round. Repeat until a full pass changes nothing. Guaranteed to
terminate since only forward progress (locking more robots) can happen.

**52. What's a Manhattan distance heuristic and why is it admissible here?**
`|r1-r2| + |c1-c2|` — the minimum number of 4-connected grid moves between
two cells ignoring obstacles. It never overestimates true path cost
(obstacles can only make the real path longer, never shorter), so it's
admissible, which is what makes A* using it provably optimal.

**53. Why use a priority queue (heap) in your D* Lite implementation?**
To always expand the vertex with the lowest priority key next — the same
reason A* uses one — giving efficient (`O(log n)` push/pop) access to the
next node to process without scanning the whole open set each time.

**54. What's the time complexity of your collision resolver, and can it be improved?**
Worst case O(n²) per fixed-point round, O(n) rounds → O(n³) for n robots.
For small fleets (this project's default of 6) that's fine; at scale, a
spatial index (only check robots within some cell-distance) would cut the
per-round cost substantially.

**55. Why did you choose dataclasses for `Robot` and `Task`?**
They give free `__init__`, `__repr__`, and clear typed fields with
minimal boilerplate — appropriate for simple state containers with no
complex behavior beyond a couple of computed properties (`is_available`,
`needs_charging`).

**56. What testing strategy did you use, and why?**
Invariant tests (e.g., "no two robots ever share a cell," checked every
step for 100 steps) rather than only example-based assertions — these
catch the class of bug that only appears under sustained operation, which
is exactly what caught the deadlock and oscillation bugs during
development.

**57. How would you debug a flaky test in this codebase?**
Check for unseeded randomness first — `WarehouseEnv`/`TaskManager` take a
`seed`, and every test that runs the sim passes one explicitly for
reproducibility; a flaky test here would likely mean a code path bypassing
the seeded RNG.

**58. What does `np.frombuffer(...).copy()` fix in your renderer, and why was it needed?**
Matplotlib's `buffer_rgba()` returns a *view* into the canvas's live
memory. Without `.copy()`, every "saved" frame in a list is actually a
reference to the same memory, which the next `draw()` call overwrites —
so all "different" frames end up identical. This produced a 1-frame GIF
from 200 supposedly-distinct frames until I added the copy.

**59. Why does your FastAPI app use a lifespan context manager instead of `@app.on_event`?**
`@app.on_event` is deprecated in modern FastAPI/Starlette; `lifespan`
is the current recommended pattern for startup/shutdown logic (starting
the simulation thread, initializing the DB) and keeps both concerns in
one clearly-scoped function.

**60. How do you avoid circular imports between `WarehouseEnv` and the MARL wrapper?**
The MARL environment only calls `WarehouseEnv`'s *public* methods
(`tick(allocate=False)`, `assign_task()`) — it never reaches into private
internals, so the dependency is one-directional (MARL env depends on
WarehouseEnv, never the reverse).

---

## F. HR / Behavioral Questions

**61. Tell me about this project.**
A multi-agent warehouse robotics simulation covering task allocation,
path planning, reinforcement learning, a live dashboard, perception, and
research writeup — built and tested in phases rather than all at once, so
each layer was verified working before the next was added.

**62. What was the biggest challenge, and how did you overcome it?**
A multi-robot deadlock that silently froze the simulation's throughput to
zero after ~100 steps while still reporting "collisions avoided" going
up. I found it by running the sim for progressively longer horizons and
watching the metrics plateau, then traced the exact step where a 3-robot
cyclic block occurred and fixed the underlying collision-resolution logic
rather than papering over the symptom.

**63. Describe a time you found out your own solution was wrong.**
The MARL policy — I expected it to at least match the greedy baseline and
it didn't. Instead of tuning until the numbers looked good, I used SHAP
to understand *why*, which turned a disappointing result into a specific,
useful diagnosis.

**64. How do you prioritize when a project has a huge scope?**
I broke this 20-part spec into 7 phases with an explicit build order, and
committed working, tested code after each phase rather than attempting
everything simultaneously — visible in this repo's roadmap and commit
history.

**65. How do you handle being asked to do something you can't fully verify (e.g., no ROS2/Docker available)?**
Say so explicitly rather than claim it. I wrote the ROS2 nodes and
Dockerfiles to a real, buildable standard, syntax-checked what I could,
and clearly labeled what remained unverified and why — that's more useful
to whoever picks this up next than silent overclaiming.

**66. How do you handle negative results in a project or at work?**
Report them with the same rigor as positive ones. The MARL-vs-baseline
comparison here is the clearest example — I didn't retrain until it "won"
or bury the number; I diagnosed it and documented next steps.

**67. What did you learn from this project?**
That algorithms which look correct on paper (the greedy collision
resolver) can still have order-dependent bugs that only surface under
sustained load — and that explainability tools are useful for debugging
*why* a model underperforms, not just for end-user transparency.

**68. How do you stay organized across a project with this many moving parts?**
A task list mapped to explicit phases, committing after each phase with
tests passing, and a roadmap doc distinguishing "built and tested" from
"written but unverified" so nothing gets silently conflated.

**69. Why should we hire you for an AI/robotics role based on this project?**
It demonstrates end-to-end ownership — simulation, RL, backend, frontend,
perception, and research writing — plus the harder-to-teach habit of
verifying claims by actually running things and reporting what's real,
including when the result isn't flattering.

**70. Where do you want to take this project next?**
Closing the MARL-vs-baseline gap using the SHAP-informed reward-shaping
direction, then moving the validated algorithms into Gazebo for a
physics-accurate test before considering real hardware.

---

## G. Additional Research / Conceptual Questions

**71. What research gap does your project's literature survey identify?**
Across 18 surveyed papers, learned task allocation (MARL/GNN), traffic-
aware dynamic replanning, and explainability rarely appear *together* in
one system — most papers focus on one axis in isolation.

**72. What is your project's candidate novel contribution?**
Traffic-aware MARL task allocation with explainable decisions: extending
the policy's observations with local congestion signals (informed by
GNN-based approaches without requiring full GNN machinery), then applying
SHAP to explain individual allocation decisions on the dashboard — not
found combined in the surveyed literature.

**73. How do you avoid fabricating citations in academic writing?**
Every citation in `research/literature/survey.md` and the paper draft
came from an actual web search with a real title/venue/URL returned by
the search — I did not generate any citation from memory/pattern-matching
alone, and noted where I couldn't verify a detail (e.g., missing author
names) rather than inventing one.

**74. What's the difference between a systematic review and your literature survey?**
A systematic review (like the ACM Computing Surveys MRTA paper I cite)
follows a rigorous, exhaustive, often pre-registered search protocol.
Mine is a scoped survey — 18 targeted searches across this project's
specific sub-topics — useful for positioning this work, not a substitute
for a formal systematic review.

**75. Why publish a negative result at all — doesn't that weaken the paper?**
An unexplained positive result that doesn't replicate is worse for the
field than an explained negative one. Reviewers increasingly expect honest
baselines; a paper that only shows favorable comparisons under
unstated conditions is a weaker, less trustworthy contribution than one
that shows its work either way.
