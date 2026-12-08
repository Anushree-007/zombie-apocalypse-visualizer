
import ctypes
import pygame

from config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_TITLE,
    FPS,
)

from ui.menu import MenuScreen
from ui.screens import (
    BFSInfectionScreen,
    PathfindingScreen,
    ComparisonScreen,
)


def configure_display():
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        pass


def create_experiment(experiment_key):
    if experiment_key == "infection":
        return BFSInfectionScreen()

    if experiment_key in ("dfs", "dijkstra", "astar"):
        return PathfindingScreen(experiment_key)

    if experiment_key in ("bfs_dfs", "astar_dijkstra"):
        return ComparisonScreen(experiment_key)

    return None


def set_display(fullscreen):
    if fullscreen:
        flags = pygame.FULLSCREEN | pygame.SCALED
    else:
        flags = pygame.SCALED

    screen = pygame.display.set_mode(
        (WINDOW_WIDTH, WINDOW_HEIGHT),
        flags
    )

    pygame.display.set_caption(WINDOW_TITLE)
    return screen


def main():
    configure_display()
    pygame.init()

    fullscreen = True
    screen = set_display(fullscreen)

    clock = pygame.time.Clock()

    menu = MenuScreen()
    active_screen = None

    running = True

    while running:
        delta_time = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False
                continue

            # F11 toggles fullscreen/windowed mode.
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    screen = set_display(fullscreen)
                    continue

            if active_screen is None:
                selected = menu.handle_event(event)

                if selected is not None:
                    active_screen = create_experiment(selected)

                    if active_screen is None:
                        print(
                            f"Experiment not connected: {selected}"
                        )

            else:
                action = active_screen.handle_event(event)

                if action == "menu":
                    active_screen = None
                    menu = MenuScreen()

        if active_screen is None:
            menu.draw(screen)
        else:
            active_screen.update(delta_time)
            active_screen.draw(screen)

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
