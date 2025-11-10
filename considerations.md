### General rules
The general rules are assumed by reading the task's description and looking at the provided plan data.
- Wall characters: `- / | \`
- corner / vertices: `+`
- only allow Manhatten connections, NOT Chebyshev connections for a walkable path
- labels are represented by `(` `room_text` `)`
- chairs are labeled by `W`, `P`, `S`, `C`
NOTE: Not every error case was considered for this assignment. However, the ``--verbose` flag should provide additional information if the algorithm results in ambiguities.
---
## Wall Definitions and Problems
### Proper Walls
Ideally, each wall segement is represented by the four characters (`|,\,/,-`) and enclosed by a corner or vertices character (`+`). Everything else can be considered wrong.

#### Vertical Wall:
```
    +
    |
    |
    |
    |
    +
```

#### Horicontal Wall
```
+-------+
```
#### Angled Wall left / right
```
         +         +
        /           \
       /             \
      /               \
     /                 \
    +                   +
```
#### Corners:
```
    +
    |
    |
    +----+
     \
      \
       \
        +--+
```
---
### Defect Walls
In all the broken cases, the corner symbol (`+`) might be missing, be shifted or be duplicated as well.

Potential errors:
- a or multiple wall segement are shifted.
- one or multiple wall segment are added. Can be any of the 4 wall characters or vertices character (`+`).
- one or multiple wall segments are missing
- a wrong wall segement is used

---
## Room Label Definitions and Problems
Room labels are ideally represented by the two encapsulating characters `(` and `)` and placed on "free" cells. Potential artifacts and errors:
- room labels overlap with a wall
- multiple room labels in one room
- room label is not placed within a room
- encapsulation characters are incomplete or swapped
- room labels are multi-line
- room labels are rotated, meaning vertical
- room label is completely missing
---
## Chair Label Definitions and Problems
Chair labels are ideally upper case and one of the 4 allowed characters.
Potential artifacts and errors:
- chair labels are placed where a wall segement is supposed to be
- chair labels are unreachable, encapsulated by wall segments
- chair labels and room labels overlap
- chair labels are lower case
- chair labels have a wrong character, e.g. an `S` was detected as an `5`
---
## Random artifacts
There are random artifacts on the plan, which neither should be considered a wall, char or room label.