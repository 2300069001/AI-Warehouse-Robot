"""Warehouse grid layout generation.

Produces a Kiva-style grid: blocks of shelves separated by aisles, with
pickup-adjacent aisle cells, delivery (packing/shipping) stations along the
bottom edge, and charging stations along the top edge.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Set, Tuple

Coord = Tuple[int, int]


@dataclass
class WarehouseGrid:
    rows: int = 12
    cols: int = 16
    shelf_row_period: int = 3   # every 3rd row is an aisle
    shelf_col_period: int = 4   # every 4th column is an aisle
    n_delivery_stations: int = 3
    n_charging_stations: int = 3

    shelves: Set[Coord] = field(init=False, default_factory=set)
    pickup_points: List[Coord] = field(init=False, default_factory=list)
    delivery_points: List[Coord] = field(init=False, default_factory=list)
    charging_points: List[Coord] = field(init=False, default_factory=list)

    def __post_init__(self) -> None:
        self._generate_shelves()
        self._generate_stations()

    def _generate_shelves(self) -> None:
        margin = 1
        for r in range(margin, self.rows - margin):
            if r % self.shelf_row_period == 0:
                continue  # horizontal aisle row
            for c in range(margin, self.cols - margin):
                if c % self.shelf_col_period in (1, 2):
                    self.shelves.add((r, c))

        # Pickup points are the free aisle cell immediately to the left of
        # each shelf cell's block (the cell a robot stands in to pick).
        pickup_set: Set[Coord] = set()
        for (r, c) in self.shelves:
            left = (r, c - 1)
            if left not in self.shelves and self._in_bounds(left):
                pickup_set.add(left)
        self.pickup_points = sorted(pickup_set)

    def _generate_stations(self) -> None:
        bottom_row = self.rows - 1
        top_row = 0
        cols = list(range(2, self.cols - 2))

        step_d = max(1, len(cols) // self.n_delivery_stations)
        self.delivery_points = [
            (bottom_row, cols[i]) for i in range(0, len(cols), step_d)
        ][: self.n_delivery_stations]

        step_c = max(1, len(cols) // self.n_charging_stations)
        self.charging_points = [
            (top_row, cols[i]) for i in range(0, len(cols), step_c)
        ][: self.n_charging_stations]

    def _in_bounds(self, coord: Coord) -> bool:
        r, c = coord
        return 0 <= r < self.rows and 0 <= c < self.cols

    def is_free(self, coord: Coord) -> bool:
        return self._in_bounds(coord) and coord not in self.shelves

    def neighbors(self, coord: Coord) -> List[Coord]:
        r, c = coord
        candidates = [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]
        return [n for n in candidates if self.is_free(n)]
