
import pygame

from config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    WINDOW_TITLE,
    FPS,
    BACKGROUND,
    TEXT_COLOR,
    MUTED_TEXT_COLOR,
    PANEL_BACKGROUND,
    GRID_X,
    GRID_Y,
    CELL_SIZE,
    DEFAULT_ANIMATION_SPEED,
    MIN_ANIMATION_SPEED,
    MAX_ANIMATION_SPEED,
)

from core.city import load_city_map, is_walkable
from algorithms.bfs import run_bfs_infection
from algorithms.bfs import run_bfs_traversal

from visualization.renderer import draw_city, draw_legend
from visualization.panels import draw_algorithm_panel
from visualization.animation import AnimationController
from visualization.controls import draw_controls, handle_control_event

from algorithms.dfs import run_dfs
from algorithms.dijkstra import run_dijkstra
from algorithms.astar import run_astar


# ---------------------------------------------------------
# EXPERIMENT SCREEN COLOURS
# ---------------------------------------------------------

BG = (30, 28, 36)
PANEL = (42, 39, 49)
CARD = (48, 45, 56)
BORDER = (83, 77, 94)

WHITE = (247, 244, 237)
MUTED = (190, 184, 199)
LAVENDER = (166, 159, 190)
BLUE = (42, 89, 139)
YELLOW = (248, 222, 126)
RED = (220, 52, 59)

ROAD = (75, 72, 85)
SUBTLE = (125, 119, 137)

FONT = "segoeui"


class BFSInfectionScreen:
    """
    Interactive BFS multi-source infection visualization.
    """

    def __init__(self):
        self.city = load_city_map()

        self.result = run_bfs_infection(self.city)

        self.animation = AnimationController(
            self.result,
            speed=DEFAULT_ANIMATION_SPEED
        )

        self.title_font = pygame.font.SysFont(
            FONT, 25, bold=True
        )
        self.label_font = pygame.font.SysFont(
            FONT, 11, bold=True
        )
        self.body_font = pygame.font.SysFont(
            FONT, 14
        )
        self.small_font = pygame.font.SysFont(
            FONT, 12
        )

        self.back_button = pygame.Rect(30, 25, 120, 38)

    # -----------------------------------------------------
    # INPUT
    # -----------------------------------------------------

    def handle_event(self, event):

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                return "menu"

            elif event.key == pygame.K_SPACE:
                self.animation.toggle_playback()

            elif event.key == pygame.K_RIGHT:
                self.animation.next_step()

            elif event.key == pygame.K_LEFT:
                self.animation.previous_step()

            elif event.key == pygame.K_r:
                self.animation.reset()

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.back_button.collidepoint(event.pos):
                    return "menu"

        # Existing playback controls
        handle_control_event(event, self.animation)

        return None

    # -----------------------------------------------------
    # UPDATE
    # -----------------------------------------------------

    def update(self, delta_time):
        self.animation.update(delta_time)

    # -----------------------------------------------------
    # DRAW
    # -----------------------------------------------------

    def draw(self, screen):

        screen.fill(BG)

        self._draw_header(screen)

        step = self.animation.get_current_step()

        # Show the path only after execution has reached
        # its final trace step.
        final_step = (
            step is not None
            and len(self.result.trace) > 0
            and step.step_number == self.result.trace[-1].step_number
        )

        visible_path = (
            self.result.path if final_step else None
        )

        draw_city(
            screen,
            self.city,
            step=step,
            path=visible_path,
            origin=(45, 140),
            cell_size=58
        )

        draw_legend(
            screen,
            x=45,
            y=735,
            spacing=125
        )

        draw_algorithm_panel(
            screen,
            "BFS - OUTBREAK PROPAGATION",
            step,
            self.result.metrics
        )

        draw_controls(screen, self.animation)

    # -----------------------------------------------------
    # HEADER
    # -----------------------------------------------------

    def _draw_header(self, screen):

        # Back button
        pygame.draw.rect(
            screen,
            CARD,
            self.back_button,
            border_radius=6
        )

        pygame.draw.rect(
            screen,
            BORDER,
            self.back_button,
            width=1,
            border_radius=6
        )

        back_text = self.small_font.render(
            "<  MAIN MENU",
            True,
            WHITE
        )

        back_rect = back_text.get_rect(
            center=self.back_button.center
        )

        screen.blit(back_text, back_rect)

        # Experiment heading
        heading = self.title_font.render(
            "Outbreak Propagation",
            True,
            WHITE
        )

        screen.blit(heading, (180, 23))

        subtitle = self.small_font.render(
            "BREADTH-FIRST SEARCH  /  MULTI-SOURCE INFECTION",
            True,
            LAVENDER
        )

        screen.blit(subtitle, (157, 55))

        # Status indicator
        status_rect = pygame.Rect(
            screen.get_width() - 230,
            29,
            190,
            32
        )

        pygame.draw.rect(
            screen,
            CARD,
            status_rect,
            border_radius=14
        )

        pygame.draw.circle(
            screen,
            RED if isinstance(self, BFSInfectionScreen) else self.experiment["accent"],
            (status_rect.x + 17, status_rect.centery),
            4
        )

        status_text = self.label_font.render(
            "SIMULATION READY",
            True,
            WHITE
        )

        screen.blit(status_text, (status_rect.x + 30, status_rect.y + 9))

        pygame.draw.line(
            screen,
            BORDER,
            (30, 95),
            (screen.get_width() - 30, 95),
            1
        )

    # -----------------------------------------------------
    # EXECUTION FOOTER
    # -----------------------------------------------------

    def _draw_execution_footer(self, screen):

        pygame.draw.line(
            screen,
            BORDER,
            (30, 715),
            (1170, 715),
            1
        )

        left_text = self.small_font.render(
            "MULTI-SOURCE BFS",
            True,
            LAVENDER
        )

        screen.blit(left_text, (30, 722))

        middle_text = self.small_font.render(
            "FIFO QUEUE  |  UNWEIGHTED GRAPH  |  O(V + E)",
            True,
            MUTED
        )

        middle_rect = middle_text.get_rect(
            center=(600, 730)
        )

        screen.blit(middle_text, middle_rect)

        right_text = self.small_font.render(
            "SPACE: PLAY / PAUSE    LEFT / RIGHT: STEP    R: RESET",
            True,
            MUTED
        )

        right_rect = right_text.get_rect(
            midright=(1170, 730)
        )

        screen.blit(right_text, right_rect)
        
        

class PathfindingScreen:
    """
    Shared visualization screen for DFS, Dijkstra and A*.
    Each algorithm runs independently on the same city map.
    """

    EXPERIMENTS = {
        "dfs": {
            "title": "City Exploration",
            "algorithm": "DFS",
            "panel_title": "DFS - CITY EXPLORATION",
            "description": "DEPTH-FIRST SEARCH / GRAPH TRAVERSAL",
            "accent": LAVENDER,
            "runner": run_dfs,
        },
        "dijkstra": {
            "title": "Safest Route",
            "algorithm": "Dijkstra",
            "panel_title": "DIJKSTRA - SAFEST ROUTE",
            "description": "DIJKSTRA / WEIGHTED SHORTEST PATH",
            "accent": YELLOW,
            "runner": run_dijkstra,
        },
        "astar": {
            "title": "Heuristic Navigation",
            "algorithm": "A*",
            "panel_title": "A* - HEURISTIC NAVIGATION",
            "description": "A* SEARCH / MANHATTAN HEURISTIC",
            "accent": BLUE,
            "runner": run_astar,
        },
    }

    def __init__(self, experiment_key):
        if experiment_key not in self.EXPERIMENTS:
            raise ValueError(
                f"Unknown pathfinding experiment: {experiment_key}"
            )

        self.experiment_key = experiment_key
        self.experiment = self.EXPERIMENTS[experiment_key]

        self.city = load_city_map()

        start = self.city.start
        goal = self.city.goal

        # Execute the selected algorithm.
        self.result = self.experiment["runner"](
            self.city,
            start,
            goal
        )

        self.animation = AnimationController(
            self.result,
            speed=DEFAULT_ANIMATION_SPEED
        )

        self.title_font = pygame.font.SysFont(
            FONT, 25, bold=True
        )
        self.label_font = pygame.font.SysFont(
            FONT, 11, bold=True
        )
        self.small_font = pygame.font.SysFont(
            FONT, 12
        )

        self.back_button = pygame.Rect(30, 25, 120, 38)

    # -----------------------------------------------------
    # INPUT
    # -----------------------------------------------------

    def handle_event(self, event):

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                return "menu"

            elif event.key == pygame.K_SPACE:
                self.animation.toggle_playback()

            elif event.key == pygame.K_RIGHT:
                self.animation.next_step()

            elif event.key == pygame.K_LEFT:
                self.animation.previous_step()

            elif event.key == pygame.K_r:
                self.animation.reset()

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.back_button.collidepoint(event.pos):
                    return "menu"

        handle_control_event(event, self.animation)

        return None

    # -----------------------------------------------------
    # UPDATE
    # -----------------------------------------------------

    def update(self, delta_time):
        self.animation.update(delta_time)

    # -----------------------------------------------------
    # DRAW
    # -----------------------------------------------------

    def draw(self, screen):

        screen.fill(BG)

        self._draw_header(screen)

        step = self.animation.get_current_step()

        # Only reveal the final route after the algorithm
        # has completed its execution trace.
        execution_finished = (
            step is not None
            and bool(self.result.trace)
            and step.step_number == self.result.trace[-1].step_number
        )

        visible_path = (
            self.result.path if execution_finished else None
        )

        draw_city(
            screen,
            self.city,
            step=step,
            path=visible_path,
            origin=(45, 140),
            cell_size=58
        )

        draw_legend(
            screen,
            x=45,
            y=735,
            spacing=125
        )

        draw_algorithm_panel(
            screen,
            self.experiment["panel_title"],
            step,
            self.result.metrics
        )

        draw_controls(screen, self.animation)

    # -----------------------------------------------------
    # HEADER
    # -----------------------------------------------------

    def _draw_header(self, screen):

        pygame.draw.rect(
            screen,
            CARD,
            self.back_button,
            border_radius=6
        )

        pygame.draw.rect(
            screen,
            BORDER,
            self.back_button,
            width=1,
            border_radius=6
        )

        back_text = self.small_font.render(
            "<  MAIN MENU",
            True,
            WHITE
        )

        screen.blit(
            back_text,
            back_text.get_rect(center=self.back_button.center)
        )

        heading = self.title_font.render(
            self.experiment["title"],
            True,
            WHITE
        )

        screen.blit(heading, (180, 23))

        subtitle = self.small_font.render(
            self.experiment["description"],
            True,
            self.experiment["accent"]
        )

        screen.blit(subtitle, (182, 58))

        status_rect = pygame.Rect(
            screen.get_width() - 230,
            29,
            190,
            32
        )

        pygame.draw.rect(
            screen,
            CARD,
            status_rect,
            border_radius=14
        )

        pygame.draw.circle(
            screen,
            RED if isinstance(self, BFSInfectionScreen) else self.experiment["accent"],
            (status_rect.x + 17, status_rect.centery),
            4
        )

        status_text = self.label_font.render(
            "SIMULATION READY",
            True,
            WHITE
        )

        screen.blit(status_text, (status_rect.x + 30, status_rect.y + 9))

        pygame.draw.line(
            screen,
            BORDER,
            (30, 95),
            (screen.get_width() - 30, 95),
            1
)


class ComparisonScreen:
    """
    Side-by-side algorithm comparison on an identical city map.

    Both algorithms run independently, using the same:
    - City
    - Start and goal
    - Movement rules
    - Danger weights, where applicable

    Playback controls operate on both visualizations.
    """

    EXPERIMENTS = {
        "bfs_dfs": {
            "title": "BFS vs DFS",
            "subtitle": "UNWEIGHTED GRAPH TRAVERSAL",
            "left_name": "BFS",
            "right_name": "DFS",
            "left_description": "FIFO QUEUE",
            "right_description": "LIFO STACK",
            "left_color": BLUE,
            "right_color": LAVENDER,
            "left_runner": run_bfs_traversal,
            "right_runner": run_dfs,
        },
        "astar_dijkstra": {
            "title": "Dijkstra vs A*",
            "subtitle": "WEIGHTED SHORTEST-PATH SEARCH",
            "left_name": "DIJKSTRA",
            "right_name": "A*",
            "left_description": "UNINFORMED WEIGHTED SEARCH",
            "right_description": "MANHATTAN HEURISTIC",
            "left_color": YELLOW,
            "right_color": BLUE,
            "left_runner": run_dijkstra,
            "right_runner": run_astar,
        },
    }

    def __init__(self, experiment_key):
        if experiment_key not in self.EXPERIMENTS:
            raise ValueError(
                f"Unknown comparison: {experiment_key}"
            )

        self.experiment_key = experiment_key
        self.experiment = self.EXPERIMENTS[experiment_key]

        self.city = load_city_map()

        start = self.city.start
        goal = self.city.goal

        # Both algorithms use the same city and endpoints.
        if experiment_key == "bfs_dfs":
            self.left_result = self.experiment["left_runner"](
                self.city, start, goal
            )
            self.right_result = self.experiment["right_runner"](
                self.city, start, goal
            )
        else:
            self.left_result = self.experiment["left_runner"](
                self.city, start, goal
            )
            self.right_result = self.experiment["right_runner"](
                self.city, start, goal
            )

        self.left_animation = AnimationController(
            self.left_result,
            speed=DEFAULT_ANIMATION_SPEED
        )

        self.right_animation = AnimationController(
            self.right_result,
            speed=DEFAULT_ANIMATION_SPEED
        )

        self.playing = False
        self.speed = DEFAULT_ANIMATION_SPEED

        self.title_font = pygame.font.SysFont(
            FONT, 25, bold=True
        )
        self.heading_font = pygame.font.SysFont(
            FONT, 19, bold=True
        )
        self.label_font = pygame.font.SysFont(
            FONT, 11, bold=True
        )
        self.body_font = pygame.font.SysFont(
            FONT, 13
        )
        self.small_font = pygame.font.SysFont(
            FONT, 11
        )
        
        self.back_button = pygame.Rect(30, 24, 120, 38)

        self.left_panel_rect = pygame.Rect(30, 110, 675, 650)
        self.right_panel_rect = pygame.Rect(735, 110, 675, 650)

        self.left_grid_rect = pygame.Rect(170, 165, 390, 390)
        self.right_grid_rect = pygame.Rect(875, 165, 390, 390)

        self.play_button = pygame.Rect(430, 835, 100, 38)
        self.step_button = pygame.Rect(545, 835, 110, 38)
        self.reset_button = pygame.Rect(670, 835, 100, 38)
        self.slower_button = pygame.Rect(785, 835, 90, 38)
        self.faster_button = pygame.Rect(890, 835, 90, 38)

    # -----------------------------------------------------
    # INPUT
    # -----------------------------------------------------

    def handle_event(self, event):

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                self.pause()
                return "menu"

            elif event.key == pygame.K_SPACE:
                self.toggle_playback()

            elif event.key == pygame.K_RIGHT:
                self.pause()
                self.next_step()

            elif event.key == pygame.K_LEFT:
                self.pause()
                self.previous_step()

            elif event.key == pygame.K_r:
                self.reset()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            if self.back_button.collidepoint(event.pos):
                self.pause()
                return "menu"

            elif self.play_button.collidepoint(event.pos):
                self.toggle_playback()

            elif self.step_button.collidepoint(event.pos):
                self.pause()
                self.next_step()

            elif self.reset_button.collidepoint(event.pos):
                self.reset()

            elif self.slower_button.collidepoint(event.pos):
                self.set_speed(self.speed - 1)

            elif self.faster_button.collidepoint(event.pos):
                self.set_speed(self.speed + 1)

        return None

    # -----------------------------------------------------
    # PLAYBACK
    # -----------------------------------------------------

    def toggle_playback(self):

        self.playing = not self.playing

        if self.playing:
            self.left_animation.toggle_playback()
            self.right_animation.toggle_playback()
        else:
            self.pause()

    def pause(self):

        self.playing = False

        self.left_animation.pause()
        self.right_animation.pause()

    def next_step(self):

        self.left_animation.next_step()
        self.right_animation.next_step()

    def previous_step(self):

        self.left_animation.previous_step()
        self.right_animation.previous_step()

    def reset(self):

        self.pause()

        self.left_animation.reset()
        self.right_animation.reset()

    def set_speed(self, speed):

        self.speed = max(1, min(20, speed))

        self.left_animation.set_speed(self.speed)
        self.right_animation.set_speed(self.speed)

    def update(self, delta_time):

        if self.playing:
            self.left_animation.update(delta_time)
            self.right_animation.update(delta_time)

            left_step = self.left_animation.get_current_step()
            right_step = self.right_animation.get_current_step()

            left_finished = (
                not self.left_result.trace
                or (
                    left_step is not None
                    and left_step.step_number
                    == self.left_result.trace[-1].step_number
                )
            )

            right_finished = (
                not self.right_result.trace
                or (
                    right_step is not None
                    and right_step.step_number
                    == self.right_result.trace[-1].step_number
                )
            )

            if left_finished and right_finished:
                self.pause()

    # -----------------------------------------------------
    # MAIN DRAW
    # -----------------------------------------------------

    def draw(self, screen):

        screen.fill(BG)

        self._draw_header(screen)

        self._draw_algorithm_panel(
            screen,
            self.left_panel_rect,
            self.left_grid_rect,
            self.experiment["left_name"],
            self.experiment["left_description"],
            self.experiment["left_color"],
            self.left_result,
            self.left_animation
        )

        self._draw_algorithm_panel(
            screen,
            self.right_panel_rect,
            self.right_grid_rect,
            self.experiment["right_name"],
            self.experiment["right_description"],
            self.experiment["right_color"],
            self.right_result,
            self.right_animation
        )

        self._draw_comparison_summary(screen)
        self._draw_controls(screen)

    # -----------------------------------------------------
    # HEADER
    # -----------------------------------------------------

    def _draw_header(self, screen):

        pygame.draw.rect(
            screen,
            CARD,
            self.back_button,
            border_radius=6
        )

        pygame.draw.rect(
            screen,
            BORDER,
            self.back_button,
            width=1,
            border_radius=6
        )

        back_text = self.small_font.render(
            "<  MAIN MENU",
            True,
            WHITE
        )

        screen.blit(
            back_text,
            back_text.get_rect(center=self.back_button.center)
        )

        title = self.title_font.render(
            self.experiment["title"],
            True,
            WHITE
        )
        screen.blit(title, (155, 22))

        subtitle = self.small_font.render(
            self.experiment["subtitle"],
            True,
            LAVENDER
        )
        screen.blit(subtitle, (157, 55))

        status = self.small_font.render(
            "SAME CITY  /  SAME START  /  SAME GOAL",
            True,
            MUTED
        )

        screen.blit(
            status,
            status.get_rect(midright=(screen.get_width() - 30, 43))
        )

        pygame.draw.line(
            screen,
            BORDER,
            (30, 82),
            (screen.get_width() - 30, 82),
            1
        )

    # -----------------------------------------------------
    # ALGORITHM PANEL
    # -----------------------------------------------------

    def _draw_algorithm_panel(
        self,
        screen,
        panel_rect,
        grid_rect,
        name,
        description,
        accent,
        result,
        animation
    ):

        pygame.draw.rect(
            screen,
            PANEL,
            panel_rect,
            border_radius=10
        )

        pygame.draw.rect(
            screen,
            BORDER,
            panel_rect,
            width=1,
            border_radius=10
        )

        title = self.heading_font.render(
            name,
            True,
            accent
        )
        screen.blit(title, (panel_rect.x + 20, 116))

        subtitle = self.small_font.render(
            description,
            True,
            MUTED
        )
        screen.blit(subtitle, (panel_rect.x + 20, 143))

        step = animation.get_current_step()

        self._draw_comparison_grid(
            screen,
            grid_rect,
            step,
            result
        )

        self._draw_panel_metrics(
            screen,
            panel_rect,
            name,
            step,
            result,
            animation
        )

    # -----------------------------------------------------
    # GRID RENDERER
    # -----------------------------------------------------


    def _draw_comparison_grid(
        self,
        screen,
        grid_rect,
        step,
        result
    ):
        rows = self.city.rows
        cols = self.city.cols

        cell_size = min(
            grid_rect.width // cols,
            grid_rect.height // rows
        )

        # Palette: consistent with the selected Coolors palette.
        road = (75, 72, 85)
        building = (53, 50, 61)
        building_border = (125, 119, 137)
        visited_color = (42, 89, 139)
        frontier_color = (248, 222, 126)
        path_color = (166, 159, 190)
        danger_color = (112, 96, 64)
        current_color = (247, 244, 237)

        start_color = (42, 89, 139)
        goal_color = (248, 222, 126)
        zombie_color = (220, 52, 59)

        visited = set(step.visited) if step else set()

        frontier = set()
        if step:
            frontier.update(step.frontier)
            frontier.update(step.queue)
            frontier.update(step.stack)
            frontier.update(step.open_set)

        current = step.current if step else None

        finished = (
            step is not None
            and bool(result.trace)
            and step.step_number == result.trace[-1].step_number
        )

        path = set(result.path) if finished else set()

        marker_font = pygame.font.SysFont(
            FONT, 11, bold=True
        )

        # Draw base map and algorithm state.
        for row in range(rows):
            for col in range(cols):

                cell = (row, col)

                x = grid_rect.x + col * cell_size
                y = grid_rect.y + row * cell_size

                if not is_walkable(self.city, cell):
                    color = building

                elif cell in self.city.danger_map:
                    color = danger_color

                else:
                    color = road

                if cell in visited:
                    color = visited_color

                if cell in frontier:
                    color = frontier_color

                if cell in path:
                    color = path_color

                if cell == current:
                    color = current_color

                rect = pygame.Rect(
                    x + 1,
                    y + 1,
                    cell_size - 2,
                    cell_size - 2
                )

                pygame.draw.rect(
                    screen,
                    color,
                    rect,
                    border_radius=4
                )

                # Make blocked buildings distinguishable.
                if not is_walkable(self.city, cell):
                    pygame.draw.rect(
                        screen,
                        building_border,
                        rect,
                        1,
                        border_radius=4
                    )

        # Draw a continuous route through cell centres.
        if len(result.path) > 1 and finished:

            points = []

            for row, col in result.path:
                points.append((
                    grid_rect.x + col * cell_size + cell_size // 2,
                    grid_rect.y + row * cell_size + cell_size // 2
                ))

            pygame.draw.lines(
                screen,
                path_color,
                False,
                points,
                4
            )

        # Draw current node outline.
        if current is not None:
            row, col = current

            current_rect = pygame.Rect(
                grid_rect.x + col * cell_size + 1,
                grid_rect.y + row * cell_size + 1,
                cell_size - 2,
                cell_size - 2
            )

            pygame.draw.rect(
                screen,
                current_color,
                current_rect,
                2,
                border_radius=4
            )

        # Persistent location markers are drawn last.
        markers = [
            (self.city.start, "S", start_color, WHITE),
            (self.city.goal, "G", goal_color, BG)
        ]

        for source in self.city.zombie_sources:
            markers.append(
                (source, "Z", zombie_color, WHITE)
            )

        for cell, label, color, text_color in markers:

            row, col = cell

            center = (
                grid_rect.x + col * cell_size + cell_size // 2,
                grid_rect.y + row * cell_size + cell_size // 2
            )

            radius = max(9, cell_size // 3)

            pygame.draw.circle(
                screen,
                color,
                center,
                radius
            )

            pygame.draw.circle(
                screen,
                WHITE,
                center,
                radius,
                2
            )

            text = marker_font.render(
                label,
                True,
                text_color
            )

            screen.blit(
                text,
                text.get_rect(center=center)
            )


    # -----------------------------------------------------
    # METRICS
    # -----------------------------------------------------



    def _draw_panel_metrics(
        self,
        screen,
        panel_rect,
        name,
        step,
        result,
        animation
    ):
        x = panel_rect.x + 18
        right = panel_rect.right - 18

        # LIVE EXECUTION STATE
        structure_y = panel_rect.y + 465

        heading = self.label_font.render(
            "LIVE EXECUTION STATE",
            True,
            LAVENDER
        )
        screen.blit(heading, (x, structure_y))

        if step is None:
            lines = ["Waiting for execution..."]

        elif name == "BFS":
            lines = [
                "FIFO QUEUE",
                self._format_cells(step.queue or step.frontier)
            ]

        elif name == "DFS":
            lines = [
                "LIFO STACK",
                self._format_cells(step.stack or step.frontier)
            ]

        elif name == "DIJKSTRA":
            lines = [
                "PRIORITY FRONTIER",
                self._format_cells(
                    step.details.get(
                        "priority_queue",
                        step.frontier
                    )
                ),
                f"SETTLED NODES: {len(step.visited)}"
            ]

        else:
            current = step.current

            lines = [
                "OPEN SET",
                self._format_cells(step.open_set),
                f"CLOSED SET: {len(step.closed_set)}"
            ]

            if current is not None:
                g = step.g_scores.get(current, 0)
                h = step.h_scores.get(current, 0)
                f = step.f_scores.get(current, g + h)

                lines.append(
                    f"g: {g:.1f}   h: {h:.1f}   f: {f:.1f}"
                )

        line_y = structure_y + 18

        for index, line in enumerate(lines[:4]):
            color = WHITE if index == 0 else MUTED

            font = pygame.font.SysFont(
                FONT,
                10 if index == 1 else 11
            )

            text = font.render(line, True, color)

            if text.get_width() > right - x:
                text = pygame.font.SysFont(
                    FONT, 9
                ).render(line, True, color)

            screen.blit(text, (x, line_y))
            line_y += 14

        # PERFORMANCE METRICS
        metrics_y = panel_rect.y + 535

        pygame.draw.line(
            screen,
            BORDER,
            (x, metrics_y - 9),
            (right, metrics_y - 9),
            1
        )

        heading = self.label_font.render(
            "PERFORMANCE METRICS",
            True,
            LAVENDER
        )
        screen.blit(heading, (x, metrics_y))

        metrics = result.metrics

        visited = metrics.get(
            "visited_nodes",
            len(result.visited_order)
        )

        edges = metrics.get("edges_examined", 0)

        runtime = metrics.get(
            "runtime_ms",
            metrics.get("runtime", 0)
        )

        if "runtime_ms" not in metrics:
            runtime *= 1000

        max_frontier = metrics.get(
            "max_frontier_size",
            metrics.get(
                "max_queue_size",
                metrics.get(
                    "max_stack_size",
                    metrics.get("max_open_size", 0)
                )
            )
        )

        column_2 = x + 190

        self._draw_metric(
            screen, x, metrics_y + 20,
            "VISITED NODES", str(visited)
        )

        self._draw_metric(
            screen, column_2, metrics_y + 20,
            "EDGES EXAMINED", str(edges)
        )

        self._draw_metric(
            screen, x, metrics_y + 56,
            "RUNTIME", f"{runtime:.4f} ms"
        )

        self._draw_metric(
            screen, column_2, metrics_y + 56,
            "MAX FRONTIER", str(max_frontier)
        )

        finished = (
            step is not None
            and bool(result.trace)
            and step.step_number == result.trace[-1].step_number
        )

        if finished and result.total_cost is not None:
            self._draw_metric(
                screen, x, metrics_y + 92,
                "FINAL PATH COST",
                f"{result.total_cost:.2f}"
            )


    def _format_cells(self, cells, limit=5):
        if not cells:
            return "Empty"

        displayed = [
            f"({r},{c})" for r, c in cells[:limit]
        ]

        remaining = len(cells) - limit

        text = "   ".join(displayed)

        if remaining > 0:
            text += f"   +{remaining} more"

        return text


    def _draw_metric(self, screen, x, y, label, value):

        label_surface = self.label_font.render(
            label,
            True,
            SUBTLE
        )

        value_surface = self.body_font.render(
            value,
            True,
            WHITE
        )

        screen.blit(label_surface, (x, y))
        screen.blit(value_surface, (x, y + 16))

    # -----------------------------------------------------
    # COMPARISON SUMMARY
    # -----------------------------------------------------


    def _draw_comparison_summary(self, screen):

        left_step = self.left_animation.get_current_step()
        right_step = self.right_animation.get_current_step()

        left_finished = (
            not self.left_result.trace
            or (
                left_step is not None
                and left_step.step_number
                == self.left_result.trace[-1].step_number
            )
        )

        right_finished = (
            not self.right_result.trace
            or (
                right_step is not None
                and right_step.step_number
                == self.right_result.trace[-1].step_number
            )
        )

        if left_finished and right_finished:

            left_visited = len(self.left_result.visited_order)
            right_visited = len(self.right_result.visited_order)

            difference = left_visited - right_visited

            if difference > 0:
                summary = (
                    f"{self.experiment['right_name']} explored "
                    f"{difference} fewer nodes."
                )

            elif difference < 0:
                summary = (
                    f"{self.experiment['left_name']} explored "
                    f"{abs(difference)} fewer nodes."
                )

            else:
                summary = (
                    "Both algorithms explored the same number of nodes."
                )

            color = YELLOW

        else:
            summary = "Complete both executions to reveal the comparison."
            color = MUTED

        text = self.body_font.render(summary, True, color)

        screen.blit(
            text,
            text.get_rect(center=(screen.get_width() // 2, 790))
        )

        note = self.small_font.render(
            "Results are specific to this city map and its search conditions.",
            True,
            MUTED
        )

        screen.blit(
            note,
            note.get_rect(center=(screen.get_width() // 2, 812))
        )


    # -----------------------------------------------------
    # CONTROLS
    # -----------------------------------------------------

    def _draw_control_button(self, screen, rect, label, enabled=True):

        color = CARD if enabled else PANEL

        pygame.draw.rect(
            screen,
            color,
            rect,
            border_radius=6
        )

        pygame.draw.rect(
            screen,
            BORDER,
            rect,
            width=1,
            border_radius=6
        )

        text = self.small_font.render(
            label,
            True,
            WHITE if enabled else SUBTLE
        )

        screen.blit(
            text,
            text.get_rect(center=rect.center)
        )

    def _draw_controls(self, screen):

        self._draw_control_button(
            screen,
            self.play_button,
            "PAUSE" if self.playing else "PLAY"
        )

        self._draw_control_button(
            screen,
            self.step_button,
            "NEXT STEP"
        )

        self._draw_control_button(
            screen,
            self.reset_button,
            "RESET"
        )

        self._draw_control_button(
            screen,
            self.slower_button,
            "SLOWER"
        )

        self._draw_control_button(
            screen,
            self.faster_button,
            "FASTER"
        )

        speed_text = self.small_font.render(
            f"{self.speed} STEPS/S",
            True,
            MUTED
        )

        screen.blit(speed_text, (1000, 847))
