"""Small, defensive JSON persistence helpers."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SETTINGS_PATH = ROOT / "settings.json"
LEADERBOARD_PATH = ROOT / "leaderboard.json"

DEFAULT_SETTINGS = {"sound": True, "car_color": "blue", "difficulty": "Normal"}


def load_settings():
    try:
        data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        settings = DEFAULT_SETTINGS.copy()
        if isinstance(data, dict):
            settings.update(data)
        if settings["car_color"] not in ("blue", "red", "green", "yellow"):
            settings["car_color"] = "blue"
        if settings["difficulty"] not in ("Easy", "Normal", "Hard"):
            settings["difficulty"] = "Normal"
        settings["sound"] = bool(settings["sound"])
        return settings
    except (OSError, json.JSONDecodeError, TypeError):
        return DEFAULT_SETTINGS.copy()


def save_settings(settings):
    SETTINGS_PATH.write_text(json.dumps(settings, indent=2), encoding="utf-8")


def load_leaderboard():
    try:
        rows = json.loads(LEADERBOARD_PATH.read_text(encoding="utf-8"))
        if not isinstance(rows, list):
            return []
        return sorted((row for row in rows if isinstance(row, dict)),
                      key=lambda row: int(row.get("score", 0)), reverse=True)[:10]
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        return []


def save_leaderboard(rows):
    LEADERBOARD_PATH.write_text(json.dumps(rows[:10], indent=2), encoding="utf-8")