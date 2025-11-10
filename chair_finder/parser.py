"""Parse ASCII floor plans into structured data."""

import sys
from pathlib import Path
from typing import Set

from .models import Chair, Coord, FloorPlan, RoomLabel

WALL_CHARS = {"|", "-", "+", "/", "\\"}
CHAIR_TYPES = ("W", "P", "S", "C")


def parse_floor_plan(path: Path, verbose: bool = False) -> FloorPlan:
    """
    Load and parse ASCII floor plan file.

    Args:
        path: Path to ASCII floor plan file
        verbose: If True, show warnings about label issues

    Returns:
        Parsed FloorPlan with grid, labels, chairs, and walkable mask

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is empty or has critical errors
    """
    if not path.exists():
        raise FileNotFoundError(f"Floor plan file not found: {path}")

    try:
        grid = _read_grid(path)
    except UnicodeDecodeError as e:
        raise ValueError(f"Invalid file encoding (expected UTF-8): {e}")

    if not grid:
        raise ValueError("Floor plan file is empty")

    labels, label_cells = _find_labels(grid, verbose=verbose)
    if not labels:
        raise ValueError(
            "No room labels found in floor plan (expected format: '(room name)')"
        )

    chairs = _find_chairs(grid, label_cells)
    walkable = _build_walkable_mask(grid)

    return FloorPlan(
        grid=grid,
        labels=labels,
        chairs=chairs,
        label_cells=label_cells,
        walkable=walkable,
    )


def _read_grid(path: Path) -> list[list[str]]:
    """Load ASCII floor plan, normalizing line lengths."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        return []
    width = max(len(line) for line in lines)
    return [list(line.ljust(width)) for line in lines]


def _find_labels(
    grid: list[list[str]], verbose: bool = False
) -> tuple[list[RoomLabel], Set[Coord]]:
    """Find all room labels like and their positions."""
    labels: list[RoomLabel] = []
    label_cells: Set[Coord] = set()
    seen_names: Set[str] = set()

    for r, row in enumerate(grid):
        row_str = "".join(row)
        start = 0

        while True:
            open_idx = row_str.find("(", start)
            if open_idx == -1:
                break
            close_idx = row_str.find(")", open_idx + 1)
            if close_idx == -1:
                # unclosed parenthesis - warn and skip
                if verbose:
                    preview = row_str[open_idx : open_idx + 20].replace("\n", "")
                    sys.stderr.write(
                        f"Warning: Unclosed room label at row {r + 1}, col {open_idx + 1}: '{preview}...' (skipped)\n"
                    )
                break

            name = row_str[open_idx + 1 : close_idx].strip()
            if not name:
                # empty label - warn and skip
                if verbose:
                    sys.stderr.write(
                        f"Warning: Empty room label at row {r + 1}, col {open_idx + 1} (skipped)\n"
                    )
                start = close_idx + 1
                continue

            if name in seen_names:
                # duplicate - warn and skip
                if verbose:
                    sys.stderr.write(
                        f"Warning: Duplicate room name '{name}' found at row {r + 1} (skipped)\n"
                    )
                start = close_idx + 1
                continue

            seen_names.add(name)
            center_col = (open_idx + close_idx) // 2
            labels.append(RoomLabel(name=name, row=r, col=center_col))
            for c in range(open_idx, close_idx + 1):
                label_cells.add((r, c))

            start = close_idx + 1

    return labels, label_cells


def _find_chairs(grid: list[list[str]], label_cells: Set[Coord]) -> list[Chair]:
    """Find all chairs, excluding those in label cells."""
    chairs = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in CHAIR_TYPES and (r, c) not in label_cells:
                chairs.append(Chair(type=ch, row=r, col=c))
    return chairs


def _build_walkable_mask(grid: list[list[str]]) -> list[list[bool]]:
    """Create walkability mask: True for walkable, False for walls."""
    return [[cell not in WALL_CHARS for cell in row] for row in grid]
