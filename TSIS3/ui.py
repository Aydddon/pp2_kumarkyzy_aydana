"""Menu, settings, leaderboard, and game-over screens."""

import pygame

WIDTH, HEIGHT = 400, 600
BG = (18, 25, 35)
PANEL = (31, 42, 56)
TEXT = (241, 243, 237)
MUTED = (166, 181, 194)
ACCENT = (75, 195, 145)


class GameUI:
    def __init__(self, screen):
        self.screen = screen
        self.title_font = pygame.font.SysFont("Verdana", 34, bold=True)
        self.font = pygame.font.SysFont("Verdana", 19, bold=True)
        self.small = pygame.font.SysFont("Verdana", 14)
        self.tiny = pygame.font.SysFont("Verdana", 11)
        self.menu_buttons = {
            "play": pygame.Rect(90, 235, 220, 54),
            "leaderboard": pygame.Rect(90, 305, 220, 48),
            "settings": pygame.Rect(90, 369, 220, 48),
            "quit": pygame.Rect(90, 433, 220, 48),
        }
        self.game_buttons = {"retry": pygame.Rect(42, 420, 145, 48),
                             "menu": pygame.Rect(212, 420, 145, 48)}
        self.back_button = pygame.Rect(20, 535, 110, 42)

    def _background(self, subtitle=""):
        self.screen.fill(BG)
        pygame.draw.circle(self.screen, (25, 53, 61), (330, 120), 115)
        pygame.draw.circle(self.screen, (22, 37, 52), (60, 465), 150)
        pygame.draw.rect(self.screen, (45, 54, 64), (151, 0, 98, HEIGHT))
        for y in range(-20, HEIGHT, 68):
            pygame.draw.rect(self.screen, (185, 190, 185), (198, y, 4, 34))
        self._label("RACER", self.title_font, TEXT, (200, 90))
        if subtitle:
            self._label(subtitle, self.small, MUTED, (200, 145))

    def _label(self, text, font, color, center):
        image = font.render(str(text), True, color)
        self.screen.blit(image, image.get_rect(center=center))

    def _button(self, rect, text, color=ACCENT):
        pygame.draw.rect(self.screen, color, rect, border_radius=12)
        pygame.draw.rect(self.screen, (255, 255, 255), rect, 1, border_radius=12)
        self._label(text, self.font, BG, rect.center)

    def menu_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                return "play"
            if event.key == pygame.K_l:
                return "leaderboard"
            if event.key == pygame.K_s:
                return "settings"
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                return "quit"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for action, rect in self.menu_buttons.items():
                if rect.collidepoint(event.pos):
                    return action
        return None

    def draw_menu(self):
        self._background("Advanced Driving • TSIS 3")
        labels = (("play", "PLAY"), ("leaderboard", "LEADERBOARD"),
                  ("settings", "SETTINGS"), ("quit", "QUIT"))
        for key, text in labels:
            self._button(self.menu_buttons[key], text, ACCENT if key == "play" else (94, 115, 128))
        self._label("← → / A D to steer   •   ESC to menu", self.tiny, MUTED, (200, 515))

    def draw_name(self, name):
        self._background("Enter your driver name")
        box = pygame.Rect(48, 248, 304, 58)
        pygame.draw.rect(self.screen, PANEL, box, border_radius=10)
        pygame.draw.rect(self.screen, ACCENT, box, 2, border_radius=10)
        shown = name if name else "Type your name"
        color = TEXT if name else MUTED
        self._label(shown + ("▏" if pygame.time.get_ticks() % 1000 < 500 else ""), self.font, color, box.center)
        self._label("Press ENTER to start", self.small, TEXT, (200, 355))
        self._label("Names are saved with your top score", self.tiny, MUTED, (200, 387))
        self._button(self.back_button, "BACK", (94, 115, 128))

    def back_event(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.back_button.collidepoint(event.pos)

    def settings_event(self, event, settings):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                return "back"
            if event.key == pygame.K_1:
                settings["sound"] = not settings["sound"]
            elif event.key == pygame.K_2:
                colors = ("blue", "red", "green", "yellow")
                settings["car_color"] = colors[(colors.index(settings["car_color"]) + 1) % len(colors)]
            elif event.key == pygame.K_3:
                levels = ("Easy", "Normal", "Hard")
                settings["difficulty"] = levels[(levels.index(settings["difficulty"]) + 1) % len(levels)]
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_button.collidepoint(event.pos):
                return "back"
            if pygame.Rect(43, 230, 314, 58).collidepoint(event.pos):
                settings["sound"] = not settings["sound"]
            elif pygame.Rect(43, 303, 314, 58).collidepoint(event.pos):
                colors = ("blue", "red", "green", "yellow")
                settings["car_color"] = colors[(colors.index(settings["car_color"]) + 1) % len(colors)]
            elif pygame.Rect(43, 376, 314, 58).collidepoint(event.pos):
                levels = ("Easy", "Normal", "Hard")
                settings["difficulty"] = levels[(levels.index(settings["difficulty"]) + 1) % len(levels)]
        return None

    def draw_settings(self, settings):
        self._background("Settings • changes save automatically")
        options = [
            ("1   Sound", "ON" if settings["sound"] else "OFF"),
            ("2   Car color", settings["car_color"].upper()),
            ("3   Difficulty", settings["difficulty"]),
        ]
        for i, (label, value) in enumerate(options):
            rect = pygame.Rect(43, 230 + i * 73, 314, 58)
            pygame.draw.rect(self.screen, PANEL, rect, border_radius=10)
            self.screen.blit(self.small.render(label, True, TEXT), (rect.x + 16, rect.y + 19))
            value_img = self.small.render(value + "  ›", True, ACCENT)
            self.screen.blit(value_img, (rect.right - value_img.get_width() - 15, rect.y + 19))
        self._button(self.back_button, "BACK", (94, 115, 128))
        self._label("Click a row or press 1, 2, 3", self.tiny, MUTED, (260, 556))

    def draw_leaderboard(self, rows):
        self._background("Top 10 drivers")
        table = pygame.Rect(28, 190, 344, 322)
        pygame.draw.rect(self.screen, PANEL, table, border_radius=12)
        self.screen.blit(self.tiny.render("#   DRIVER                    SCORE       DISTANCE", True, MUTED), (44, 207))
        if not rows:
            self._label("No scores yet — be the first!", self.small, TEXT, (200, 335))
        for rank, row in enumerate(rows[:10], 1):
            y = 235 + (rank - 1) * 25
            name = str(row.get("name", "Player"))[:14]
            score = int(row.get("score", 0))
            distance = int(row.get("distance", 0))
            color = (255, 218, 110) if rank == 1 else TEXT
            self.screen.blit(self.tiny.render(f"{rank:>2}  {name:<15} {score:>8}    {distance:>5}m", True, color), (44, y))
        self._button(self.back_button, "BACK", (94, 115, 128))

    def game_over_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN or event.key == pygame.K_r:
                return "retry"
            if event.key == pygame.K_ESCAPE:
                return "menu"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for action, rect in self.game_buttons.items():
                if rect.collidepoint(event.pos):
                    return action
        return None

    def draw_game_over(self, result):
        self._background("Race complete" if result["finished"] else "Run finished")
        card = pygame.Rect(38, 200, 324, 260)
        pygame.draw.rect(self.screen, PANEL, card, border_radius=16)
        heading = "FINISH!" if result["finished"] else "GAME OVER"
        self._label(heading, self.title_font, ACCENT if result["finished"] else (255, 130, 120), (200, 242))
        lines = (f"Driver: {result['name']}", f"Score: {result['score']}",
                 f"Distance: {result['distance']} m", f"Weighted coins: {result['coins']}")
        for i, line in enumerate(lines):
            self._label(line, self.small, TEXT, (200, 302 + i * 31))
        self._button(self.game_buttons["retry"], "RETRY")
        self._button(self.game_buttons["menu"], "MAIN MENU", (94, 115, 128))
        self._label("ENTER / R to retry   •   ESC for menu", self.tiny, MUTED, (200, 500))