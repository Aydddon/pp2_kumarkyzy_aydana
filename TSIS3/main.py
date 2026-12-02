import pygame

from persistence import load_leaderboard, load_settings, save_leaderboard, save_settings
from racer import GameSession
from ui import GameUI


def main():
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass

    screen = pygame.display.set_mode((400, 600))
    pygame.display.set_caption("Racer — TSIS 3")
    clock = pygame.time.Clock()
    settings = load_settings()
    leaderboard = load_leaderboard()
    ui = GameUI(screen)
    state = "menu"
    name = "Player"
    session = None
    running = True

    while running:
        dt = min(clock.tick(60) / 1000.0, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                continue

            if state == "menu":
                action = ui.menu_event(event)
                if action == "play":
                    name, state = "", "name"
                elif action == "leaderboard":
                    state = "leaderboard"
                elif action == "settings":
                    state = "settings"
                elif action == "quit":
                    running = False
            elif state == "name":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        name = name.strip() or "Player"
                        session = GameSession(name, settings)
                        state = "game"
                    elif event.key == pygame.K_BACKSPACE:
                        name = name[:-1]
                    elif len(name) < 14 and event.unicode.isprintable():
                        name += event.unicode
                if ui.back_event(event):
                    state = "menu"
            elif state == "game":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    state = "menu"
                elif session:
                    session.handle_event(event)
            elif state == "game_over":
                action = ui.game_over_event(event)
                if action == "retry":
                    session = GameSession(name, settings)
                    state = "game"
                elif action == "menu":
                    state = "menu"
            elif state == "leaderboard" and ui.back_event(event):
                state = "menu"
            elif state == "settings":
                action = ui.settings_event(event, settings)
                if action == "back":
                    save_settings(settings)
                    state = "menu"

        if state == "game" and session:
            session.update(dt)
            if session.finished:
                result = session.result()
                leaderboard.append(result)
                leaderboard = sorted(leaderboard, key=lambda row: row["score"], reverse=True)[:10]
                save_leaderboard(leaderboard)
                state = "game_over"

        if state == "menu":
            ui.draw_menu()
        elif state == "name":
            ui.draw_name(name)
        elif state == "settings":
            ui.draw_settings(settings)
        elif state == "leaderboard":
            ui.draw_leaderboard(leaderboard)
        elif state == "game" and session:
            session.draw(screen)
        elif state == "game_over" and session:
            ui.draw_game_over(session.result())
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()