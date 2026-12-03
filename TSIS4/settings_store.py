"""Load and save local Pygame preferences."""

import json
from pathlib import Path

SETTINGS_FILE = Path(__file__).resolve().parent / "settings.json"
DEFAULT_SETTINGS = {"snake_color": [70, 210, 130], "grid_overlay": True, "sound": True}
COLOR_PRESETS = {
    "Green": [70, 210, 130],
    "Blue": [70, 150, 240],
    "Purple": [175, 100, 230],
    "Orange": [245, 155, 65],
}


def load_settings():
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        settings = DEFAULT_SETTINGS.copy()
        if isinstance(data, dict):
            settings.update(data)
        color = settings.get("snake_color")
        if (not isinstance(color, list) or len(color) != 3 or
                any(not isinstance(channel, int) or not 0 <= channel <= 255 for channel in color)):
            settings["snake_color"] = DEFAULT_SETTINGS["snake_color"][:]
        settings["grid_overlay"] = bool(settings["grid_overlay"])
        settings["sound"] = bool(settings["sound"])
        return settings
    except (OSError, json.JSONDecodeError, TypeError):
        return {**DEFAULT_SETTINGS, "snake_color": DEFAULT_SETTINGS["snake_color"][:]}


def save_settings(settings):
    SETTINGS_FILE.write_text(json.dumps(settings, indent=2), encoding="utf-8")