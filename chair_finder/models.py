"""Data models for floor plan elements."""

from dataclasses import dataclass
from typing import Set, Tuple

Coord = Tuple[int, int]


@dataclass
class RoomLabel:
    """Room label extracted from floor plan."""

    name: str
    row: int
    col: int


@dataclass
class Chair:
    """Chair found in floor plan."""

    type: str
    row: int
    col: int


@dataclass
class FloorPlan:
    """Complete floor plan data."""

    grid: list[list[str]]
    labels: list[RoomLabel]
    chairs: list[Chair]
    label_cells: Set[Coord]
    walkable: list[list[bool]]
