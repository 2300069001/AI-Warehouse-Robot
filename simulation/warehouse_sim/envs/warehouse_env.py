"""Multi-agent warehouse simulation environment.

This is the Phase 1 deterministic-baseline environment: greedy nearest-robot
task allocation + A* path planning + reservation-based collision avoidance
+ battery-aware charging dispatch. It is structured so that the allocation
step (`TaskManager.allocate`) and the planning step (`astar`) can each be
swapped for learned policies (MARL, D* Lite, RRT*) in later phases without
touching the rest of the simulation loop.
"""

from __future__ import annotations

import random
from typing import Dict, List, Optional, Tuple

from ..entities import Robot, RobotState, TaskStatus
from ..grid import WarehouseGrid
from ..metrics import MetricsTracker
from ..planners.astar import astar
from ..task_manager import TaskManager

Coord = Tuple[int, int]


def manhattan(a: Coord, b: Coord) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class WarehouseEnv:
    def __init__(
        self,
        n_robots: int = 6,
        rows: int = 12,
        cols: int = 16,
        task_spawn_probability: float = 0.3,
        max_pending_tasks: int = 20,
        battery_drain_per_move: float = 1.0,
        charge_rate: float = 15.0,
        low_battery_threshold: float = 20.0,
        critical_battery_threshold: float = 8.0,
        deadlock_threshold: int = 4,
        seed: Optional[int] = None,
    ) -> None:
        self.n_robots = n_robots
        self.rows = rows
        self.cols = cols
        self.task_spawn_probability = task_spawn_probability
        self.max_pending_tasks = max_pending_tasks
        self.battery_drain_per_move = battery_drain_per_move
        self.charge_rate = charge_rate
        self.low_battery_threshold = low_battery_threshold
        self.critical_battery_threshold = critical_battery_threshold
        self.deadlock_threshold = deadlock_threshold
        self.rng = random.Random(seed)

        self.grid: WarehouseGrid
        self.robots: List[Robot] = []
        self.task_manager: TaskManager
        self.metrics: MetricsTracker
        self.t = 0

        self.reset(seed=seed)

    # ------------------------------------------------------------------ #
    # Lifecycle
    # ------------------------------------------------------------------ #
    def reset(self, seed: Optional[int] = None) -> Dict:
        if seed is not None:
            self.rng = random.Random(seed)

        self.grid = WarehouseGrid(rows=self.rows, cols=self.cols)
        self.t = 0
        self.metrics = MetricsTracker()
        self.task_manager = TaskManager(
            pickup_points=self.grid.pickup_points,
            delivery_points=self.grid.delivery_points,
            spawn_probability=self.task_spawn_probability,
            max_pending=self.max_pending_tasks,
            rng=self.rng,
        )

        free_cells = [
            (r, c)
            for r in range(self.rows)
            for c in range(self.cols)
            if self.grid.is_free((r, c))
        ]
        start_cells = self.rng.sample(free_cells, self.n_robots)
        self.robots = [
            Robot(
                robot_id=i,
                position=start_cells[i],
                low_battery_threshold=self.low_battery_threshold,
            )
            for i in range(self.n_robots)
        ]
        return self._obs()

    # ------------------------------------------------------------------ #
    # Step
    # ------------------------------------------------------------------ #
    def step(self) -> Dict:
        return self.tick(allocate=True)

    def tick(self, allocate: bool = True) -> Dict:
        """One simulation tick. Pass allocate=False to skip the built-in
        greedy allocator when an external allocator (e.g. a MARL policy,
        see envs/marl_task_env.py) is driving task assignment instead via
        assign_task(). Movement, collision resolution, deadlock recovery,
        battery/charging, and arrivals always run either way — only task
        *assignment* is swappable."""
        self.t += 1

        self.task_manager.maybe_spawn_task(self.t)
        if allocate:
            self._allocate_tasks()
        self._dispatch_low_battery_robots()
        self._break_deadlocks()
        distance_this_step, collisions_this_step = self._resolve_and_move()
        self._handle_arrivals()

        self.metrics.record_step(distance_this_step, collisions_this_step)
        return self._obs()

    def run(self, n_steps: int) -> Dict[str, float]:
        for _ in range(n_steps):
            self.step()
        return self.metrics.summary()

    def assign_task(self, robot: Robot, task) -> bool:
        """Public hook for external allocators: assign a specific pending
        task to a specific available robot. Returns False (task left
        untouched) if the pickup point is unreachable."""
        path = astar(robot.position, task.pickup, self.grid.neighbors)
        if path is None:
            return False
        robot.current_task = task
        robot.state = RobotState.TO_PICKUP
        robot.path = path[1:]
        task.assigned_at = self.t
        task.assigned_robot = robot.robot_id
        task.status = TaskStatus.ASSIGNED
        if task in self.task_manager.pending:
            self.task_manager.pending.remove(task)
        return True

    # ------------------------------------------------------------------ #
    # Internals
    # ------------------------------------------------------------------ #
    def _allocate_tasks(self) -> None:
        assignments = self.task_manager.allocate(self.robots, self.t, manhattan)
        for robot, task in assignments:
            if not self.assign_task(robot, task):
                # Unreachable pickup point: return the task to the queue.
                task.status = TaskStatus.PENDING
                task.assigned_robot = None
                task.assigned_at = None
                self.task_manager.pending.append(task)

    def _dispatch_low_battery_robots(self) -> None:
        for robot in self.robots:
            if robot.state == RobotState.IDLE and robot.needs_charging:
                self._send_to_charge(robot)
            elif (
                robot.state in (RobotState.TO_PICKUP, RobotState.TO_DELIVERY)
                and robot.battery <= self.critical_battery_threshold
            ):
                # Battery critical mid-task: abort and requeue the task
                # rather than let the robot strand itself at 0 charge.
                task = robot.current_task
                if task is not None:
                    task.status = TaskStatus.PENDING
                    task.assigned_robot = None
                    task.assigned_at = None
                    if task.status != TaskStatus.COMPLETED:
                        self.task_manager.pending.append(task)
                robot.current_task = None
                self._send_to_charge(robot)

    def _send_to_charge(self, robot: Robot) -> None:
        nearest = min(self.grid.charging_points, key=lambda p: manhattan(robot.position, p))
        path = astar(robot.position, nearest, self.grid.neighbors)
        if path:
            robot.state = RobotState.TO_CHARGE
            robot.path = path[1:]

    def _resolve_and_move(self) -> Tuple[int, int]:
        """Fixed-point conflict resolution.

        A naive single pass (process robots in priority order, greedily
        claiming cells) is unsound: a robot can be granted a cell that a
        not-yet-processed robot ends up unable to vacate, producing two
        robots on the same cell. Instead we iteratively lock robots that
        provably cannot move (their target is occupied by an already-locked
        robot, lost a vertex-conflict to a higher-priority robot, or is
        attempting a same-step swap with another robot) and re-check until
        no more robots can be locked. This always converges since each
        round either locks at least one more robot or the loop ends.
        """
        by_id: Dict[int, Robot] = {r.robot_id: r for r in self.robots}
        desired: Dict[int, Optional[Coord]] = {r.robot_id: r.next_step() for r in self.robots}
        locked: Dict[int, bool] = {r.robot_id: desired[r.robot_id] is None for r in self.robots}

        def resting_cell(rid: int) -> Coord:
            return by_id[rid].position if locked[rid] else desired[rid]

        changed = True
        while changed:
            changed = False
            for r in self.robots:
                rid = r.robot_id
                if locked[rid]:
                    continue
                target = desired[rid]
                conflict = False
                for other in self.robots:
                    oid = other.robot_id
                    if oid == rid:
                        continue
                    if resting_cell(oid) == target and (locked[oid] or oid < rid):
                        conflict = True
                        break
                    if (
                        not locked[oid]
                        and other.position == target
                        and desired[oid] == r.position
                    ):
                        conflict = True  # same-step swap: physically impossible
                        break
                if conflict:
                    locked[rid] = True
                    changed = True

        distance = 0
        collisions = 0
        for r in self.robots:
            wanted_to_move = desired[r.robot_id] is not None
            if not locked[r.robot_id]:
                r.advance()
                r.battery = max(0.0, r.battery - self.battery_drain_per_move)
                distance += 1
                r.blocked_steps = 0
            else:
                if wanted_to_move:
                    collisions += 1
                    r.blocked_steps += 1
                else:
                    r.blocked_steps = 0

        return distance, collisions

    def _break_deadlocks(self) -> None:
        """Sidestep-and-replan for robots stuck too long behind opposing
        traffic on a static A* path (e.g. two robots facing off in a
        single-width aisle). This is a minimal traffic-management heuristic;
        Phase 2 replaces it with D* Lite / learned dynamic replanning."""
        occupied = {r.position for r in self.robots}
        for robot in self.robots:
            # Per-robot jitter on the trigger point: two robots deadlocked
            # against each other (e.g. a same-step swap) accumulate
            # blocked_steps in lockstep. With an identical threshold they
            # both sidestep on the same tick and immediately re-collide,
            # oscillating forever. Offsetting the threshold by robot_id
            # desynchronizes them so one commits to waiting while the other
            # passes.
            effective_threshold = self.deadlock_threshold + (robot.robot_id % 3)
            if robot.blocked_steps < effective_threshold or not robot.path:
                continue

            candidates = [
                n for n in self.grid.neighbors(robot.position)
                if n not in occupied and n != robot.path[0]
            ]
            if not candidates:
                continue

            sidestep = self.rng.choice(candidates)
            goal = robot.path[-1]
            # Only the sidestep cell itself needs to be currently free; the
            # rest of the route is replanned ignoring other robots (same as
            # normal task-assignment planning) since they are dynamic, not
            # static, obstacles — per-step collision resolution handles the
            # rest. Requiring a full route around every other stuck robot
            # here would make sidesteps fail inside exactly the jammed
            # clusters they're meant to relieve.
            new_path = astar(sidestep, goal, self.grid.neighbors)
            if new_path is None:
                continue

            robot.path = [sidestep] + new_path[1:]
            robot.blocked_steps = 0
            occupied.discard(robot.position)
            occupied.add(sidestep)

    def _handle_arrivals(self) -> None:
        for robot in self.robots:
            if robot.path:
                continue  # still en route

            if robot.state == RobotState.TO_PICKUP and robot.current_task is not None:
                task = robot.current_task
                if robot.position == task.pickup:
                    task.picked_up_at = self.t
                    task.status = TaskStatus.PICKED_UP
                    path = astar(robot.position, task.delivery, self.grid.neighbors)
                    robot.state = RobotState.TO_DELIVERY
                    robot.path = (path[1:] if path else [])

            elif robot.state == RobotState.TO_DELIVERY and robot.current_task is not None:
                task = robot.current_task
                if robot.position == task.delivery:
                    task.completed_at = self.t
                    task.status = TaskStatus.COMPLETED
                    self.metrics.record_completion(task)
                    robot.tasks_completed += 1
                    robot.current_task = None
                    robot.state = RobotState.IDLE

            elif robot.state == RobotState.TO_CHARGE:
                if robot.position in self.grid.charging_points:
                    robot.state = RobotState.CHARGING

            if robot.state == RobotState.CHARGING:
                robot.battery = min(robot.max_battery, robot.battery + self.charge_rate)
                if robot.battery >= robot.max_battery:
                    robot.state = RobotState.IDLE

    # ------------------------------------------------------------------ #
    # Observation
    # ------------------------------------------------------------------ #
    def _obs(self) -> Dict:
        return {
            "t": self.t,
            "robots": [
                {
                    "id": r.robot_id,
                    "position": r.position,
                    "battery": r.battery,
                    "state": r.state.name,
                    "tasks_completed": r.tasks_completed,
                }
                for r in self.robots
            ],
            "pending_tasks": len(self.task_manager.pending),
        }
