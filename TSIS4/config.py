"""Shared game and PostgreSQL configuration."""

import os

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 720
CELL_SIZE = 20
GRID_COLUMNS = 30
GRID_ROWS = 30
ARENA_X = (WINDOW_WIDTH - GRID_COLUMNS * CELL_SIZE) // 2
ARENA_Y = 70
ARENA_WIDTH = GRID_COLUMNS * CELL_SIZE
ARENA_HEIGHT = GRID_ROWS * CELL_SIZE
POINTS_PER_LEVEL = 5
BASE_FPS = 5
FPS_STEP = 2
FOOD_TYPES = (
    {"weight": 1, "color": (220, 30, 30), "life": 9000, "chance": 60},
    {"weight": 2, "color": (255, 165, 0), "life": 6000, "chance": 30},
    {"weight": 3, "color": (180, 60, 255), "life": 4000, "chance": 10},
)
ITEM_LIFETIME_MS = 8000
POWER_DURATION_MS = 5000

DATABASE_URL = os.environ.get("DATABASE_URL")