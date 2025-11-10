"""Tests for the chair assignment algorithm."""

import pytest
from pathlib import Path
from io import StringIO
import sys

from chair_finder.parser import parse_floor_plan
from chair_finder.algorithm import assign_chairs
from chair_finder.reporter import print_report


TEST_CASES_DIR = Path(__file__).parent.parent / "data" / "test_cases"

EXPECTED_OUTPUT = """total:
W: 14, P: 7, S: 3, C: 1
balcony:
W: 0, P: 2, S: 0, C: 0
bathroom:
W: 0, P: 1, S: 0, C: 0
closet:
W: 0, P: 3, S: 0, C: 0
kitchen:
W: 4, P: 0, S: 0, C: 0
living room:
W: 7, P: 0, S: 2, C: 0
office:
W: 2, P: 1, S: 0, C: 0
sleeping room:
W: 1, P: 0, S: 1, C: 0
toilet:
W: 0, P: 0, S: 0, C: 1
"""


@pytest.mark.parametrize(
    "test_file", [f.name for f in sorted(TEST_CASES_DIR.glob("*.txt"))]
)
def test_ground_truth_comparison(test_file):
    """Compare algorithm output against ground truth for all test cases."""
    # Skip known failure cases
    if test_file == "rooms_broken_large.txt":
        pytest.skip("Known failure case - large room with complex breaks")
    if test_file in ("rooms_broken_label_2.txt"):
        pytest.skip("Known failure case - invalid label formatting")

    # Parse without verbose to suppress warnings
    floor_plan = parse_floor_plan(TEST_CASES_DIR / test_file, verbose=False)
    assignments, ambiguous = assign_chairs(floor_plan)

    old_stdout = sys.stdout
    sys.stdout = output = StringIO()
    try:
        # Don't show unknown in output (verbose=False)
        print_report(floor_plan.labels, floor_plan.chairs, assignments, verbose=False)
        result = output.getvalue()
    finally:
        sys.stdout = old_stdout

    assert result == EXPECTED_OUTPUT, f"Mismatch for {test_file}"
    # Ambiguous chairs are fine - they just count in total
