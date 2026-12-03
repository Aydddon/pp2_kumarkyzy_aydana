"""Application entry point for Snake TSIS 4."""

import pygame

from config import WINDOW_HEIGHT, WINDOW_WIDTH
from db import LeaderboardDB
from game import SnakeGame
from settings_store import load_settings, save_settings
from ui import GameUI


def main():
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Snake — TSIS 4")
    clock = pygame.time.Clock()
    settings = load_settings()
    database = LeaderboardDB()
    database.initialize()
    ui = GameUI(screen)

    state = "menu"
    username = ""
    game = None
    saved_result = False
    saved_message = ""
    menu_notice = ""
    leaderboard_rows = []
    leaderboard_error = ""
    settings_draft = None
    running = True

    def start_game():
        nonlocal game, state, saved_result, saved_message, menu_notice
        clean_name = username.strip()
        if not clean_name:
            menu_notice = "Please enter a username before playing."
            return
        best = database.personal_best(clean_name)
        game = SnakeGame(clean_name, settings, best)
        saved_result = False
        saved_message = ""
        menu_notice = ""
        state = "game"

    while running:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                continue

            if state == "menu":
                action = ui.menu_event(event)
                if action == "play":
                    start_game()
                elif action == "leaderboard":
                    leaderboard_rows = database.top_scores()
                    leaderboard_error = database.last_error if leaderboard_rows is None else ""
                    state = "leaderboard"
                elif action == "settings":
                    settings_draft = {
                        **settings,
                        "snake_color": settings["snake_color"][:],
                    }
                    state = "settings"
                elif action == "quit":
                    running = False

                if state == "menu" and ui.name_focus and event.type == pygame.KEYDOWN and action is None:
                    if event.key == pygame.K_BACKSPACE:
                        username = username[:-1]
                    elif event.unicode.isprintable() and event.unicode not in "\r\n":
                        if len(username) < 50:
                            username += event.unicode
                        menu_notice = ""

            elif state == "game":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    state = "menu"
                elif game:
                    game.handle_event(event)

            elif state == "game_over":
                action = ui.game_over_event(event)
                if action == "retry":
                    start_game()
                elif action == "menu":
                    state = "menu"

            elif state == "leaderboard":
                if ui.back_button.collidepoint(getattr(event, "pos", (-1, -1))) and event.type == pygame.MOUSEBUTTONDOWN:
                    state = "menu"
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    state = "menu"

            elif state == "settings":
                action = ui.settings_event(event, settings_draft)
                if action == "save":
                    save_settings(settings_draft)
                    settings = settings_draft
                    settings_draft = None
                    state = "menu"
                elif action == "cancel":
                    settings_draft = None
                    state = "menu"

        if state == "game" and game:
            game.update()
            if not game.alive:
                if not saved_result:
                    best = database.save_result(game.username, game.score, game.level_reached)
                    if best is None:
                        saved_message = "Could not save to PostgreSQL: " + database.last_error[:75]
                    else:
                        game.personal_best = best
                        saved_message = "Result saved to PostgreSQL"
                    saved_result = True
                state = "game_over"

        if state == "menu":
            status = ("PostgreSQL connected" if not database.last_error
                      else "PostgreSQL unavailable — set DATABASE_URL")
            if menu_notice:
                status = menu_notice
            ui.draw_menu(username, status)
        elif state == "game" and game:
            game.draw(screen)
        elif state == "game_over" and game:
            ui.draw_game_over(game.username, game.score, game.level_reached,
                              game.personal_best, saved_message)
        elif state == "leaderboard":
            ui.draw_leaderboard(leaderboard_rows or [], leaderboard_error)
        elif state == "settings":
            ui.draw_settings(settings_draft)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()