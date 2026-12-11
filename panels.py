
import pygame

from config import (
    PANEL_X,
    PANEL_Y,
    PANEL_WIDTH,
    PANEL_HEIGHT,
    PANEL_BACKGROUND,
    TEXT_COLOR,
    MUTED_TEXT_COLOR
)


ACCENT = (166, 159, 190)
DIVIDER = (83, 77, 94)


def draw_text(
    screen,
    text,
    x,
    y,
    font,
    color=TEXT_COLOR,
    max_width=None
):
    """Draw wrapped text and return the next vertical position."""

    words = str(text).split()
    lines = []
    current_line = ""

    for word in words:
        candidate = (
            word if not current_line
            else current_line + " " + word
        )

        if (
            max_width is not None
            and font.size(candidate)[0] > max_width
        ):
            if current_line:
                lines.append(current_line)

            current_line = word

        else:
            current_line = candidate

    if current_line:
        lines.append(current_line)

    for line in lines:
        rendered = font.render(line, True, color)
        screen.blit(rendered, (x, y))
        y += font.get_linesize()

    return y


def draw_heading(screen, text, x, y, font):
    rendered = font.render(text, True, ACCENT)
    screen.blit(rendered, (x, y))


def draw_algorithm_info(screen, algorithm_name):

    title_font = pygame.font.SysFont(
        "arial",
        25,
        bold=True
    )

    body_font = pygame.font.SysFont(
        "arial",
        15
    )

    descriptions = {
        "BFS": "Breadth-First Search  /  FIFO Queue",
        "BFS Infection": "Multi-source BFS  /  Infection Propagation",
        "DFS": "Depth-First Search  /  LIFO Stack",
        "Dijkstra": "Dijkstra  /  Minimum-Cost Path",
        "A*": "A* Search  /  Manhattan Heuristic"
    }

    title = title_font.render(
        algorithm_name,
        True,
        TEXT_COLOR
    )

    screen.blit(
        title,
        (PANEL_X + 20, PANEL_Y + 15)
    )

    description = descriptions.get(
        algorithm_name,
        "Algorithm Visualization"
    )

    draw_text(
        screen,
        description,
        PANEL_X + 20,
        PANEL_Y + 55,
        body_font,
        MUTED_TEXT_COLOR,
        PANEL_WIDTH - 40
    )


def draw_execution_state(screen, step):

    heading_font = pygame.font.SysFont(
        "arial",
        18,
        bold=True
    )

    body_font = pygame.font.SysFont(
        "arial",
        14
    )

    x = PANEL_X + 20
    y = PANEL_Y + 110

    draw_heading(
        screen,
        "EXECUTION STATE",
        x,
        y,
        heading_font
    )

    y += 32

    if step is None:

        draw_text(
            screen,
            "Start playback or advance one step to inspect the algorithm.",
            x,
            y,
            body_font,
            MUTED_TEXT_COLOR,
            PANEL_WIDTH - 40
        )

        return

    draw_text(
        screen,
        f"STEP  {step.step_number}",
        x,
        y,
        body_font,
        TEXT_COLOR
    )

    y += 25

    draw_text(
        screen,
        f"EVENT  {step.event}",
        x,
        y,
        body_font,
        MUTED_TEXT_COLOR
    )

    y += 25

    if step.current is not None:

        draw_text(
            screen,
            f"CURRENT CELL  ({step.current[0]}, {step.current[1]})",
            x,
            y,
            body_font,
            TEXT_COLOR
        )

        y += 25

    draw_text(
        screen,
        step.message,
        x,
        y,
        body_font,
        MUTED_TEXT_COLOR,
        PANEL_WIDTH - 40
    )


def format_cells(values, limit=6):

    if not values:
        return "Empty"

    displayed = []

    for value in values[:limit]:

        if (
            isinstance(value, tuple)
            and len(value) == 2
        ):
            displayed.append(
                f"({value[0]},{value[1]})"
            )
        else:
            displayed.append(str(value))

    text = "   ".join(displayed)

    remaining = len(values) - limit

    if remaining > 0:
        text += f"   +{remaining} more"

    return text


def draw_data_structure(screen, algorithm_name, step):

    heading_font = pygame.font.SysFont(
        "arial",
        18,
        bold=True
    )

    body_font = pygame.font.SysFont(
        "consolas",
        13
    )

    x = PANEL_X + 20
    y = PANEL_Y + 275

    draw_heading(
        screen,
        "DATA STRUCTURE",
        x,
        y,
        heading_font
    )

    y += 32

    if step is None:
        draw_text(
            screen,
            "Waiting for execution...",
            x,
            y,
            body_font,
            MUTED_TEXT_COLOR
        )
        return

    if algorithm_name in ("BFS", "BFS Infection") or algorithm_name.startswith("BFS"):

        title = "FIFO QUEUE"
        values = step.queue or step.frontier

    elif algorithm_name == "DFS" or algorithm_name.startswith("DFS"):

        title = "LIFO STACK"
        values = step.stack or step.frontier

    elif algorithm_name == "Dijkstra" or algorithm_name.startswith("DIJKSTRA"):

        title = "PRIORITY FRONTIER"

        values = step.details.get(
            "priority_queue",
            step.frontier
        )

    else:

        title = "OPEN SET"
        values = step.open_set

    draw_text(
        screen,
        title,
        x,
        y,
        body_font,
        ACCENT
    )

    y += 23

    draw_text(
        screen,
        format_cells(values),
        x,
        y,
        body_font,
        MUTED_TEXT_COLOR,
        PANEL_WIDTH - 40
    )

    y += 35

    if algorithm_name == "A*":

        draw_text(
            screen,
            f"CLOSED SET  |  {len(step.closed_set)} nodes",
            x,
            y,
            body_font,
            MUTED_TEXT_COLOR
        )

    elif algorithm_name == "Dijkstra":

        draw_text(
            screen,
            f"SETTLED SET  |  {len(step.visited)} nodes",
            x,
            y,
            body_font,
            MUTED_TEXT_COLOR
        )


def draw_algorithm_details(screen, algorithm_name, step):

    if step is None:
        return

    font = pygame.font.SysFont(
        "consolas",
        13
    )

    heading_font = pygame.font.SysFont(
        "arial",
        18,
        bold=True
    )

    x = PANEL_X + 20
    y = PANEL_Y + 395

    lines = []

    if algorithm_name == "A*":

        details = step.details

        lines = [
            f"g(n)  {details.get('current_g', '-')}",
            f"h(n)  {details.get('current_h', '-')}",
            f"f(n)  {details.get('current_f', '-')}"
        ]

    elif algorithm_name == "Dijkstra":

        details = step.details

        if step.event == "relax":

            lines = [
                f"OLD COST   {details.get('old_distance', '-')}",
                f"NEW COST   {details.get('new_distance', '-')}",
                f"EDGE COST  {details.get('edge_cost', '-')}"
            ]

    elif algorithm_name == "BFS Infection" or "OUTBREAK" in algorithm_name:

        lines = [
            f"INFECTION WAVE  {step.details.get('infection_time', step.details.get('outbreak_wave', '-'))}",
            f"INFECTED CELLS  {len(step.infected)}"
        ]

    if not lines:
        return

    draw_heading(
        screen,
        "ALGORITHM DETAILS",
        x,
        y,
        heading_font
    )

    y += 30

    for line in lines:

        draw_text(
            screen,
            line,
            x,
            y,
            font,
            MUTED_TEXT_COLOR
        )

        y += 21


def draw_metrics(screen, metrics):

    heading_font = pygame.font.SysFont(
        "arial",
        18,
        bold=True
    )

    label_font = pygame.font.SysFont(
        "arial",
        11,
        bold=True
    )

    value_font = pygame.font.SysFont(
        "arial",
        16,
        bold=True
    )

    x = PANEL_X + 20
    y = PANEL_Y + 510

    pygame.draw.line(
        screen,
        DIVIDER,
        (x, y - 12),
        (PANEL_X + PANEL_WIDTH - 20, y - 12),
        1
    )

    draw_heading(
        screen,
        "PERFORMANCE METRICS",
        x,
        y,
        heading_font
    )

    y += 34

    if not metrics:
        return

    runtime = metrics.get(
        "runtime_ms",
        metrics.get("runtime")
    )

    if runtime is not None:

        if "runtime_ms" in metrics:
            runtime_value = f"{runtime:.4f} ms"
        else:
            runtime_value = f"{runtime * 1000:.4f} ms"

    else:
        runtime_value = "—"

    path_steps = metrics.get("path_steps")
    path_steps_value = str(path_steps) if path_steps is not None else "—"

    items = [
        ("RUNTIME", runtime_value),
        ("CELLS EXPLORED", metrics.get("visited_nodes", "—")),
        ("FINAL PATH STEPS", path_steps_value),
        ("RED INFECTED", metrics.get("infected_cells", "—")),
        ("EDGES EXAMINED", metrics.get("edges_examined", "—")),
        ("MAX FRONTIER", metrics.get(
            "max_queue_size",
            metrics.get("max_stack_size", metrics.get("max_open_size", "—"))
        ))
    ]

    column_width = (PANEL_WIDTH - 45) // 2

    for index, (label, value) in enumerate(items):

        column = index % 2
        row = index // 2

        item_x = x + column * column_width
        item_y = y + row * 36

        label_surface = label_font.render(
            label,
            True,
            MUTED_TEXT_COLOR
        )

        value_surface = value_font.render(
            str(value),
            True,
            TEXT_COLOR
        )

        screen.blit(
            label_surface,
            (item_x, item_y)
        )

        screen.blit(
            value_surface,
            (item_x, item_y + 14)
        )


def draw_algorithm_panel(
    screen,
    algorithm_name,
    step,
    metrics=None
):

    pygame.draw.rect(
        screen,
        PANEL_BACKGROUND,
        pygame.Rect(
            PANEL_X,
            PANEL_Y,
            PANEL_WIDTH,
            PANEL_HEIGHT
        ),
        border_radius=12
    )

    draw_algorithm_info(
        screen,
        algorithm_name
    )

    draw_execution_state(
        screen,
        step
    )

    draw_data_structure(
        screen,
        algorithm_name,
        step
    )

    draw_algorithm_details(
        screen,
        algorithm_name,
        step
    )

    draw_metrics(
        screen,
        metrics or {}
    )
