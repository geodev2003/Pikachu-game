# =========================================
# File: pathfinding.py
# =========================================
from collections import deque
from typing import List, Optional, Tuple
from models import Tile
from board import with_padding

DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # up, right, down, left


def can_connect(board: List[List[Tile]], a: Tuple[int, int], b: Tuple[int, int]) -> Optional[List[Tuple[int, int]]]:
    if a == b:
        return None
    ar, ac = a
    br, bc = b
    if board[ar][ac].kind == -1 or board[br][bc].kind == -1:
        return None
    if board[ar][ac].kind != board[br][bc].kind:
        return None

    padded = with_padding(board)
    sa, sb = (ar + 1, ac + 1), (br + 1, bc + 1)

    def is_empty(rr, cc):
        if (rr, cc) == sa or (rr, cc) == sb:
            return True
        return padded[rr][cc].kind == -1

    visited = [[[False] * 4 for _ in range(len(padded[0]))] for __ in range(len(padded))]
    q = deque()

    for d, (dr, dc) in enumerate(DIRS):
        nr, nc = sa[0] + dr, sa[1] + dc
        if 0 <= nr < len(padded) and 0 <= nc < len(padded[0]) and is_empty(nr, nc):
            q.append((nr, nc, d, 0, [sa, (nr, nc)]))
            visited[nr][nc][d] = True

    while q:
        r, c, d, turns, path = q.popleft()
        if (r, c) == sb:
            return path
        dr, dc = DIRS[d]
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(padded) and 0 <= nc < len(padded[0]) and not visited[nr][nc][d] and is_empty(nr, nc):
            visited[nr][nc][d] = True
            q.append((nr, nc, d, turns, path + [(nr, nc)]))
        if turns < 2:
            for nd, (tr, tc) in enumerate(DIRS):
                if nd == d:
                    continue
                nr, nc = r + tr, c + tc
                if 0 <= nr < len(padded) and 0 <= nc < len(padded[0]) and not visited[nr][nc][nd] and is_empty(nr, nc):
                    visited[nr][nc][nd] = True
                    q.append((nr, nc, nd, turns + 1, path + [(nr, nc)]))
    return None
