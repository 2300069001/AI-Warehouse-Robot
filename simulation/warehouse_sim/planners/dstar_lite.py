"""D* Lite incremental path planner (Koenig & Likhachev, 2002).

Unlike A* (which replans from scratch every call), D* Lite maintains search
state across calls and only re-expands the part of the search tree affected
by edge-cost changes — the standard reason it's used for dynamic
replanning (e.g. a newly-detected obstacle) instead of repeated A*. This
implementation supports uniform-cost 4-connected grids, matching
WarehouseGrid, and exposes `update_obstacles()` for incremental replanning
when the set of blocked cells changes without needing a fresh instance.
"""

from __future__ import annotations

import heapq
from typing import Callable, Dict, List, Optional, Set, Tuple

Coord = Tuple[int, int]
Key = Tuple[float, float]

INF = float("inf")


def _manhattan(a: Coord, b: Coord) -> float:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class DStarLite:
    def __init__(
        self,
        start: Coord,
        goal: Coord,
        neighbors_fn: Callable[[Coord], List[Coord]],
        extra_blocked: Optional[Set[Coord]] = None,
    ) -> None:
        self.start = start
        self.goal = goal
        self._static_neighbors = neighbors_fn
        self.blocked: Set[Coord] = set(extra_blocked or set())

        self.g: Dict[Coord, float] = {}
        self.rhs: Dict[Coord, float] = {}
        self.km = 0.0
        self._last_start = start
        self._open: List[Tuple[Key, Coord]] = []
        self._open_set: Set[Coord] = set()

        self.rhs[self.goal] = 0.0
        self._push(self.goal, self._calc_key(self.goal))
        self.compute_shortest_path()

    # ------------------------------------------------------------------ #
    def _neighbors(self, coord: Coord) -> List[Coord]:
        return [n for n in self._static_neighbors(coord) if n not in self.blocked]

    def _g(self, u: Coord) -> float:
        return self.g.get(u, INF)

    def _rhs(self, u: Coord) -> float:
        return self.rhs.get(u, INF)

    def _calc_key(self, u: Coord) -> Key:
        m = min(self._g(u), self._rhs(u))
        return (m + _manhattan(self.start, u) + self.km, m)

    def _push(self, u: Coord, key: Key) -> None:
        heapq.heappush(self._open, (key, u))
        self._open_set.add(u)

    def _pop_min(self) -> Tuple[Key, Coord]:
        while self._open:
            key, u = self._open[0]
            if key != self._calc_key(u) and u in self._open_set:
                heapq.heappop(self._open)
                heapq.heappush(self._open, (self._calc_key(u), u))
                continue
            heapq.heappop(self._open)
            self._open_set.discard(u)
            return key, u
        return (INF, INF), self.goal

    def _top_key(self) -> Key:
        while self._open:
            key, u = self._open[0]
            if u not in self._open_set:
                heapq.heappop(self._open)
                continue
            if key != self._calc_key(u):
                heapq.heappop(self._open)
                self._push(u, self._calc_key(u))
                continue
            return key
        return (INF, INF)

    def _update_vertex(self, u: Coord) -> None:
        if u != self.goal:
            costs = [self._g(n) + 1 for n in self._neighbors(u)]
            self.rhs[u] = min(costs) if costs else INF
        if u in self._open_set:
            self._open_set.discard(u)
        if self._g(u) != self._rhs(u):
            self._push(u, self._calc_key(u))

    def compute_shortest_path(self, max_expansions: int = 200_000) -> None:
        expansions = 0
        while self._open and expansions < max_expansions:
            expansions += 1
            k_old = self._top_key()
            if k_old >= self._calc_key(self.start) and self._rhs(self.start) == self._g(self.start):
                break
            _, u = self._pop_min()
            k_new = self._calc_key(u)
            if k_old < k_new:
                self._push(u, k_new)
            elif self._g(u) > self._rhs(u):
                self.g[u] = self._rhs(u)
                for n in self._neighbors(u):
                    self._update_vertex(n)
            else:
                self.g[u] = INF
                self._update_vertex(u)
                for n in self._neighbors(u):
                    self._update_vertex(n)

    def update_obstacles(self, newly_blocked: Set[Coord], newly_freed: Set[Coord]) -> None:
        """Incrementally replan after obstacle changes, without discarding
        prior search state (the point of D* Lite over plain A*)."""
        self.km += _manhattan(self._last_start, self.start)
        self._last_start = self.start
        affected = set()
        for cell in newly_blocked | newly_freed:
            affected.add(cell)
            affected.update(self._static_neighbors(cell))
        self.blocked |= newly_blocked
        self.blocked -= newly_freed
        for u in affected:
            self._update_vertex(u)
        self.compute_shortest_path()

    def get_path(self, max_len: int = 10_000) -> Optional[List[Coord]]:
        if self._g(self.start) == INF:
            return None
        path = [self.start]
        current = self.start
        while current != self.goal and len(path) < max_len:
            neighbors = self._neighbors(current)
            if not neighbors:
                return None
            current = min(neighbors, key=lambda n: self._g(n) + 1)
            path.append(current)
        return path if path[-1] == self.goal else None


def dstar_lite_path(
    start: Coord,
    goal: Coord,
    neighbors_fn: Callable[[Coord], List[Coord]],
    extra_blocked: Optional[Set[Coord]] = None,
) -> Optional[List[Coord]]:
    """One-shot convenience wrapper matching astar()'s signature, for
    apples-to-apples comparison. For genuine incremental replanning, keep a
    DStarLite instance alive and call update_obstacles() instead."""
    planner = DStarLite(start, goal, neighbors_fn, extra_blocked)
    return planner.get_path()
