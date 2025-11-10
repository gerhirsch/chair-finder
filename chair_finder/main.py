"""
Chair finder for ASCII floor plans with broken walls.

Algorithm: Iterative probe thickness with tapering
- Starts with thin probe (thickness=1) that passes through small gaps
- Gradually increases thickness to block larger gaps in walls
- Tapers probe near chairs to reach furniture in tight spaces
- Assigns chairs when reachable by exactly one room

Usage:
    basic output:
    python -m chair_finder.main data/rooms.txt
    python main.py data/rooms.txt
    verbose output with warnings:
    python -m chair_finder.main data/rooms.txt --verbose
    python main.py data/rooms.txt --verbose
"""

import argparse
import sys
from pathlib import Path

from .algorithm import assign_chairs
from .parser import parse_floor_plan
from .reporter import print_ambiguous, print_report


def main() -> None:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Count chairs per room from ASCII floor plans"
    )
    parser.add_argument("path", type=Path, help="Path to floor plan file")
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Show warnings about ambiguous chairs and label issues",
    )
    args = parser.parse_args()

    try:
        # parse floor plan
        plan = parse_floor_plan(args.path, verbose=args.verbose)

        # assign chairs to rooms
        assignments, ambiguous = assign_chairs(plan)

        # print results

        print_report(plan.labels, plan.chairs, assignments, verbose=args.verbose)
        if args.verbose:
            print_ambiguous(plan.chairs, ambiguous)

    except (FileNotFoundError, ValueError) as e:
        sys.stderr.write(f"Error: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
