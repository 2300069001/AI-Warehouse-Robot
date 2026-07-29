"""RRT* sampling-based motion planner over continuous 2D space.

A* and D* Lite plan on the discrete grid graph; RRT* is included to
represent the continuous-space planning family (relevant once the project
moves past the grid abstraction to Gazebo/Isaac Sim, where robots move
continuously rather than cell-to-cell). Shelves are treated as inflated
square obstacles in the same coordinate frame as WarehouseGrid so the three
planners can be benchmarked on the same start/goal pairs
(see simulation/compare_planners.py).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import List, Optional, Set, Tuple

Point = Tuple[float, float]
Coord = Tuple[int, int]


@dataclass
class _Node:
    point: Point
    parent: Optional[int]
    cost: float


class RRTStar:
    def __init__(
        self,
        start: Point,
        goal: Point,
        bounds: Tuple[float, float, float, float],  # (min_r, max_r, min_c, max_c)
        obstacles: Set[Coord],
        obstacle_radius: float = 0.55,
        step_size: float = 1.5,
        goal_sample_rate: float = 0.1,
        rewire_radius: float = 2.5,
        max_iters: int = 3000,
        goal_tolerance: float = 0.75,
        seed: Optional[int] = None,
    ) -> None:
        self.start = start
        self.goal = goal
        self.bounds = bounds
        self.obstacles = obstacles
        self.obstacle_radius = obstacle_radius
        self.step_size = step_size
        self.goal_sample_rate = goal_sample_rate
        self.rewire_radius = rewire_radius
        self.max_iters = max_iters
        self.goal_tolerance = goal_tolerance
        self.rng = random.Random(seed)

        self.nodes: List[_Node] = [_Node(point=start, parent=None, cost=0.0)]

    # ------------------------------------------------------------------ #
    @staticmethod
    def _dist(a: Point, b: Point) -> float:
        return math.hypot(a[0] - b[0], a[1] - b[1])

    def _in_collision(self, p: Point) -> bool:
        for (r, c) in self.obstacles:
            if self._dist(p, (float(r), float(c))) < self.obstacle_radius:
                return True
        return False

    def _segment_collision_free(self, a: Point, b: Point) -> bool:
        dist = self._dist(a, b)
        steps = max(2, int(dist / (self.obstacle_radius * 0.5)))
        for i in range(steps + 1):
            t = i / steps
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            if self._in_collision(p):
                return False
        return True

    def _sample(self) -> Point:
        if self.rng.random() < self.goal_sample_rate:
            return self.goal
        min_r, max_r, min_c, max_c = self.bounds
        return (self.rng.uniform(min_r, max_r), self.rng.uniform(min_c, max_c))

    def _nearest(self, p: Point) -> int:
        return min(range(len(self.nodes)), key=lambda i: self._dist(self.nodes[i].point, p))

    def _steer(self, from_p: Point, to_p: Point) -> Point:
        d = self._dist(from_p, to_p)
        if d <= self.step_size:
            return to_p
        t = self.step_size / d
        return (from_p[0] + (to_p[0] - from_p[0]) * t, from_p[1] + (to_p[1] - from_p[1]) * t)

    def _near_indices(self, p: Point) -> List[int]:
        return [i for i, n in enumerate(self.nodes) if self._dist(n.point, p) <= self.rewire_radius]

    # ------------------------------------------------------------------ #
    def plan(self) -> Optional[List[Point]]:
        if self._in_collision(self.start) or self._in_collision(self.goal):
            return None

        best_goal_idx: Optional[int] = None

        for _ in range(self.max_iters):
            sample = self._sample()
            nearest_idx = self._nearest(sample)
            new_point = self._steer(self.nodes[nearest_idx].point, sample)

            if not self._segment_collision_free(self.nodes[nearest_idx].point, new_point):
                continue

            near = self._near_indices(new_point)
            if not near:
                near = [nearest_idx]

            best_parent = min(
                near,
                key=lambda i: self.nodes[i].cost + self._dist(self.nodes[i].point, new_point),
            )
            new_cost = self.nodes[best_parent].cost + self._dist(
                self.nodes[best_parent].point, new_point
            )
            new_idx = len(self.nodes)
            self.nodes.append(_Node(point=new_point, parent=best_parent, cost=new_cost))

            for i in near:
                if i == best_parent:
                    continue
                candidate_cost = new_cost + self._dist(new_point, self.nodes[i].point)
                if candidate_cost < self.nodes[i].cost and self._segment_collision_free(
                    new_point, self.nodes[i].point
                ):
                    self.nodes[i].parent = new_idx
                    self.nodes[i].cost = candidate_cost

            if self._dist(new_point, self.goal) <= self.goal_tolerance:
                if best_goal_idx is None or new_cost < self.nodes[best_goal_idx].cost:
                    best_goal_idx = new_idx

        if best_goal_idx is None:
            return None
        return self._extract_path(best_goal_idx)

    def _extract_path(self, idx: int) -> List[Point]:
        path = [self.goal]
        while idx is not None:
            path.append(self.nodes[idx].point)
            idx = self.nodes[idx].parent
        path.reverse()
        return path

    def path_length(self, path: List[Point]) -> float:
        return sum(self._dist(path[i], path[i + 1]) for i in range(len(path) - 1))


def rrt_star_path(
    start: Coord,
    goal: Coord,
    grid_rows: int,
    grid_cols: int,
    shelves: Set[Coord],
    **kwargs,
) -> Optional[List[Point]]:
    planner = RRTStar(
        start=(float(start[0]), float(start[1])),
        goal=(float(goal[0]), float(goal[1])),
        bounds=(0.0, float(grid_rows - 1), 0.0, float(grid_cols - 1)),
        obstacles=shelves,
        **kwargs,
    )
    return planner.plan()
