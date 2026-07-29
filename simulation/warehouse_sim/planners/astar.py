"""A* path planning over the warehouse grid (4-connected, unit cost)."""

from __future__ import annotations

import heapq
from typing import Callable, List, Optional, Tuple

Coord = Tuple[int, int]


def _manhattan(a: Coord, b: Coord) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(
    start: Coord,
    goal: Coord,
    neighbors_fn: Callable[[Coord], List[Coord]],
    extra_blocked: Optional[set] = None,
) -> Optional[List[Coord]]:
    """Return a path (list of coords, start..goal inclusive) or None.

    neighbors_fn(coord) -> free adjacent coords (static obstacles already
    excluded). extra_blocked is an optional set of coords to additionally
    avoid (e.g. other robots' current positions), used for dynamic
    re-planning around temporary obstacles.
    """
    if start == goal:
        return [start]

    extra_blocked = extra_blocked or set()
    open_heap: List[Tuple[int, int, Coord]] = [(_manhattan(start, goal), 0, start)]
    came_from: dict = {}
    g_score = {start: 0}
    visited: set = set()

    while open_heap:
        _, g, current = heapq.heappop(open_heap)
        if current in visited:
            continue
        visited.add(current)

        if current == goal:
            path = [current]
            while path[-1] != start:
                path.append(came_from[path[-1]])
            path.reverse()
            return path

        for nxt in neighbors_fn(current):
            if nxt in extra_blocked and nxt != goal:
                continue
            tentative_g = g + 1
            if tentative_g < g_score.get(nxt, float("inf")):
                g_score[nxt] = tentative_g
                came_from[nxt] = current
                priority = tentative_g + _manhattan(nxt, goal)
                heapq.heappush(open_heap, (priority, tentative_g, nxt))

    return None
