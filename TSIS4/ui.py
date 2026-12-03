"""Pygame-only screens for the Snake game."""

import pygame

from config import WINDOW_HEIGHT, WINDOW_WIDTH
from settings_store import COLOR_PRESETS

BG = (12, 17, 24)
PANEL = (27, 38, 49)
TEXT = (242, 244, 237)
MUTED = (168, 181, 190)
ACCENT = (73, 190, 132)


class GameUI:
    def __init__(self, screen):
        self.screen = screen
        self.title = pygame.font.SysFont("Verdana", 42, bold=True)
        self.font = pygame.font.SysFont("Verdana", 18, bold=True)
        self.small = pygame.font.SysFont("Verdana", 14)
        self.tiny = pygame.font.SysFont("Verdana", 11)
        self.name_rect = pygame.Rect(210, 205, 380, 48)
        self.name_focus = True
        self.menu_buttons = {
            "play": pygame.Rect(280, 285, 240, 48),
            "leaderboard": pygame.Rect(280, 345, 240, 48),
            "settings": pygame.Rect(280, 405, 240, 48),
            "quit": pygame.Rect(280, 465, 240, 48),
        }
        self.back_button = pygame.Rect(28, WINDOW_HEIGHT - 64, 130, 42)
        self.save_button = pygame.Rect(WINDOW_WIDTH - 188, WINDOW_HEIGHT - 64, 160, 42)
        self.gameover_buttons = {
            "retry": pygame.Rect(205, 440, 180, 50),
            "menu": pygame.Rect(415, 440, 180, 50),
        }

    def _background(self, subtitle=""):
        self.screen.fill(BG)
        pygame.draw.circle(self.screen, (22, 51, 53), (680, 125), 150)
        pygame.draw.circle(self.screen, (26, 36, 55), (100, 610), 190)
        self._text("SNAKE", self.title, TEXT, (WINDOW_WIDTH // 2, 100))
        if subtitle:
            self._text(subtitle, self.small, MUTED, (WINDOW_WIDTH // 2, 148))

    def _text(self, value, font, color, center):
        image = font.render(str(value), True, color)
        self.screen.blit(image, image.get_rect(center=center))

    def _button(self, rect, label, color=ACCENT):
        pygame.draw.rect(self.screen, color, rect, border_radius=10)
        pygame.draw.rect(self.screen, (255, 255, 255), rect, 1, border_radius=10)
        self._text(label, self.font, BG, rect.center)

    def menu_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.name_focus = self.name_rect.collidepoint(event.pos)
            for action, rect in self.menu_buttons.items():
                if rect.collidepoint(event.pos):
                    return action
        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            return "play"
        return None

    def draw_menu(self, username, database_status):
        self._background("Practice 10–11 extended with PostgreSQL and power-ups")
        panel = pygame.Rect(155, 178, 490, 375)
        pygame.draw.rect(self.screen, PANEL, panel, border_radius=18)
        self.screen.blit(self.small.render("USERNAME (up to 50 characters)", True, MUTED), (210, 184))
        pygame.draw.rect(self.screen, (15, 23, 31), self.name_rect, border_radius=8)
        pygame.draw.rect(self.screen, ACCENT if self.name_focus else (90, 105, 115),
                         self.name_rect, 2, border_radius=8)
        shown = username or "Type your username"
        color = TEXT if username else MUTED
        cursor = " |" if self.name_focus and pygame.time.get_ticks() % 1000 < 500 else ""
        self.screen.blit(self.small.render(shown + cursor, True, color),
                         (self.name_rect.x + 14, self.name_rect.y + 15))
        labels = (("play", "PLAY"), ("leaderboard", "LEADERBOARD"),
                  ("settings", "SETTINGS"), ("quit", "QUIT"))
        for key, label in labels:
            self._button(self.menu_buttons[key], label,
                         ACCENT if key == "play" else (95, 116, 128))
        self._text("Move: arrows or WASD", self.small, TEXT, (400, 575))
        status_color = (115, 220, 150) if database_status == "PostgreSQL connected" else (255, 190, 100)
        self._text(database_status, self.tiny, status_color, (400, 620))
        self._text("Weighted food • poison • timed power-ups • obstacles from level 3",
                   self.tiny, MUTED, (400, 650))

    def draw_settings(self, settings):
        self._background("Choose how your game looks and sounds")
        rows = [
            ("Grid overlay", "ON" if settings["grid_overlay"] else "OFF"),
            ("Sound", "ON" if settings["sound"] else "OFF"),
            ("Snake color", self._color_name(settings["snake_color"])),
        ]
        for index, (label, value) in enumerate(rows):
            rect = pygame.Rect(165, 220 + index * 82, 470, 60)
            pygame.draw.rect(self.screen, PANEL, rect, border_radius=10)
            self.screen.blit(self.small.render(label, True, TEXT), (rect.x + 22, rect.y + 21))
            value_img = self.small.render(value + "  ›", True, ACCENT)
            self.screen.blit(value_img, (rect.right - value_img.get_width() - 20, rect.y + 21))
        self._button(self.back_button, "CANCEL", (95, 116, 128))
        self._button(self.save_button, "SAVE & BACK")
        self._text("Click a setting row to change it", self.tiny, MUTED, (400, 520))

    def settings_event(self, event, settings):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.save_button.collidepoint(event.pos):
                return "save"
            if self.back_button.collidepoint(event.pos):
                return "cancel"
            for index in range(3):
                rect = pygame.Rect(165, 220 + index * 82, 470, 60)
                if rect.collidepoint(event.pos):
                    if index == 0:
                        settings["grid_overlay"] = not settings["grid_overlay"]
                    elif index == 1:
                        settings["sound"] = not settings["sound"]
                    else:
                        colors = list(COLOR_PRESETS.values())
                        current = settings["snake_color"]
                        current_index = colors.index(current) if current in colors else -1
                        settings["snake_color"] = colors[(current_index + 1) % len(colors)]
                    return None
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "cancel"
        return None

    @staticmethod
    def _color_name(color):
        for name, value in COLOR_PRESETS.items():
            if value == color:
                return name
        return "Custom RGB"

    def draw_leaderboard(self, rows, error=""):
        self._background("All-time top 10 scores")
        table = pygame.Rect(75, 190, 650, 420)
        pygame.draw.rect(self.screen, PANEL, table, border_radius=14)
        headers = (("#", 105), ("USERNAME", 165), ("SCORE", 390),
                   ("LEVEL", 500), ("PLAYED", 625))
        for label, x in headers:
            self.screen.blit(self.tiny.render(label, True, MUTED), (x, 208))
        if error:
            self._text("Could not load leaderboard from PostgreSQL", self.small,
                       (255, 170, 125), (400, 335))
            self._text(error[:80], self.tiny, MUTED, (400, 365))
        elif not rows:
            self._text("No saved scores yet", self.small, TEXT, (400, 345))
        else:
            for rank, row in enumerate(rows[:10], 1):
                y = 246 + (rank - 1) * 33
                played = row.get("played_at")
                date_text = played.strftime("%Y-%m-%d") if played else "—"
                values = ((str(rank), 105), (str(row.get("username", ""))[:22], 165),
                          (str(row.get("score", 0)), 390),
                          (str(row.get("level_reached", 1)), 500), (date_text, 625))
                color = (255, 220, 115) if rank == 1 else TEXT
                for value, x in values:
                    self.screen.blit(self.tiny.render(value, True, color), (x, y))
        self._button(self.back_button, "BACK", (95, 116, 128))

    def draw_game_over(self, username, score, level, personal_best, saved_message):
        self._background("Your score has been submitted to the leaderboard")
        card = pygame.Rect(170, 205, 460, 350)
        pygame.draw.rect(self.screen, PANEL, card, border_radius=18)
        self._text("GAME OVER", self.title, (255, 110, 105), (400, 255))
        details = (f"Player: {username}", f"Final score: {score}",
                   f"Level reached: {level}",
                   f"Personal best: {personal_best if personal_best is not None else 'Unavailable'}")
        for i, line in enumerate(details):
            self._text(line, self.small, TEXT, (400, 320 + i * 34))
        self._text(saved_message, self.tiny, MUTED, (400, 465))
        self._button(self.gameover_buttons["retry"], "RETRY")
        self._button(self.gameover_buttons["menu"], "MAIN MENU", (95, 116, 128))

    def game_over_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_r):
                return "retry"
            if event.key == pygame.K_ESCAPE:
                return "menu"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for action, rect in self.gameover_buttons.items():
                if rect.collidepoint(event.pos):
                    return action
        return None