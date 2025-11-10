"""Output formatting for chair counts."""

import sys

from .models import Chair

CHAIR_TYPES = ("W", "P", "S", "C")


def print_report(
    labels: list,
    chairs: list[Chair],
    assignments: dict[int, str],
    verbose: bool = False,
) -> None:
    """Print chair counts per room."""
    room_counts, total_counts, unknown_counts = _count_chairs(
        labels, chairs, assignments
    )

    # total
    print("total:")
    print(_format_counts(total_counts))

    # per room (alphabetically)
    for room in sorted(room_counts.keys(), key=str.lower):
        print(f"{room}:")
        print(_format_counts(room_counts[room]))

    # unknown (only in verbose mode)
    if verbose and any(unknown_counts.values()):
        print("unknown:")
        print(_format_counts(unknown_counts))


def print_ambiguous(chairs: list[Chair], ambiguous: dict[int, list[str]]) -> None:
    """Print ambiguous chairs to stderr."""
    if not ambiguous:
        return

    sys.stderr.write("Ambiguous chairs detected:\n")
    for idx, rooms in ambiguous.items():
        chair = chairs[idx]
        sys.stderr.write(
            f"  Chair {chair.type} at ({chair.row}, {chair.col}) -> {', '.join(rooms)}\n"
        )


def _count_chairs(
    labels: list, chairs: list[Chair], assignments: dict[int, str]
) -> tuple[dict[str, dict[str, int]], dict[str, int], dict[str, int]]:
    """Count chairs by type for each room."""
    room_counts = {label.name: {ct: 0 for ct in CHAIR_TYPES} for label in labels}
    unknown_counts = {ct: 0 for ct in CHAIR_TYPES}
    total_counts = {ct: 0 for ct in CHAIR_TYPES}

    for idx, chair in enumerate(chairs):
        total_counts[chair.type] += 1
        room = assignments.get(idx)
        if room:
            room_counts[room][chair.type] += 1
        else:
            unknown_counts[chair.type] += 1

    return room_counts, total_counts, unknown_counts


def _format_counts(counts: dict[str, int]) -> str:
    """Format chair counts as string."""
    return ", ".join(f"{ct}: {counts[ct]}" for ct in CHAIR_TYPES)
