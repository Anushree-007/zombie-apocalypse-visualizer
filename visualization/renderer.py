
import pygame

from config import (
    GRID_X,
    GRID_Y,
    CELL_SIZE,
    GRID_LINE,
    ROAD_COLOR,
    BUILDING_COLOR,
    START_COLOR,
    GOAL_COLOR,
    ZOMBIE_COLOR,
    DANGER_COLOR,
    VISITED_COLOR,
    FRONTIER_COLOR,
    CURRENT_COLOR,
    PATH_COLOR,
    TEXT_COLOR,
    MUTED_TEXT_COLOR
)

from core.city import get_cell_type


# ---------------------------------------------------------
# DRAWING HELPERS
# ---------------------------------------------------------

def cell_rect(cell, cell_size=CELL_SIZE):
    row, col = cell

    return pygame.Rect(
        GRID_X + col * cell_size + 2,
        GRID_Y + row * cell_size + 2,
        cell_size - 4,
        cell_size - 4
    )


def cell_center(cell, cell_size=CELL_SIZE):
    row, col = cell

    return (
        GRID_X + col * cell_size + cell_size // 2,
        GRID_Y + row * cell_size + cell_size // 2
    )


def draw_cell(screen, cell, color, cell_size=CELL_SIZE):
    pygame.draw.rect(
        screen,
        color,
        cell_rect(cell, cell_size),
        border_radius=5
    )


def draw_cell_label(
    screen,
    cell,
    label,
    font,
    color=TEXT_COLOR
):
    text = font.render(label, True, color)
    text_rect = text.get_rect(
        center=cell_center(cell)
    )
    screen.blit(text, text_rect)


def draw_marker(
    screen,
    cell,
    label,
    color,
    text_color,
    font
):
    """
    Draw a persistent circular location marker.
    Markers are rendered after all algorithm overlays.
    """
    center = cell_center(cell)

    radius = max(10, CELL_SIZE // 3)

    pygame.draw.circle(
        screen,
        color,
        center,
        radius
    )

    pygame.draw.circle(
        screen,
        (245, 242, 235),
        center,
        radius,
        2
    )

    text = font.render(label, True, text_color)

    screen.blit(
        text,
        text.get_rect(center=center)
    )


# ---------------------------------------------------------
# CITY RENDERER
# ---------------------------------------------------------

def draw_city(
    screen,
    city,
    step=None,
    path=None,
    show_coordinates=False
):
    """
    Draw the city map with clear visual priority:

    1. Base city terrain
    2. Visited and frontier states
    3. Final path
    4. Current algorithm position
    5. Persistent start, goal and zombie markers
    """

    marker_font = pygame.font.SysFont(
        "arial",
        max(12, CELL_SIZE // 3),
        bold=True
    )

    small_font = pygame.font.SysFont(
        "arial",
        10
    )

    visited = set()
    frontier = set()
    current = None

    if step is not None:
        visited = set(step.visited or [])
        frontier = set(step.frontier or [])
        current = step.current

        # Include algorithm-specific frontiers.
        frontier.update(step.queue or [])
        frontier.update(step.stack or [])
        frontier.update(step.open_set or [])

    path_cells = set(path or [])

    # Draw the terrain and algorithm states.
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

            if cell in path_cells:
                color = PATH_COLOR

            if cell == current:
                color = CURRENT_COLOR

            draw_cell(screen, cell, color)

            # Buildings receive a clear, consistent visual treatment.
            if cell_type == "building":
                rect = cell_rect(cell)

                pygame.draw.rect(
                    screen,
                    GRID_LINE,
                    rect,
                    1,
                    border_radius=5
                )

                draw_cell_label(
                    screen,
                    cell,
                    "B",
                    marker_font,
                    MUTED_TEXT_COLOR
                )

            if show_coordinates:
                coordinate_text = small_font.render(
                    f"{row},{col}",
                    True,
                    MUTED_TEXT_COLOR
                )

                screen.blit(
                    coordinate_text,
                    (
                        GRID_X + col * CELL_SIZE + 3,
                        GRID_Y + row * CELL_SIZE + 3
                    )
                )

    # Draw the connected path as a line through cell centres.
    if path:
        path_points = [
            cell_center(cell)
            for cell in path
        ]

        if len(path_points) > 1:
            pygame.draw.lines(
                screen,
                PATH_COLOR,
                False,
                path_points,
                max(3, CELL_SIZE // 10)
            )

    # Re-render path cells after the connecting line.
    # This keeps the route visually continuous.
    for cell in path_cells:
        draw_cell(screen, cell, PATH_COLOR)

    # Current node gets an outline so it remains identifiable.
    if current is not None:
        pygame.draw.rect(
            screen,
            (255, 255, 255),
            cell_rect(current),
            3,
            border_radius=5
        )

    # Persistent markers are always rendered last.
    draw_marker(
        screen,
        city.start,
        "S",
        START_COLOR,
        (15, 35, 25),
        marker_font
    )

    draw_marker(
        screen,
        city.goal,
        "G",
        GOAL_COLOR,
        (45, 35, 10),
        marker_font
    )

    for source in city.zombie_sources:
        draw_marker(
            screen,
            source,
            "Z",
            ZOMBIE_COLOR,
            (255, 255, 255),
            marker_font
        )

    # Grid outline.
    width = city.cols * CELL_SIZE
    height = city.rows * CELL_SIZE

    pygame.draw.rect(
        screen,
        GRID_LINE,
        pygame.Rect(
            GRID_X,
            GRID_Y,
            width,
            height
        ),
        2
    )

    for col in range(1, city.cols):
        x = GRID_X + col * CELL_SIZE

        pygame.draw.line(
            screen,
            GRID_LINE,
            (x, GRID_Y),
            (x, GRID_Y + height),
            1
        )

    for row in range(1, city.rows):
        y = GRID_Y + row * CELL_SIZE

        pygame.draw.line(
            screen,
            GRID_LINE,
            (GRID_X, y),
            (GRID_X + width, y),
            1
        )


# ---------------------------------------------------------
# LEGEND
# ---------------------------------------------------------
def draw_legend(screen):
    font = pygame.font.SysFont("arial", 11)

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

    x = GRID_X
    y = GRID_Y + 620

    for label, color in legend_items:
        pygame.draw.rect(
            screen,
            color,
            pygame.Rect(x, y + 1, 11, 11),
            border_radius=2
        )

        text = font.render(label, True, TEXT_COLOR)
        screen.blit(text, (x + 15, y))

        x += 75
        
