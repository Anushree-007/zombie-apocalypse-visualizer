
import pygame

from config import (
    GRID_X, GRID_Y, CELL_SIZE, GRID_LINE,
    ROAD_COLOR, BUILDING_COLOR, START_COLOR, GOAL_COLOR,
    ZOMBIE_COLOR, INFECTED_COLOR, OUTBREAK_FRONTIER_COLOR,
    DANGER_COLOR, VISITED_COLOR,
    FRONTIER_COLOR, CURRENT_COLOR, PATH_COLOR,
    TEXT_COLOR, MUTED_TEXT_COLOR
)
from core.city import get_cell_type


def cell_rect(cell, cell_size=CELL_SIZE, origin=(GRID_X, GRID_Y)):
    row, col = cell
    return pygame.Rect(
        origin[0] + col * cell_size + 2,
        origin[1] + row * cell_size + 2,
        cell_size - 4,
        cell_size - 4
    )


def cell_center(cell, cell_size=CELL_SIZE, origin=(GRID_X, GRID_Y)):
    row, col = cell
    return (
        origin[0] + col * cell_size + cell_size // 2,
        origin[1] + row * cell_size + cell_size // 2
    )


def draw_cell(screen, cell, color, cell_size=CELL_SIZE,
              origin=(GRID_X, GRID_Y)):
    pygame.draw.rect(
        screen, color,
        cell_rect(cell, cell_size, origin),
        border_radius=max(2, cell_size // 12)
    )


def draw_cell_label(screen, cell, label, font, color=TEXT_COLOR,
                    cell_size=CELL_SIZE, origin=(GRID_X, GRID_Y)):
    text = font.render(label, True, color)
    screen.blit(
        text,
        text.get_rect(center=cell_center(cell, cell_size, origin))
    )


def draw_marker(screen, cell, label, color, text_color, font,
                cell_size=CELL_SIZE, origin=(GRID_X, GRID_Y)):
    center = cell_center(cell, cell_size, origin)
    radius = max(7, cell_size // 3)

    pygame.draw.circle(screen, color, center, radius)
    pygame.draw.circle(screen, (245, 242, 235), center, radius, 2)

    text = font.render(label, True, text_color)
    screen.blit(text, text.get_rect(center=center))


def draw_city(screen, city, step=None, path=None,
              show_coordinates=False, origin=None, cell_size=None):
    """
    Draw city terrain, algorithm state, route and persistent markers.
    origin and cell_size allow each screen to control its grid layout.
    """
    if origin is None:
        origin = (GRID_X, GRID_Y)

    if cell_size is None:
        cell_size = CELL_SIZE

    ox, oy = origin

    marker_font = pygame.font.SysFont(
        "arial", max(10, cell_size // 3), bold=True
    )
    small_font = pygame.font.SysFont("arial", 9)

    visited = set()
    frontier = set()
    infected = set()
    infection_frontier = set()
    current = None

    if step is not None:
        visited = set(step.visited or [])
        frontier = set(step.frontier or [])
        frontier.update(step.queue or [])
        frontier.update(step.stack or [])
        frontier.update(step.open_set or [])
        infected = set(step.infected or [])
        infection_frontier = set(step.infection_frontier or [])
        current = step.current

    path_cells = set(path or [])

    for row in range(city.rows):
        for col in range(city.cols):
            cell = (row, col)
            cell_type = get_cell_type(city, cell)

            if cell_type == "building":
                color = BUILDING_COLOR
            elif cell_type == "danger":
                color = DANGER_COLOR
            else:
                color = ROAD_COLOR

            if cell in visited:
                color = VISITED_COLOR
            if cell in frontier:
                color = FRONTIER_COLOR
            if cell in infected:
                color = INFECTED_COLOR
            if cell in infection_frontier:
                color = OUTBREAK_FRONTIER_COLOR
            if cell in path_cells:
                color = PATH_COLOR
            if cell == current:
                color = CURRENT_COLOR

            draw_cell(screen, cell, color, cell_size, origin)

            if cell_type == "building":
                rect = cell_rect(cell, cell_size, origin)
                pygame.draw.rect(
                    screen, GRID_LINE, rect, 1,
                    border_radius=max(2, cell_size // 12)
                )
                if cell_size >= 35:
                    draw_cell_label(
                        screen, cell, "B", marker_font,
                        MUTED_TEXT_COLOR, cell_size, origin
                    )

            if show_coordinates and cell_size >= 35:
                coordinate = small_font.render(
                    f"{row},{col}", True, MUTED_TEXT_COLOR
                )
                screen.blit(
                    coordinate,
                    (ox + col * cell_size + 3,
                     oy + row * cell_size + 3)
                )

    if path and len(path) > 1:
        points = [
            cell_center(cell, cell_size, origin)
            for cell in path
        ]
        pygame.draw.lines(
            screen, PATH_COLOR, False, points,
            max(3, cell_size // 10)
        )

        # Repaint route cells to keep the route visually solid.
        for cell in path_cells:
            draw_cell(screen, cell, PATH_COLOR, cell_size, origin)

    if current is not None:
        pygame.draw.rect(
            screen, (255, 255, 255),
            cell_rect(current, cell_size, origin),
            max(2, cell_size // 20),
            border_radius=max(2, cell_size // 12)
        )

    draw_marker(
        screen, city.start, "S", START_COLOR,
        (15, 35, 25), marker_font, cell_size, origin
    )
    draw_marker(
        screen, city.goal, "G", GOAL_COLOR,
        (45, 35, 10), marker_font, cell_size, origin
    )

    for source in city.zombie_sources:
        draw_marker(
            screen, source, "Z", ZOMBIE_COLOR,
            (255, 255, 255), marker_font, cell_size, origin
        )

    width = city.cols * cell_size
    height = city.rows * cell_size

    pygame.draw.rect(
        screen, GRID_LINE,
        pygame.Rect(ox, oy, width, height), 2
    )

    for col in range(1, city.cols):
        x = ox + col * cell_size
        pygame.draw.line(screen, GRID_LINE, (x, oy), (x, oy + height), 1)

    for row in range(1, city.rows):
        y = oy + row * cell_size
        pygame.draw.line(screen, GRID_LINE, (ox, y), (ox + width, y), 1)


def draw_legend(screen, x=None, y=None, spacing=105):
    font = pygame.font.SysFont("arial", 12)

    legend_items = [
        ("Start", START_COLOR),
        ("Goal", GOAL_COLOR),
        ("Infection", ZOMBIE_COLOR),
        ("Blocked", BUILDING_COLOR),
        ("Visited", VISITED_COLOR),
        ("Frontier", FRONTIER_COLOR),
        ("Safe path", PATH_COLOR),
        ("Danger", DANGER_COLOR)
    ]

    if x is None:
        x = GRID_X
    if y is None:
        y = GRID_Y + 620

    for label, color in legend_items:
        pygame.draw.rect(
            screen, color,
            pygame.Rect(x, y + 2, 12, 12),
            border_radius=2
        )
        text = font.render(label, True, TEXT_COLOR)
        screen.blit(text, (x + 18, y))
        x += spacing
