import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from simulation.warehouse_sim.grid import WarehouseGrid
from simulation.warehouse_sim.planners.astar import astar
from simulation.warehouse_sim.planners.dstar_lite import DStarLite, dstar_lite_path
from simulation.warehouse_sim.planners.rrt_star import RRTStar, rrt_star_path


def _sample_start_goal(grid):
    start = next(
        (r, c) for r in range(grid.rows) for c in range(grid.cols) if grid.is_free((r, c))
    )
    goal = grid.delivery_points[0]
    return start, goal


def test_dstar_lite_matches_astar_path_length_on_static_grid():
    grid = WarehouseGrid(rows=12, cols=16)
    start, goal = _sample_start_goal(grid)

    a_path = astar(start, goal, grid.neighbors)
    d_path = dstar_lite_path(start, goal, grid.neighbors)

    assert a_path is not None
    assert d_path is not None
    # Both are shortest-path algorithms on the same uniform-cost graph —
    # lengths must match even if the specific tied route differs.
    assert len(a_path) == len(d_path)
    assert d_path[0] == start
    assert d_path[-1] == goal
    for cell in d_path:
        assert grid.is_free(cell)


def test_dstar_lite_returns_none_when_unreachable():
    grid = WarehouseGrid(rows=12, cols=16)
    start, _ = _sample_start_goal(grid)
    unreachable = next(iter(grid.shelves))
    assert dstar_lite_path(start, unreachable, grid.neighbors) is None


def test_dstar_lite_incremental_replan_after_new_obstacle():
    grid = WarehouseGrid(rows=12, cols=16)
    start, goal = _sample_start_goal(grid)

    planner = DStarLite(start, goal, grid.neighbors)
    original_path = planner.get_path()
    assert original_path is not None

    # Block the very next cell on the original path (excluding start/goal)
    # and force a replan; the new path must route around it.
    if len(original_path) > 2:
        blocked_cell = original_path[1]
        planner.update_obstacles(newly_blocked={blocked_cell}, newly_freed=set())
        new_path = planner.get_path()
        assert new_path is not None
        assert blocked_cell not in new_path
        for cell in new_path:
            assert grid.is_free(cell) or cell == goal


def test_rrt_star_finds_a_collision_free_path():
    grid = WarehouseGrid(rows=12, cols=16)
    start, goal = _sample_start_goal(grid)

    path = rrt_star_path(
        start, goal, grid.rows, grid.cols, grid.shelves, max_iters=2000, seed=1
    )
    assert path is not None
    assert len(path) >= 2

    planner = RRTStar(
        start=(float(start[0]), float(start[1])),
        goal=(float(goal[0]), float(goal[1])),
        bounds=(0, grid.rows - 1, 0, grid.cols - 1),
        obstacles=grid.shelves,
        seed=1,
    )
    for p in path:
        assert not planner._in_collision(p)


def test_rrt_star_returns_none_for_impossible_start():
    grid = WarehouseGrid(rows=12, cols=16)
    shelf = next(iter(grid.shelves))
    goal = grid.delivery_points[0]
    path = rrt_star_path(
        shelf, goal, grid.rows, grid.cols, grid.shelves, max_iters=200, seed=1
    )
    assert path is None


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
