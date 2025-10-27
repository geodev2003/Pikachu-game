
# =========================================
# File: config.py
# =========================================
GRID_ROWS = 10
GRID_COLS = 18
PAIR_TYPES = 24          # cap to number of PNG icons
TILE_SIZE = 48
PADDING = 20
HUD_HEIGHT = 110
WINDOW_EXTRA_WIDTH = 180 
FPS = 60
FONT_NAME = None         # default pygame font
ICON_DIR = "icon"        # folder containing .png icons
ICON_MARGIN = 10         # inner padding for icon fitting

# Colors
BG_COLOR = (18, 22, 28)
GRID_BG = (28, 34, 44)
TILE_BG = (235, 242, 255)
TILE_BORDER = (120, 140, 170)
TILE_SELECTED = (255, 227, 130)
TEXT_COLOR = (230, 240, 255)
GOOD_COLOR = (80, 220, 160)
WARN_COLOR = (255, 170, 60)
BAD_COLOR = (250, 95, 95)

UI_BTN      = (70, 140, 220)
UI_BTN_HOV  = (90, 165, 245)
UI_BTN_TXT  = (15, 30, 30)
UI_SEC      = (120, 160, 240)
UI_SEC_HOV  = (140, 180, 250)
UI_BORDER   = (200, 230, 255)
PANEL_BG    = (30, 36, 46)
PANEL_BD    = (100, 120, 150)
SHADOW_COL  = (0, 0, 0, 90)   # alpha


# Gameplay: Levels & Lives
# Each level can change grid size, time budget (seconds) and max pair types
LEVELS = [
    {"rows": 8,  "cols": 12, "time": 60, "pair_types": 12},
    {"rows": 10, "cols": 16, "time": 75, "pair_types": 18},
    {"rows": 10, "cols": 18, "time": 90, "pair_types": 24},
]
MAX_LIVES = 5
WRONG_CLICK_LOSS = 1   # lose 1 life on a wrong pair attempt
TIMEOUT_LOSS = 1       # lose 1 life when time runs out
SCORE_MATCH = 100
