# =========================================
# File: render.py
# =========================================
from __future__ import annotations
import math
import pygame
from typing import Dict, Tuple

from config import (
    PADDING, HUD_HEIGHT, TILE_SIZE, GRID_BG,
    TILE_BG, TILE_BORDER, TILE_SELECTED, TEXT_COLOR,
    GOOD_COLOR, BG_COLOR, FONT_NAME
)

# (Tùy chọn) nếu bạn có mở rộng chiều rộng cửa sổ
try:
    from config import WINDOW_EXTRA_WIDTH  # type: ignore
except Exception:
    WINDOW_EXTRA_WIDTH = 0

# ===== UI theme =====
UI_BLUE, UI_BLUE_HOV      = (74,144,226), (92,165,245)
UI_INDIGO, UI_INDIGO_HOV  = (122,164,255), (144,182,255)
UI_BORDER, UI_TEXT_DARK   = (210,230,255), (12,24,36)
PANEL_BG, PANEL_BD        = (30,36,46), (100,120,150)
SHADOW_COL, CYAN_LINE     = (0,0,0,90), (90,235,255)

# ===== Kích thước “chuẩn” =====
BTN_DIAM   = 48
BTN_RADIUS = BTN_DIAM // 2
BTN_GAP    = 12
BAR_HEIGHT = 28
BAR_SPACER = 16
BAR_MIN_W  = 520
BAR_MAX_W_RATIO = 0.68
BAR_MAX_W_ABS   = 960

# ===== Lazy assets =====
_BG_IMG: pygame.Surface | None = None
_COIN_IMG: pygame.Surface | None = None
HEART_FULL: pygame.Surface | None = None
HEART_EMPTY: pygame.Surface | None = None


def _load_bg() -> pygame.Surface | None:
    global _BG_IMG
    if _BG_IMG is not None:
        return _BG_IMG
    for name in ("assets/bg.jpg", "assets/bg.png"):
        try:
            _BG_IMG = pygame.image.load(name).convert()
            return _BG_IMG
        except Exception:
            pass
    return None


def _load_coin(size: int = 28) -> pygame.Surface:
    global _COIN_IMG
    if _COIN_IMG is not None and _COIN_IMG.get_width() == size:
        return _COIN_IMG
    for name in ("assets/coin.png", "assets/coin.webp"):
        try:
            img = pygame.image.load(name).convert_alpha()
            _COIN_IMG = pygame.transform.smoothscale(img, (size, size))
            return _COIN_IMG
        except Exception:
            pass
    # fallback vẽ coin
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(surf, (255,205,70), (size//2, size//2), size//2)
    pygame.draw.circle(surf, (220,170,55), (size//2, size//2), size//2, 3)
    pygame.draw.line(surf, (220,170,55), (int(size*0.45), int(size*0.25)), (int(size*0.45), int(size*0.75)), 3)
    _COIN_IMG = surf
    return _COIN_IMG


def _ensure_heart_images(target_size: int = 22) -> None:
    global HEART_FULL, HEART_EMPTY
    if HEART_FULL is not None and HEART_EMPTY is not None:
        return
    try:
        full_raw = pygame.image.load("assets/heart_full.png").convert_alpha()
        empty_raw = pygame.image.load("assets/heart_empty.png").convert_alpha()
        HEART_FULL = pygame.transform.smoothscale(full_raw, (target_size, target_size))
        HEART_EMPTY = pygame.transform.smoothscale(empty_raw, (target_size, target_size))
    except Exception:
        HEART_FULL = pygame.Surface((target_size, target_size), pygame.SRCALPHA)
        HEART_EMPTY = pygame.Surface((target_size, target_size), pygame.SRCALPHA)
        c_full, c_emp = (220,60,80), (175,185,195)
        r = target_size//3
        pygame.draw.circle(HEART_FULL, c_full, (target_size//3, target_size//3), r)
        pygame.draw.circle(HEART_FULL, c_full, (2*target_size//3, target_size//3), r)
        pygame.draw.polygon(HEART_FULL, c_full, [(int(target_size*0.1), int(target_size*0.45)),
                                                 (int(target_size*0.9), int(target_size*0.45)),
                                                 (int(target_size*0.5), int(target_size*0.95))])
        pygame.draw.circle(HEART_EMPTY, c_emp, (target_size//3, target_size//3), r, 2)
        pygame.draw.circle(HEART_EMPTY, c_emp, (2*target_size//3, target_size//3), r, 2)
        pygame.draw.polygon(HEART_EMPTY, c_emp, [(int(target_size*0.1), int(target_size*0.45)),
                                                 (int(target_size*0.9), int(target_size*0.45)),
                                                 (int(target_size*0.5), int(target_size*0.95))], 2)


# ==== Init / Window / Font ====
def init_pygame():
    try:
        pygame.mixer.pre_init(44100, -16, 2, 512)
    except Exception:
        pass
    pygame.init()
    pygame.display.set_caption("Pikachu – Python (Icons)")


def make_window(cols: int, rows: int):
    width  = PADDING * 2 + cols * TILE_SIZE + int(WINDOW_EXTRA_WIDTH)
    height = HUD_HEIGHT + PADDING * 2 + rows * TILE_SIZE
    return pygame.display.set_mode((width, height))


def make_font(size: int):
    return pygame.font.Font(FONT_NAME, size)


# ===== Background =====
def draw_background(screen):
    """Vẽ nền: ưu tiên ảnh (assets/bg.jpg|png), nếu không có thì gradient."""
    bg = _load_bg()
    if bg:
        sw, sh = screen.get_size()
        screen.blit(pygame.transform.smoothscale(bg, (sw, sh)), (0, 0))
    else:
        sw, sh = screen.get_size()
        sky = pygame.Surface((sw, sh), pygame.SRCALPHA)
        for y in range(sh):
            t = y / sh
            r = int(18 + (32-18)*t)
            g = int(48 + (130-48)*t)
            b = int(94 + (60-94)*t)
            pygame.draw.line(sky, (r,g,b), (0,y), (sw,y))
        pygame.draw.rect(sky, (56,128,64), (0, int(sh*0.65), sw, int(sh*0.35)))
        screen.blit(sky, (0,0))


# ===== Helpers =====
def _shadow_rect(screen, rect: pygame.Rect, radius=16, spread=10):
    surf = pygame.Surface((rect.w + spread*2, rect.h + spread*2), pygame.SRCALPHA)
    pygame.draw.rect(surf, SHADOW_COL, (spread, spread, rect.w, rect.h), border_radius=radius)
    screen.blit(surf, (rect.x - spread, rect.y - spread))


def _draw_round_button(screen, center: Tuple[int,int], radius: int, *, hover=False, primary=True):
    fill = (UI_BLUE_HOV if hover else UI_BLUE) if primary else (UI_INDIGO_HOV if hover else UI_INDIGO)
    pygame.draw.circle(screen, fill, center, radius)
    pygame.draw.circle(screen, UI_BORDER, center, radius, 2)


def _icon_pause(screen, center, size, color=UI_TEXT_DARK):
    cx, cy = center
    w = size//3
    h = size//2
    pad = size//8
    pygame.draw.rect(screen, color, pygame.Rect(cx-w-pad, cy-h//2, w, h), border_radius=4)
    pygame.draw.rect(screen, color, pygame.Rect(cx+pad,   cy-h//2, w, h), border_radius=4)


def _icon_hint(screen, center, size, color=UI_TEXT_DARK):
    cx, cy = center
    r = size//3
    pygame.draw.circle(screen, color, (cx, cy-4), r, 3)
    pygame.draw.rect(screen, color, (cx-r//2, cy+r-6, r, r//2), border_radius=3)


def _icon_shuffle(screen, center, size, color=UI_TEXT_DARK):
    cx, cy = center
    pygame.draw.arc(screen, color, (cx-size//2, cy-size//2, size, size), math.pi*0.1, math.pi*1.1, 3)
    pygame.draw.polygon(screen, color, [(cx+size//2-3, cy), (cx+size//2-10, cy-6), (cx+size//2-10, cy+6)])
    pygame.draw.arc(screen, color, (cx-size//2, cy-size//2, size, size), -math.pi*0.9, math.pi*0.1, 3)
    pygame.draw.polygon(screen, color, [(cx-size//2+3, cy), (cx-size//2+10, cy-6), (cx-size//2+10, cy+6)])


def _pill(screen, rect: pygame.Rect, text: str, fonts, back=(42,52,66)):
    pygame.draw.rect(screen, back, rect, border_radius=18)
    pygame.draw.rect(screen, UI_BORDER, rect, 1, border_radius=18)
    label = fonts['small'].render(text, True, TEXT_COLOR)
    screen.blit(label, (rect.x + (rect.w - label.get_width())//2,
                        rect.y + (rect.h - label.get_height())//2))


# ===== Lưới căn giữa ngang =====
def grid_origin(screen, game):
    """(ox, oy) = góc trái-trên của lưới, căn GIỮA theo chiều ngang."""
    sw, _ = screen.get_size()
    gw = TILE_SIZE * game.cols
    ox = max(PADDING, (sw - gw) // 2)
    oy = PADDING + HUD_HEIGHT
    return ox, oy


# ===== TOP LAYOUT: bar giữa, nút bên phải =====
def _compute_top_layout(screen, fonts, game):
    """
    Return (bar_rect, rects_buttons) với nút ở BÊN PHẢI thanh thời gian.
    Thứ tự: Pause (gần bar) → Hint → Shuffle (sát mép phải).
    """
    w, _ = screen.get_size()

    # Kích thước khối coin/level (chừa chỗ bên trái)
    coin_w = 36
    coins_num = game.score // 100
    c_surf = fonts['big'].render(str(coins_num), True, TEXT_COLOR)
    l_surf = fonts['small'].render(f"level:{game.level_index+1}", True, TEXT_COLOR)
    left_block_w = coin_w + 10 + max(c_surf.get_width(), l_surf.get_width())

    # Không gian phải dành cho nhóm nút
    group_w = 3*BTN_DIAM + 2*BTN_GAP
    right_reserved = group_w + PADDING

    # Miền khả dụng của time bar
    left_min = PADDING + left_block_w + 16
    right_limit = w - right_reserved
    available = max(0, right_limit - left_min)

    desired = int(w * BAR_MAX_W_RATIO)
    desired = max(BAR_MIN_W, min(desired, BAR_MAX_W_ABS))
    bar_w = min(desired, max(400, available)) if available > 0 else 400
    bar_x = left_min + max(0, (available - bar_w)//2)
    bar_y = 16
    bar_rect = pygame.Rect(bar_x, bar_y, bar_w, BAR_HEIGHT)

    # Cụm nút bên phải
    cy = bar_y + BAR_HEIGHT//2
    shuffle_cx = w - PADDING - BTN_RADIUS
    hint_cx    = shuffle_cx - (BTN_DIAM + BTN_GAP)
    pause_cx   = hint_cx    - (BTN_DIAM + BTN_GAP)

    # đảm bảo có khoảng cách với bar
    min_gap = BAR_SPACER + BTN_RADIUS
    if (pause_cx - bar_rect.right) < min_gap:
        delta = min_gap - (pause_cx - bar_rect.right)
        shuffle_cx += delta; hint_cx += delta; pause_cx += delta

    rects = {
        "pause":   pygame.Rect(pause_cx - BTN_RADIUS,  cy - BTN_RADIUS, BTN_DIAM, BTN_DIAM),
        "hint":    pygame.Rect(hint_cx  - BTN_RADIUS,  cy - BTN_RADIUS, BTN_DIAM, BTN_DIAM),
        "shuffle": pygame.Rect(shuffle_cx - BTN_RADIUS, cy - BTN_RADIUS, BTN_DIAM, BTN_DIAM),
    }
    return bar_rect, rects


def get_hud_button_rects(screen, fonts, game) -> Dict[str, pygame.Rect]:
    _, rects = _compute_top_layout(screen, fonts, game)
    return rects


def draw_time_bar(screen, fonts, game):
    bar_rect, _ = _compute_top_layout(screen, fonts, game)

    # shadow + khung
    surf = pygame.Surface((bar_rect.w + 12, bar_rect.h + 12), pygame.SRCALPHA)
    pygame.draw.rect(surf, (0,0,0,80), (6,6,bar_rect.w,bar_rect.h), border_radius=14)
    screen.blit(surf, (bar_rect.x - 6, bar_rect.y - 6))
    pygame.draw.rect(screen, (45,55,70), bar_rect, border_radius=14)
    pygame.draw.rect(screen, UI_BORDER, bar_rect, 1, border_radius=14)

    # fill
    p = max(0.0, min(1.0, (game.time_left / game.time_budget) if game.time_budget > 0 else 0.0))
    inner = pygame.Rect(bar_rect.x+3, bar_rect.y+3, bar_rect.w-6, bar_rect.h-6)
    fill = inner.copy(); fill.w = int(inner.w * p)
    pygame.draw.rect(screen, (70,175,80), fill, border_radius=12)
    rest = inner.copy(); rest.x = fill.right; rest.w = inner.right - fill.right
    if rest.w > 0:
        pygame.draw.rect(screen, (120,80,40), rest, border_radius=12)

    # text 50/60
    txt = f"{int(game.time_left)}/{int(game.time_budget)}"
    label = fonts['small'].render(txt, True, TEXT_COLOR)
    screen.blit(label, (bar_rect.x + (bar_rect.w - label.get_width())//2,
                        bar_rect.y + (bar_rect.h - label.get_height())//2))


def draw_hud(screen, fonts, game, mouse_pos: Tuple[int,int] | None = None):
    w, _ = screen.get_size()
    # Thanh HUD đặc (không trong suốt để dễ đọc)
    pygame.draw.rect(screen, GRID_BG, (0, 0, w, HUD_HEIGHT))

    bar_rect, rects = _compute_top_layout(screen, fonts, game)
    draw_time_bar(screen, fonts, game)

    # coin + level (trái)
    coin = _load_coin(30)
    screen.blit(coin, (PADDING, 20))
    coins_num = game.score // 100
    c_surf = fonts['big'].render(str(coins_num), True, TEXT_COLOR)
    screen.blit(c_surf, (PADDING + 36, 18))
    l_surf = fonts['small'].render(f"level:{game.level_index+1}", True, TEXT_COLOR)
    screen.blit(l_surf, (PADDING + 36, 56))

    # nút tròn (Pause gần bar, rồi Hint, rồi Shuffle)
    def _round_btn(rect: pygame.Rect, primary=True, hover=False, draw_icon=None):
        _draw_round_button(screen, rect.center, rect.w//2, hover=hover, primary=primary)
        if draw_icon: draw_icon(screen, rect.center, rect.w//2 + 6)

    hov = mouse_pos and rects["pause"].collidepoint(mouse_pos)
    _round_btn(rects["pause"], primary=True,  hover=bool(hov), draw_icon=_icon_pause)
    hov = mouse_pos and rects["hint"].collidepoint(mouse_pos)
    _round_btn(rects["hint"],  primary=True,  hover=bool(hov), draw_icon=_icon_hint)
    hov = mouse_pos and rects["shuffle"].collidepoint(mouse_pos)
    _round_btn(rects["shuffle"], primary=False, hover=bool(hov), draw_icon=_icon_shuffle)

    # Info & message dưới đáy HUD
    info_text = (f"Score: {game.score}   Matches: {game.matches}   "
                 f"Moves: {game.moves_made}   Hints: {game.hints_used}   Icons: {game.kinds}")
    info = fonts['small'].render(info_text, True, TEXT_COLOR)
    screen.blit(info, (PADDING, HUD_HEIGHT - info.get_height() - 6))
    msg = game.message[:44] + ("…" if len(game.message) > 44 else "")
    msg_surf = fonts['small'].render(msg, True, TEXT_COLOR)
    screen.blit(msg_surf, (w - PADDING - msg_surf.get_width(), HUD_HEIGHT - msg_surf.get_height() - 6))


# ===== GRID / TILES (căn giữa và panel mờ bằng alpha surface) =====
def tile_rect(screen, game, r, c) -> pygame.Rect:
    ox, oy = grid_origin(screen, game)
    x = ox + c * TILE_SIZE
    y = oy + r * TILE_SIZE
    return pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)


def draw_tile(screen, icon, rect: pygame.Rect, selected=False):
    base, edge, top = (230,215,180), (150,135,110), (255,245,220)
    pygame.draw.rect(screen, base, rect, border_radius=8)
    pygame.draw.rect(screen, edge, rect, 2, border_radius=8)
    pygame.draw.line(screen, top, (rect.left+4, rect.top+4), (rect.right-4, rect.top+4), 3)
    pygame.draw.line(screen, top, (rect.left+4, rect.top+4), (rect.left+4, rect.bottom-4), 3)
    if icon is not None:
        iw, ih = icon.get_size()
        screen.blit(icon, (rect.x + (rect.w - iw)//2, rect.y + (rect.h - ih)//2))
    if selected:
        pygame.draw.rect(screen, TILE_SELECTED, rect, 4, border_radius=8)


def draw_grid(screen, game):
    ox, oy = grid_origin(screen, game)
    gw = TILE_SIZE * game.cols
    gh = TILE_SIZE * game.rows

    # khung lưới với panel mờ (dùng surface có alpha để nền hiện đúng)
    frame = pygame.Rect(ox - 6, oy - 6, gw + 12, gh + 12)
    _shadow_rect(screen, frame, 16, 10)

    panel = pygame.Surface((frame.w, frame.h), pygame.SRCALPHA)
    pygame.draw.rect(panel, (22, 28, 38, 140), panel.get_rect(), border_radius=16)
    screen.blit(panel, frame.topleft)
    pygame.draw.rect(screen, (36, 46, 60), frame, 2, border_radius=16)

    # gạch
    for r in range(game.rows):
        for c in range(game.cols):
            rect = tile_rect(screen, game, r, c)
            k = game.board[r][c].kind
            icon = None if k < 0 else game.icons[k % len(game.icons)]
            draw_tile(screen, icon, rect, selected=(r, c) in game.selected)

    # path overlay (cyan)
    if game.path_overlay:
        pts = []
        for pr, pc in game.path_overlay:
            x = ox + (pc - 1) * TILE_SIZE + TILE_SIZE // 2
            y = oy + (pr - 1) * TILE_SIZE + TILE_SIZE // 2
            pts.append((x, y))
        if len(pts) >= 2:
            pygame.draw.lines(screen, CYAN_LINE, False, pts, 5)


# ===== OVERLAYS =====
def _center_panel_rect(screen, w=460, h=260):
    sw, sh = screen.get_size()
    return pygame.Rect((sw - w)//2, (sh - h)//2, w, h)


def gameover_restart_rect(screen) -> pygame.Rect:
    p = _center_panel_rect(screen)
    btn_w, btn_h = 210, 52
    return pygame.Rect(p.x + (p.w - btn_w)//2, p.y + p.h - btn_h - 26, btn_w, btn_h)


def draw_gameover_overlay(screen, fonts):
    sw, sh = screen.get_size()
    shade = pygame.Surface((sw, sh), pygame.SRCALPHA)
    shade.fill((0,0,0,160))
    screen.blit(shade, (0,0))

    p = _center_panel_rect(screen)
    _shadow_rect(screen, p, 18, 12)
    pygame.draw.rect(screen, PANEL_BG, p, border_radius=18)
    pygame.draw.rect(screen, PANEL_BD, p, 2, border_radius=18)

    title = fonts['big'].render("GAME OVER", True, (255,210,210))
    screen.blit(title, (p.x + (p.w - title.get_width())//2, p.y + 28))

    msg = fonts['small'].render("Click Restart to play again", True, (225,235,245))
    screen.blit(msg, (p.x + (p.w - msg.get_width())//2, p.y + 82))

    btn = gameover_restart_rect(screen)
    pygame.draw.rect(screen, UI_BLUE, btn, border_radius=12)
    pygame.draw.rect(screen, UI_BORDER, btn, 2, border_radius=12)
    lab = fonts['small'].render("Restart", True, UI_TEXT_DARK)
    screen.blit(lab, (btn.x + (btn.w - lab.get_width())//2, btn.y + (btn.h - lab.get_height())//2))
    return btn


def pause_resume_rect(screen) -> pygame.Rect:
    p = _center_panel_rect(screen)
    btn_w, btn_h = 210, 52
    return pygame.Rect(p.x + (p.w - btn_w)//2, p.y + p.h - btn_h - 26, btn_w, btn_h)


def draw_pause_overlay(screen, fonts):
    sw, sh = screen.get_size()
    shade = pygame.Surface((sw, sh), pygame.SRCALPHA)
    shade.fill((0,0,0,140))
    screen.blit(shade, (0,0))

    p = _center_panel_rect(screen)
    _shadow_rect(screen, p, 18, 12)
    pygame.draw.rect(screen, PANEL_BG, p, border_radius=18)
    pygame.draw.rect(screen, PANEL_BD, p, 2, border_radius=18)

    title = fonts['big'].render("PAUSED", True, (220,230,255))
    screen.blit(title, (p.x + (p.w - title.get_width())//2, p.y + 28))

    msg = fonts['small'].render("Click Resume to continue", True, (225,235,245))
    screen.blit(msg, (p.x + (p.w - msg.get_width())//2, p.y + 82))

    btn = pause_resume_rect(screen)
    pygame.draw.rect(screen, UI_INDIGO, btn, border_radius=12)
    pygame.draw.rect(screen, UI_BORDER, btn, 2, border_radius=12)
    lab = fonts['small'].render("Resume", True, UI_TEXT_DARK)
    screen.blit(lab, (btn.x + (btn.w - lab.get_width())//2, btn.y + (btn.h - lab.get_height())//2))
    return btn


# --- Level Cleared overlay ---
def levelclear_next_rect(screen) -> pygame.Rect:
    sw, sh = screen.get_size()
    p = pygame.Rect((sw - 460)//2, (sh - 260)//2, 460, 260)
    btn_w, btn_h = 220, 54
    return pygame.Rect(p.x + (p.w - btn_w)//2, p.y + p.h - btn_h - 26, btn_w, btn_h)


def draw_levelclear_overlay(screen, fonts, game):
    sw, sh = screen.get_size()
    shade = pygame.Surface((sw, sh), pygame.SRCALPHA)
    shade.fill((0,0,0,140))
    screen.blit(shade, (0,0))

    p = pygame.Rect((sw - 460)//2, (sh - 260)//2, 460, 260)
    surf = pygame.Surface((p.w + 24, p.h + 24), pygame.SRCALPHA)
    pygame.draw.rect(surf, (0,0,0,90), (12,12,p.w,p.h), border_radius=18)
    screen.blit(surf, (p.x - 12, p.y - 12))
    pygame.draw.rect(screen, PANEL_BG, p, border_radius=18)
    pygame.draw.rect(screen, PANEL_BD, p, 2, border_radius=18)

    is_last = (game.level_index + 1 >= len(game.levels))
    title_txt = "ALL LEVELS CLEARED!" if is_last else f"LEVEL {game.level_index+1} CLEARED!"
    title = fonts['big'].render(title_txt, True, (220, 235, 255))
    screen.blit(title, (p.x + (p.w - title.get_width())//2, p.y + 28))

    stat = f"Score +{game.matches * 100} | Moves {game.moves_made} | Hints {game.hints_used}"
    stat_s = fonts['small'].render(stat, True, (225,235,245))
    screen.blit(stat_s, (p.x + (p.w - stat_s.get_width())//2, p.y + 84))

    btn = levelclear_next_rect(screen)
    color = UI_INDIGO if is_last else UI_BLUE
    pygame.draw.rect(screen, color, btn, border_radius=12)
    pygame.draw.rect(screen, UI_BORDER, btn, 2, border_radius=12)
    label = "Play Again" if is_last else "Next Level"
    lab = fonts['small'].render(label, True, UI_TEXT_DARK)
    screen.blit(lab, (btn.x + (btn.w - lab.get_width())//2,
                      btn.y + (btn.h - lab.get_height())//2))
    return btn


# ===== Misc =====
def flash_message(screen, text: str, ms=650):
    """Giữ frame hiện tại trong ms mili-giây (tiện cho hiệu ứng nhỏ)."""
    pygame.display.flip()
    pygame.time.delay(ms)
