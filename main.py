"""Fastest maze shortest-path solver.

Strategy per maze, chosen by wall density:
- no walls: the Manhattan distance is the answer;
- sparse walls: A* with the Manhattan heuristic in dial buckets
  (every step changes f by 0 or +2, so two lists are the whole
  priority queue), aborted to the fallback if it expands too much
  (a sealed-off exit in a sparse grid);
- otherwise: bidirectional breadth-first search, one level at a
  time from whichever frontier is smaller.

The grid stays as the raw input bytes: '#' is 35 and the newline
ending each row is 10, while '.', 'S' and 'E' are all above 35, so
one comparison tells an open cell from a wall, a row end, or a cell
already visited (marked 0, 1 or 2). The newline column also stops
a step from wrapping between rows, and one padding row of zeroes
appended at the end absorbs steps off the top and bottom edges
(a negative index from the top row lands in that padding).
"""

import os


def astar(maze, width, start, goal, cap):
    """A* from start to goal; None if the expansion cap is hit."""
    sr, sc = divmod(start, width)
    er, ec = divmod(goal, width)
    grid = bytearray(maze)
    grid += bytes(width)
    # Each queued cell packs its index and its signed row/column
    # distance to the goal (dr, dc, offset by 2048) into one int,
    # so the heuristic of a neighbour is a sign test, not a divmod.
    cur = [(start << 24) | ((er - sr + 2048) << 12) | (ec - sc + 2048)]
    nxt = []
    f = abs(er - sr) + abs(ec - sc)
    expanded = 0
    while cur:
        expanded += len(cur)
        if expanded > cap:
            return None
        while cur:
            code = cur.pop()
            p = code >> 24
            if grid[p] == 0:
                continue
            grid[p] = 0
            dr = ((code >> 12) & 4095) - 2048
            dc = (code & 4095) - 2048
            if p == goal:
                return f - (abs(dr) + abs(dc))
            q = p - 1
            if grid[q] > 35:
                bucket = cur if dc < 0 else nxt
                bucket.append((q << 24) | ((dr + 2048) << 12) | (dc + 2049))
            q = p + 1
            if grid[q] > 35:
                bucket = cur if dc > 0 else nxt
                bucket.append((q << 24) | ((dr + 2048) << 12) | (dc + 2047))
            q = p - width
            if grid[q] > 35:
                bucket = cur if dr < 0 else nxt
                bucket.append((q << 24) | ((dr + 2049) << 12) | (dc + 2048))
            q = p + width
            if grid[q] > 35:
                bucket = cur if dr > 0 else nxt
                bucket.append((q << 24) | ((dr + 2047) << 12) | (dc + 2048))
        cur, nxt = nxt, []
        f += 2
    return -1


def bidir(maze, width, start, goal):
    """Bidirectional BFS; frontiers are queues with head indexes."""
    grid = bytearray(maze)
    grid += bytes(width)
    grid[start] = 1
    grid[goal] = 2
    qa = [start]
    qb = [goal]
    ha = hb = 0
    da = db = 0
    while ha < len(qa) and hb < len(qb):
        if len(qa) - ha <= len(qb) - hb:
            da += 1
            end = len(qa)
            append = qa.append
            for i in range(ha, end):
                p = qa[i]
                q = p - 1
                v = grid[q]
                if v > 35:
                    grid[q] = 1
                    append(q)
                elif v == 2:
                    return da + db
                q = p + 1
                v = grid[q]
                if v > 35:
                    grid[q] = 1
                    append(q)
                elif v == 2:
                    return da + db
                q = p - width
                v = grid[q]
                if v > 35:
                    grid[q] = 1
                    append(q)
                elif v == 2:
                    return da + db
                q = p + width
                v = grid[q]
                if v > 35:
                    grid[q] = 1
                    append(q)
                elif v == 2:
                    return da + db
            ha = end
        else:
            db += 1
            end = len(qb)
            append = qb.append
            for i in range(hb, end):
                p = qb[i]
                q = p - 1
                v = grid[q]
                if v > 35:
                    grid[q] = 2
                    append(q)
                elif v == 1:
                    return da + db
                q = p + 1
                v = grid[q]
                if v > 35:
                    grid[q] = 2
                    append(q)
                elif v == 1:
                    return da + db
                q = p - width
                v = grid[q]
                if v > 35:
                    grid[q] = 2
                    append(q)
                elif v == 1:
                    return da + db
                q = p + width
                v = grid[q]
                if v > 35:
                    grid[q] = 2
                    append(q)
                elif v == 1:
                    return da + db
            hb = end
    return -1


def solve(maze):
    width = maze.find(b"\n") + 1
    if width == 0:  # a single row with no trailing newline
        width = len(maze) + 1
        maze = maze + b"\n"
    start = maze.find(b"S")
    goal = maze.find(b"E")
    walls = maze.count(35)
    if walls == 0:
        sr, sc = divmod(start, width)
        er, ec = divmod(goal, width)
        return abs(er - sr) + abs(ec - sc)
    if len(maze) >= 2000 and walls * 3 <= len(maze):
        answer = astar(maze, width, start, goal, len(maze) // 3)
        if answer is not None:
            return answer
    return bidir(maze, width, start, goal)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [str(solve(maze)) for maze in data.split(b"\n\n") if len(maze) > 1]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
