## Chair Counter CLI

Command-line helper to count chair types overall and per room from the ASCII floor plans Apartment And Chair Delivery Limited uses.

## General Thoughts and Considerations
- Assumptions based on the task's text:
  - chair counting is more crucial, as production and delivery depends on it
  - chair assignment is less risky, as manual on-site correction is easier
  - old system, expecting corrupted plans and require proper output
- Based on these, the algorithm was defined with these priorities:
  - ensure that every chair is found
  - even when chair assignment is ambiguous, it must be considered in total count
  - assume that the plans might be broken: walls, room labels, chair labels, artifacts
  - plans which still fail, should be flagged for later human revisit. For this task neither over- nor under-estimating chairs is good, as both are cases are linked with high costs. A second human check might be more economic
  - the `--verbose` flag allows to display ambigiouties and errors. By default they are skipped and the total chair count is prioritized 
- Some considerations regarding floor plan corruptions can be seen [here](considerations.md). NOTE: not every case was addressed for this assignment. For further development, and especially edge-case handling, more room-data would be required.

## Setup (for development)

Clone the repository:

```powershell
git clone <repository-url>
```

In general it is not necessary to install any additional python dependencies, except for the testing. If you want to, create a virtual environment and install the package with development dependencies:

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .[dev]
```

**Linux/macOS (bash):**
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

This installs the `chair-finder` package in editable mode along with `pytest` and `black` for development.

## Usage

### Run

The script is run as required. By default, (non-breaking) errors and ambiguities are suppressed. Via the `--verbose` flag, this additional information becomes visible.

```bash
python main.py data/rooms.txt
```

```bash
python main.py data/rooms.txt --verbose
```

## Algorithm

The solution uses an **iterative probe thickness algorithm with tapering** to handle broken walls in ASCII floor plans.

### Key Features

1. **Probe Thickness Progression**: Start with a thin "probe" (thickness=1) and gradually increase thickness (up to 8)
2. **Gap Blocking**: Thicker probes cannot pass through wide gaps created by broken walls (e.g., 3+ missing characters)
3. **Tapering Near Chairs**: Probe thickness decreases near chairs to ensure furniture in tight spaces remains reachable
4. **BFS Flood-Fill**: Each iteration performs BFS from room labels, marking which rooms can reach each cell
5. **Assignment**: Chairs reachable by exactly one room are assigned; ambiguous chairs are reported
6. **Room Labels**: Basic checks for room labels. In the `--verbose` mode, the user will be warned about corrupted labes
7. **Chair Labels**: Every cell which is in the chair library and NOT part of a label is considered a chair

### Complexity

- **Time**: O(T × R × C × N) where:
  - T = MAX_TIGHTNESS iterations (8)
  - R×C = grid dimensions
  - N = number of rooms (for bitmask operations)
- **Space**: O(R × C) for reachable/distance grids

### Performance Optimizations (Future Considerations)

If processing larger floor plans or many files, consider:

1. **Early Termination**: Stop iterations once all chairs are assigned *(implemented)*
2. **Adaptive Thickness**: Analyze gap sizes to determine optimal MAX_TIGHTNESS dynamically *(open)*
3. **Spatial Indexing**: Use quadtrees for large sparse grids *(open)*
5. **Parallel Processing**: Process multiple floor plans concurrently *(open)*

Current implementation prioritizes **clarity and correctness** over micro-optimizations, suitable for the given problem scale. Moreover, a solid base-line for further development.

### Limitations
- Optimized for up to 64 rooms (bitmask efficiency)
- can not handle vertical or multi-line room labels
- larger wall gaps, especially slanted walls will still cause ambiguities
- chairs with non-existing labels won't be detected
- no active wall correction, difficulties if legal pathways are smaller than illegal gaps
- no room size or shape heuristics
- tabs and other whitespace variations are not considered
- room for more error handling (data, parsing, etc.)

### Future Steps
1. **Revisit Floor Plans**: evaluate existing floor plans. Qualitative and quantitative analysis of errors / edge cases and deduct clear requirements from it.
2. **Algorithm Improvement**: some examples (based on know limitations)
    1. add global floor plan correction
    2. improve room label parsing and room association logic
    3. add logic layer to reduce the chance for ambiguities
3. **Testing**: improve the testing with unit and integration tests

## Testing

Key test cases:
- `test_algorithm.py`: Integration tests against provided ground truth data
