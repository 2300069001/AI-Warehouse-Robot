"""Matplotlib-based renderer for WarehouseEnv (static frame + RGB array)."""

from __future__ import annotations

from typing import Optional

import matplotlib

matplotlib.use("Agg")  # headless-safe backend; demo.py switches if needed
import matplotlib.pyplot as plt
import numpy as np

from .entities import RobotState
from .envs.warehouse_env import WarehouseEnv

ROBOT_COLORS = plt.get_cmap("tab10")


def render_frame(env: WarehouseEnv, ax: Optional[plt.Axes] = None) -> plt.Figure:
    if ax is None:
        fig, ax = plt.subplots(figsize=(8, 6))
    else:
        fig = ax.figure
    ax.clear()

    ax.set_xlim(-0.5, env.grid.cols - 0.5)
    ax.set_ylim(-0.5, env.grid.rows - 0.5)
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.set_title(f"Warehouse Simulation — t={env.t}  pending={len(env.task_manager.pending)}")

    for (r, c) in env.grid.shelves:
        ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, color="#666666"))

    for (r, c) in env.grid.delivery_points:
        ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, color="#2ecc71", alpha=0.6))
    for (r, c) in env.grid.charging_points:
        ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, color="#f1c40f", alpha=0.6))

    for robot in env.robots:
        r, c = robot.position
        color = ROBOT_COLORS(robot.robot_id % 10)
        ax.add_patch(plt.Circle((c, r), 0.35, color=color, zorder=5))
        ax.text(c, r, str(robot.robot_id), ha="center", va="center", color="white",
                fontsize=8, zorder=6)
        battery_frac = robot.battery / robot.max_battery
        ax.add_patch(
            plt.Rectangle(
                (c - 0.4, r + 0.42), 0.8 * battery_frac, 0.08,
                color="#2ecc71" if battery_frac > 0.3 else "#e74c3c", zorder=6,
            )
        )
        if robot.state == RobotState.CHARGING:
            ax.text(c, r - 0.5, "chg", ha="center", va="center", fontsize=6, color="#f1c40f")

    ax.set_xticks([])
    ax.set_yticks([])
    return fig


def render_rgb_array(env: WarehouseEnv, fig: Optional[plt.Figure] = None) -> np.ndarray:
    if fig is None:
        ax = None
    else:
        ax = fig.axes[0] if fig.axes else fig.add_subplot(111)
    fig = render_frame(env, ax=ax)
    fig.canvas.draw()
    width, height = fig.canvas.get_width_height()
    # .copy(): buffer_rgba() is a view into the canvas's live memory, which
    # is overwritten on the next draw() — without copying, every stored
    # frame ends up aliasing the same (final) buffer.
    buf = np.frombuffer(fig.canvas.buffer_rgba(), dtype=np.uint8).copy()
    return buf.reshape(height, width, 4)[:, :, :3]
