"""Chair assignment algorithm using tapered probe thickness."""

from collections import deque
from dataclasses import dataclass
from typing import Set

from .models import Coord, FloorPlan, RoomLabel

# algorithm Configuration
MAX_TIGHTNESS = 8  # good heuristic; assumes max probe width of 8 (already as thick as some possible rooms)
INFINITY = float("inf")


@dataclass
class AlgorithmConfig:
    """Configuration for chair assignment algorithm."""

    max_tightness: int = MAX_TIGHTNESS
    enable_tapering: bool = True


def _mark_room_reachable(mask: int, room_id: int) -> int:
    """Mark that a room can reach a cell."""
    return mask | (1 << room_id)


def _is_room_reachable(mask: int, room_id: int) -> bool:
    """Check if a room can reach a cell."""
    return bool(mask & (1 << room_id))


def _get_reachable_rooms(mask: int, num_rooms: int) -> list[int]:
    """Get list of room IDs that can reach a cell."""
    return [i for i in range(num_rooms) if _is_room_reachable(mask, i)]


def assign_chairs(
    plan: FloorPlan, config: AlgorithmConfig = AlgorithmConfig()
) -> tuple[dict[int, str], dict[int, list[str]]]:
    """Assign chairs to rooms using iterative probe thickness.

    Returns:
        assignments: {chair_idx: room_name}
        ambiguous: {chair_idx: [possible_room_names]}
    """
    if not plan.labels:
        raise ValueError("No room labels found")

    if not plan.chairs:
        return {}, {}

    room_seeds = [_find_walkable_seed(label, plan.walkable) for label in plan.labels]

    chair_positions = {(chair.row, chair.col) for chair in plan.chairs}
    distance_to_chairs = _compute_distance_to_chairs(plan.walkable, chair_positions)

    assignments: dict[int, str] = {}
    ambiguous: dict[int, list[str]] = {}
    unassigned_chairs = set(range(len(plan.chairs)))

    # iteratively increase probe thickness to block larger gaps in walls
    for current_thickness in range(1, config.max_tightness + 1):
        # 1: flood-fill from each room with current probe thickness
        room_reachability = _flood_fill_from_rooms(
            plan.walkable,
            room_seeds,
            distance_to_chairs,
            current_thickness,
            config.enable_tapering,
        )

        # 2: try to assign each remaining chair
        newly_assigned = []
        for chair_idx in unassigned_chairs:
            chair = plan.chairs[chair_idx]
            reachability_bits = room_reachability[chair.row][chair.col]

            # chair not reachable by any room for now
            if reachability_bits == 0:
                continue

            # find which rooms can reach this chair
            reachable_room_ids = _get_reachable_rooms(
                reachability_bits, len(plan.labels)
            )
            reachable_room_names = [plan.labels[i].name for i in reachable_room_ids]

            # exactly one room can reach it - assign!
            if len(reachable_room_names) == 1:
                assignments[chair_idx] = reachable_room_names[0]
                ambiguous.pop(chair_idx, None)
                newly_assigned.append(chair_idx)
            # multiple rooms can reach it - mark as ambiguous
            else:
                ambiguous[chair_idx] = reachable_room_names

        # 3: remove successfully assigned chairs
        for chair_idx in newly_assigned:
            unassigned_chairs.remove(chair_idx)

        # 4: stop if all chairs assigned
        if not unassigned_chairs:
            break

    # keep track of ambiguity
    for chair_idx in unassigned_chairs:
        ambiguous.setdefault(chair_idx, [])

    return assignments, ambiguous


def _find_walkable_seed(label: RoomLabel, walkable: list[list[bool]]) -> Coord:
    """Find nearest walkable cell to label using BFS."""
    rows, cols = len(walkable), len(walkable[0]) if walkable else 0
    label_position = (label.row, label.col)

    # check if label is already on walkable space
    is_in_bounds = 0 <= label_position[0] < rows and 0 <= label_position[1] < cols
    if is_in_bounds and walkable[label_position[0]][label_position[1]]:
        return label_position

    # BFS to find nearest walkable cell
    visited = {label_position}
    queue: deque[Coord] = deque([label_position])

    while queue:
        current_row, current_col = queue.popleft()

        for row_delta, col_delta in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            next_row = current_row + row_delta
            next_col = current_col + col_delta
            next_position = (next_row, next_col)

            is_in_bounds = 0 <= next_row < rows and 0 <= next_col < cols
            if is_in_bounds and next_position not in visited:
                visited.add(next_position)
                if walkable[next_row][next_col]:
                    return next_position
                queue.append(next_position)

    raise ValueError(f"No walkable cell for room '{label.name}'")


def _compute_distance_to_chairs(
    walkable: list[list[bool]], chairs: Set[Coord]
) -> list[list[float]]:
    """Compute Manhattan distance to nearest chair using multi-source BFS."""
    rows, cols = len(walkable), len(walkable[0]) if walkable else 0
    distance = [[INFINITY] * cols for _ in range(rows)]

    queue: deque[Coord] = deque(chairs)
    for chair_row, chair_col in chairs:
        distance[chair_row][chair_col] = 0

    while queue:
        current_row, current_col = queue.popleft()
        current_distance = distance[current_row][current_col]

        for row_delta, col_delta in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            next_row = current_row + row_delta
            next_col = current_col + col_delta

            is_in_bounds = 0 <= next_row < rows and 0 <= next_col < cols
            is_walkable = walkable[next_row][next_col] if is_in_bounds else False

            if is_in_bounds and is_walkable:
                new_distance = current_distance + 1
                if distance[next_row][next_col] > new_distance:
                    distance[next_row][next_col] = new_distance
                    queue.append((next_row, next_col))

    return distance


def _flood_fill_from_rooms(
    walkable: list[list[bool]],
    room_seeds: list[Coord],
    distance_to_chairs: list[list[float]],
    probe_thickness: int,
    enable_tapering: bool = True,
) -> list[list[int]]:
    """BFS flood-fill from each room with tapered probe thickness.

    The probe thins down near chairs to reach furniture in tight spaces.

    Returns:
        Bitmask grid indicating which rooms can reach each cell.
    """
    rows, cols = len(walkable), len(walkable[0]) if walkable else 0
    room_reachability = [[0] * cols for _ in range(rows)]
    queue: deque[tuple[int, int, int]] = deque()

    # initialize: seed each room at its starting position
    for room_id, (seed_row, seed_col) in enumerate(room_seeds):
        room_reachability[seed_row][seed_col] = _mark_room_reachable(
            room_reachability[seed_row][seed_col], room_id
        )
        queue.append((seed_row, seed_col, room_id))

    # BFS flood-fill with probe thickness constraints
    while queue:
        current_row, current_col, room_id = queue.popleft()

        for row_delta, col_delta in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            next_row = current_row + row_delta
            next_col = current_col + col_delta

            is_in_bounds = 0 <= next_row < rows and 0 <= next_col < cols
            is_walkable = walkable[next_row][next_col] if is_in_bounds else False

            if not (is_in_bounds and is_walkable):
                continue

            distance_to_nearest_chair = distance_to_chairs[next_row][next_col]
            if enable_tapering:
                required_thickness = min(
                    probe_thickness, max(1, int(distance_to_nearest_chair))
                )
            else:
                required_thickness = probe_thickness

            can_pass = _has_enough_clearance(
                walkable,
                current_row,
                current_col,
                next_row,
                next_col,
                required_thickness,
            )
            if not can_pass:
                continue

            if _is_room_reachable(room_reachability[next_row][next_col], room_id):
                continue

            room_reachability[next_row][next_col] = _mark_room_reachable(
                room_reachability[next_row][next_col], room_id
            )
            queue.append((next_row, next_col, room_id))

    return room_reachability


def _has_enough_clearance(
    walkable: list[list[bool]],
    from_row: int,
    from_col: int,
    to_row: int,
    to_col: int,
    thickness: int,
) -> bool:
    """Check if probe can pass with required perpendicular clearance."""
    if thickness == 1:
        return True

    rows, cols = len(walkable), len(walkable[0]) if walkable else 0
    clearance_offset = (thickness - 1) // 2

    if to_row != from_row:
        for col in range(to_col - clearance_offset, to_col + clearance_offset + 1):
            is_in_bounds = 0 <= col < cols
            is_clear = walkable[to_row][col] if is_in_bounds else False
            if not is_clear:
                return False

    elif to_col != from_col:
        for row in range(to_row - clearance_offset, to_row + clearance_offset + 1):
            is_in_bounds = 0 <= row < rows
            is_clear = walkable[row][to_col] if is_in_bounds else False
            if not is_clear:
                return False

    return True
