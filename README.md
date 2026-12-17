# Dial-bucket A* meets bidirectional BFS

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Gyokuen01/maze-dial-astar-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Gyokuen01/maze-dial-astar-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Entry for the make.fun bounty
[Fastest Python 3.13 Maze Shortest-Path Solver](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447).

`main.py` reads every maze in `/input/<id>.in` and writes one shortest-path
length per maze to `/output/<id>.out` (-1 when the exit is unreachable).

How it stays fast:

- The grid is the raw input bytes. `#` is 35 and each row's newline is 10,
  while `.`, `S` and `E` are all above 35, so a single comparison separates
  open cells from walls, row ends and visited cells. The newline column
  blocks row wrap-around, and one appended padding row absorbs steps off
  the top and bottom edges.
- A maze with no walls answers with the Manhattan distance directly.
- Sparse mazes run A* with the Manhattan heuristic. Every step changes
  f = g + h by 0 or +2, so the priority queue is just two lists (dial
  buckets) — no heap. Queued cells pack their index and signed distance
  to the goal into one int. If A* expands more than a third of the grid
  (a sealed-off exit), it aborts to the fallback.
- Dense mazes (perfect mazes, serpentines, thick random walls) run
  bidirectional breadth-first search, expanding one level at a time from
  whichever frontier is smaller.
