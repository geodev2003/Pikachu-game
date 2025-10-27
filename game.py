# =========================================
# File: game.py
# =========================================
from __future__ import annotations
import random
import pygame
from typing import List, Optional, Tuple

from models import Tile
from config import (
    PADDING, HUD_HEIGHT, TILE_SIZE,
    LEVELS, MAX_LIVES, WRONG_CLICK_LOSS, TIMEOUT_LOSS, SCORE_MATCH
)
from board import generate_board, empty_cells
from pathfinding import can_connect


class PikachuGame:
    """
    Quản lý trạng thái game: bảng, level, thời gian, mạng, điểm, pause/gameover.
    Tương thích với main.py đã dùng nút trên màn hình (pause/resume/hint/shuffle).
    """
    def __init__(self, icons, fonts, levels=LEVELS):
        # Assets & cấu hình
        self.icons = icons
        self.fonts = fonts
        self.levels = levels
        self.sfx = None  # gắn từ main: load_sfx('sfx')

        # Trạng thái tổng
        self.max_lives = MAX_LIVES
        self.reset_all()

    # ---------- Grid origin (để center ngang) ----------
    def grid_left(self) -> int:
        screen = pygame.display.get_surface()
        sw = screen.get_width() if screen else (PADDING * 2 + self.cols * TILE_SIZE)
        gw = self.cols * TILE_SIZE
        return max(PADDING, (sw - gw) // 2)

    def grid_top(self) -> int:
        return PADDING + HUD_HEIGHT

    # ---------- Level management ----------
    def _load_level(self, idx: int):
        cfg = self.levels[idx]
        self.rows = cfg['rows']
        self.cols = cfg['cols']
        self.time_budget = float(cfg['time'])
        self.time_left = float(self.time_budget)
        self.kinds = max(2, min(cfg.get('pair_types', len(self.icons)), len(self.icons)))

        self.board = generate_board(self.rows, self.cols, self.kinds)
        self.selected: List[Tuple[int, int]] = []
        self.matches = 0
        self.moves_made = 0
        self.hints_used = 0
        self.message = f"Level {idx+1} – Good luck!"
        self.path_overlay: Optional[List[Tuple[int, int]]] = None
        self.state = 'playing'  # 'playing' | 'paused' | 'gameover' | 'cleared'

    def next_level(self):
        if self.level_index + 1 < len(self.levels):
            self.level_index += 1
            self._load_level(self.level_index)
        else:
            self.state = 'cleared'
            self.message = '🏆 You finished all levels!'

    def reset_level(self):
        self._load_level(self.level_index)

    def reset_all(self):
        self.score = 0
        self.lives = self.max_lives
        self.level_index = 0
        self._load_level(self.level_index)

    # ---------- Core helpers ----------
    def coords_to_cell(self, x: int, y: int) -> Optional[Tuple[int, int]]:
        gx = (x - self.grid_left()) // TILE_SIZE
        gy = (y - self.grid_top()) // TILE_SIZE
        if 0 <= gy < self.rows and 0 <= gx < self.cols:
            return (gy, gx)
        return None

    def any_moves_available(self) -> bool:
        return bool(self.find_hint(return_positions=False))

    def find_hint(self, return_positions=True) -> Optional[Tuple[Tuple[int, int], Tuple[int, int]]]:
        positions_by_kind = {}
        for r in range(self.rows):
            for c in range(self.cols):
                k = self.board[r][c].kind
                if k == -1:
                    continue
                positions_by_kind.setdefault(k, []).append((r, c))
        for k, pos in positions_by_kind.items():
            n = len(pos)
            for i in range(n):
                for j in range(i + 1, n):
                    p1, p2 = pos[i], pos[j]
                    path = can_connect(self.board, p1, p2)
                    if path:
                        return (p1, p2) if return_positions else True
        return None

    def remove_pair(self, a: Tuple[int, int], b: Tuple[int, int]):
        self.board[a[0]][a[1]].kind = -1
        self.board[b[0]][b[1]].kind = -1
        self.matches += 1
        self.moves_made += 1
        self.score += SCORE_MATCH
        self.message = "Nice! +100"
        if self.sfx:
            self.sfx.on_match()

    def shuffle(self):
        left = [(r, c, self.board[r][c].kind) for r in range(self.rows) for c in range(self.cols) if self.board[r][c].kind != -1]
        kinds = [k for _, _, k in left]
        random.shuffle(kinds)
        for i, (r, c, _) in enumerate(left):
            self.board[r][c].kind = kinds[i]
        self.message = "Shuffled!"
        if self.sfx:
            self.sfx.on_shuffle()

    def is_cleared(self) -> bool:
        return empty_cells(self.board) == self.rows * self.cols

    # ---------- Lives / Timer ----------
    def wrong_attempt(self):
        self.lives -= WRONG_CLICK_LOSS
        if self.lives <= 0:
            self.lives = 0
            self.game_over("💀 Out of lives!")
        else:
            self.message = f"Wrong! -{WRONG_CLICK_LOSS} life (left: {self.lives})"
            if self.sfx:
                self.sfx.on_fail()

    def timeout(self):
        self.lives -= TIMEOUT_LOSS
        if self.lives <= 0:
            self.lives = 0
            self.game_over("⏳ Time up & no lives left!")
        else:
            self.message = f"⏳ Time up! -{TIMEOUT_LOSS} life (left: {self.lives}). Restarting level."
            if self.sfx:
                self.sfx.on_fail()
            self.reset_level()

    def update_timer(self, dt_seconds: float):
        if self.state != 'playing':
            return
        self.time_left -= dt_seconds
        if self.time_left <= 0:
            self.timeout()

    # ---------- State: pause / resume / over ----------
    def pause(self):
        if self.state == 'playing':
            self.state = 'paused'
            self.message = "Paused."

    def resume(self):
        if self.state == 'paused':
            self.state = 'playing'
            self.message = "Resume!"

    def game_over(self, reason: str = "Game Over"):
        self.state = 'gameover'
        self.message = f"{reason}"
        if self.sfx:
            self.sfx.on_fail()
