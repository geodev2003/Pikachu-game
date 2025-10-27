
# =========================================
# File: board.py
# =========================================
import random
from typing import List
from models import Tile


def generate_board(rows: int, cols: int, kinds: int) -> List[List[Tile]]:
    total = rows * cols
    if total % 2 != 0:
        raise ValueError("Grid cells must be even for pairing.")

    pool: List[int] = []
    per_kind_pairs = (total // 2) // kinds
    leftovers = (total // 2) - per_kind_pairs * kinds

    for k in range(kinds):
        pool.extend([k, k] * per_kind_pairs)
    for _ in range(leftovers):
        k = random.randrange(kinds)
        pool.extend([k, k])

    random.shuffle(pool)

    board: List[List[Tile]] = []
    idx = 0
    for r in range(rows):
        row: List[Tile] = []
        for c in range(cols):
            row.append(Tile(kind=pool[idx]))
            idx += 1
        board.append(row)
    return board


def with_padding(board: List[List[Tile]]) -> List[List[Tile]]:
    rows, cols = len(board), len(board[0])
    empty_row = [Tile(-1) for _ in range(cols + 2)]
    padded = [empty_row.copy()]
    for r in range(rows):
        padded.append([Tile(-1)] + [Tile(board[r][c].kind) for c in range(cols)] + [Tile(-1)])
    padded.append(empty_row.copy())
    return padded


def empty_cells(board: List[List[Tile]]) -> int:
    return sum(1 for r in range(len(board)) for c in range(len(board[0])) if board[r][c].kind == -1)

