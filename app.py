# =========================================
# File: main.py
# =========================================
import pygame
from config import *
from render import (
    init_pygame, make_window, make_font, draw_background,
    draw_hud, draw_grid, draw_gameover_overlay, draw_pause_overlay,
    draw_levelclear_overlay, levelclear_next_rect,
    flash_message, get_hud_button_rects
)
from icons import load_icons
from game import PikachuGame
from pathfinding import can_connect
from sounds import load_sfx

# Thử đọc WINDOW_EXTRA_WIDTH nếu có (để tính lại cửa sổ khi qua màn)
try:
    from config import WINDOW_EXTRA_WIDTH  # type: ignore
except Exception:
    WINDOW_EXTRA_WIDTH = 0


def draw(screen, game, mouse_pos=None):
    # VẼ NỀN (ảnh hoặc gradient)
    draw_background(screen)
    # HUD + GRID + overlays tùy state
    draw_hud(screen, game.fonts, game, mouse_pos)
    draw_grid(screen, game)

    if game.state == 'gameover':
        draw_gameover_overlay(screen, game.fonts)
    elif game.state == 'paused':
        draw_pause_overlay(screen, game.fonts)
    elif game.state == 'level_cleared':
        draw_levelclear_overlay(screen, game.fonts, game)


def rebuild_window_if_needed(screen, game):
    # Phải tính đúng như make_window
    w_expected = PADDING * 2 + game.cols * TILE_SIZE + int(WINDOW_EXTRA_WIDTH)
    h_expected = HUD_HEIGHT + PADDING * 2 + game.rows * TILE_SIZE
    cur_w, cur_h = screen.get_size()
    if (cur_w != w_expected) or (cur_h != h_expected):
        return make_window(game.cols, game.rows)
    return screen


def main():
    init_pygame()
    # Cửa sổ ban đầu theo level đầu tiên
    first = LEVELS[0]
    screen = make_window(first['cols'], first['rows'])
    clock = pygame.time.Clock()

    fonts = {
        'small': make_font(20),
        'big': make_font(28),
    }

    icons = load_icons(ICON_DIR, TILE_SIZE - ICON_MARGIN)
    sfx = load_sfx('sfx')

    game = PikachuGame(icons, fonts)
    game.sfx = sfx

    running = True
    while running:
        dt_ms = clock.tick(FPS)
        dt = dt_ms / 1000.0
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # --- Click chuột ---
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                # Khi đang chơi: click HUD buttons + click vào ô
                if game.state == 'playing':
                    rects = get_hud_button_rects(screen, game.fonts, game)
                    # Pause
                    if rects["pause"].collidepoint(event.pos):
                        if game.sfx: game.sfx.on_click()
                        game.pause()
                        continue
                    # Hint
                    if rects["hint"].collidepoint(event.pos):
                        if game.sfx: game.sfx.on_hint()
                        hint = game.find_hint()
                        if hint:
                            a, b = hint
                            path = can_connect(game.board, a, b)
                            game.path_overlay = path
                            game.hints_used += 1
                            game.message = "Hint: try highlighting pair!"
                            pygame.time.set_timer(pygame.USEREVENT + 1, 800, loops=1)
                        else:
                            game.message = "No moves! Press Shuffle."
                        continue
                    # Shuffle
                    if rects["shuffle"].collidepoint(event.pos):
                        if game.sfx: game.sfx.on_shuffle()
                        game.shuffle()
                        game.path_overlay = None
                        continue

                    # Click vào lưới
                    cell = game.coords_to_cell(*event.pos)
                    if not cell:
                        continue
                    r, c = cell
                    if game.board[r][c].kind == -1:
                        continue
                    if cell in game.selected:
                        game.selected.remove(cell)
                        continue
                    game.selected.append(cell)
                    if len(game.selected) == 2:
                        a, b = game.selected
                        path = can_connect(game.board, a, b)
                        if path:
                            game.path_overlay = path
                            draw(screen, game, mouse_pos)
                            pygame.display.flip()
                            pygame.time.delay(120)
                            game.remove_pair(a, b)
                            game.selected.clear()
                            game.path_overlay = None

                            # Hết nước đi thì shuffle
                            if not game.any_moves_available() and not game.is_cleared():
                                flash_message(screen, "No moves! Shuffling...", 500)
                                game.shuffle()

                            # Clear level -> show overlay Level Cleared
                            if game.is_cleared():
                                if game.sfx: game.sfx.on_win()
                                game.state = 'level_cleared'
                                game.message = "Level cleared!"
                        else:
                            # Sai -> trừ mạng
                            game.selected.clear()
                            game.wrong_attempt()

                # Overlay: Level Cleared -> Next
                elif game.state == 'level_cleared':
                    btn = levelclear_next_rect(screen)
                    if btn.collidepoint(event.pos):
                        is_last = (game.level_index + 1 >= len(game.levels))
                        if is_last:
                            game.reset_all()
                        else:
                            game.next_level()
                        screen = rebuild_window_if_needed(screen, game)

                # Overlay: Pause -> Resume
                elif game.state == 'paused':
                    from render import pause_resume_rect
                    if pause_resume_rect(screen).collidepoint(event.pos):
                        game.resume()

                # Overlay: Game Over -> Restart
                elif game.state == 'gameover':
                    from render import gameover_restart_rect
                    if gameover_restart_rect(screen).collidepoint(event.pos):
                        game.reset_all()
                        screen = rebuild_window_if_needed(screen, game)

            # --- Key (tuỳ chọn) ---
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    if game.state == 'gameover':
                        game.reset_all()
                        screen = rebuild_window_if_needed(screen, game)
                    elif game.state == 'level_cleared':
                        is_last = (game.level_index + 1 >= len(game.levels))
                        if is_last:
                            game.reset_all()
                        else:
                            game.next_level()
                        screen = rebuild_window_if_needed(screen, game)
                    else:
                        game.reset_level()

            elif event.type == pygame.USEREVENT + 1:
                game.path_overlay = None

        # Timer chỉ chạy khi playing (đã xử lý trong game.update_timer)
        game.update_timer(dt)

        # Vẽ frame
        draw(screen, game, mouse_pos)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
