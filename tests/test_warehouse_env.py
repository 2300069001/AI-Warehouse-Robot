import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from simulation.warehouse_sim.entities import RobotState
from simulation.warehouse_sim.envs.warehouse_env import WarehouseEnv
from simulation.warehouse_sim.grid import WarehouseGrid
from simulation.warehouse_sim.planners.astar import astar


def test_grid_generates_shelves_and_stations():
    grid = WarehouseGrid(rows=12, cols=16)
    assert len(grid.shelves) > 0
    assert len(grid.pickup_points) > 0
    assert len(grid.delivery_points) == 3
    assert len(grid.charging_points) == 3
    # stations must never sit on a shelf cell
    for p in grid.delivery_points + grid.charging_points + grid.pickup_points:
        assert p not in grid.shelves


def test_astar_finds_path_around_shelves():
    grid = WarehouseGrid(rows=12, cols=16)
    start = next(
        (r, c) for r in range(grid.rows) for c in range(grid.cols) if grid.is_free((r, c))
    )
    goal = grid.delivery_points[0]
    path = astar(start, goal, grid.neighbors)
    assert path is not None
    assert path[0] == start
    assert path[-1] == goal
    for cell in path:
        assert grid.is_free(cell)
    # every consecutive step must be a single 4-connected move
    for a, b in zip(path, path[1:]):
        assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


def test_astar_returns_none_when_unreachable():
    grid = WarehouseGrid(rows=12, cols=16)
    start = next(
        (r, c) for r in range(grid.rows) for c in range(grid.cols) if grid.is_free((r, c))
    )
    unreachable = next(iter(grid.shelves))  # a shelf cell has no free neighbors path *into* it
    path = astar(start, unreachable, grid.neighbors)
    assert path is None


def test_env_reset_places_robots_on_free_cells():
    env = WarehouseEnv(n_robots=6, seed=1)
    positions = [r.position for r in env.robots]
    assert len(set(positions)) == len(positions)  # no two robots share a cell
    for p in positions:
        assert env.grid.is_free(p)


def test_env_runs_without_error_and_produces_metrics():
    env = WarehouseEnv(n_robots=6, seed=1, task_spawn_probability=0.5)
    summary = env.run(150)
    assert summary["steps"] == 150
    assert summary["tasks_completed"] > 0  # with 150 steps @ p=0.5 spawn, some should complete


def test_no_two_robots_ever_occupy_the_same_cell():
    env = WarehouseEnv(n_robots=8, seed=7, task_spawn_probability=0.6)
    for _ in range(100):
        env.step()
        positions = [r.position for r in env.robots]
        assert len(set(positions)) == len(positions), "collision: two robots share a cell"


def test_robot_battery_never_goes_negative_and_charges():
    env = WarehouseEnv(
        n_robots=3, seed=3, task_spawn_probability=0.8, battery_drain_per_move=5.0,
        low_battery_threshold=30.0,
    )
    saw_charging = False
    for _ in range(300):
        env.step()
        for r in env.robots:
            assert r.battery >= 0.0
            assert r.battery <= r.max_battery
            if r.state == RobotState.CHARGING:
                saw_charging = True
    assert saw_charging


def test_task_completion_timestamps_are_consistent():
    env = WarehouseEnv(n_robots=6, seed=1, task_spawn_probability=0.5)
    env.run(200)
    for task in env.metrics.completed_tasks:
        assert task.created_at <= task.assigned_at <= task.picked_up_at <= task.completed_at


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
