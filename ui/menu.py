
import pygame

from config import WINDOW_WIDTH, WINDOW_HEIGHT
from core.city import load_city_map, is_walkable


# ---------------------------------------------------------
# Z-ROUTE DESIGN SYSTEM
# ---------------------------------------------------------

BG = (30, 28, 36)
PANEL = (42, 39, 49)
PANEL_ALT = (52, 48, 60)
CARD = (48, 45, 56)
CARD_HOVER = (62, 57, 70)

BORDER = (83, 77, 94)
BORDER_HOVER = (166, 159, 190)

WHITE = (247, 244, 237)
MUTED = (190, 184, 199)
SUBTLE = (143, 136, 154)

VIOLET_GREY = (78, 74, 89)
LAVENDER = (166, 159, 190)
BLUE = (42, 89, 139)
YELLOW = (248, 222, 126)
RED = (220, 52, 59)

ROAD = (78, 74, 89)
BUILDING = (40, 37, 46)
GRID_BORDER = (105, 98, 116)

FONT = "arial"

MENU_WIDTH = 1200
MENU_HEIGHT = 790

EXPERIMENTS = [
    {
        "key": "infection",
        "number": "01",
        "category": "BFS / MULTI-SOURCE SEARCH",
        "title": "Outbreak Propagation",
        "description": "Model the spread of infection across the city.",
        "accent": RED,
        "shortcut": "1",
        "symbol": "BFS",
    },
    {
        "key": "dfs",
        "number": "02",
        "category": "DFS / GRAPH TRAVERSAL",
        "title": "City Exploration",
        "description": "Explore connected streets through depth-first search.",
        "accent": LAVENDER,
        "shortcut": "2",
        "symbol": "DFS",
    },
    {
        "key": "dijkstra",
        "number": "03",
        "category": "DIJKSTRA / WEIGHTED SEARCH",
        "title": "Safest Route",
        "description": "Calculate a minimum-cost route through danger zones.",
        "accent": YELLOW,
        "shortcut": "3",
        "symbol": "D",
    },
    {
        "key": "astar",
        "number": "04",
        "category": "A* / HEURISTIC SEARCH",
        "title": "Heuristic Navigation",
        "description": "Navigate towards the goal using Manhattan distance.",
        "accent": BLUE,
        "shortcut": "4",
        "symbol": "A*",
    },
    {
        "key": "bfs_dfs",
        "number": "05",
        "category": "COMPARATIVE ANALYSIS",
        "title": "BFS vs DFS",
        "description": "Compare exploration patterns and traversal metrics.",
        "accent": LAVENDER,
        "shortcut": "5",
        "symbol": "VS",
    },
    {
        "key": "astar_dijkstra",
        "number": "06",
        "category": "COMPARATIVE ANALYSIS",
        "title": "Dijkstra vs A*",
        "description": "Evaluate optimal costs and search efficiency.",
        "accent": YELLOW,
        "shortcut": "6",
        "symbol": "VS",
    },
]


class MenuScreen:

    def __init__(self):
        self.title_font = pygame.font.SysFont("segoeui", 40, bold=True)
        self.hero_font = pygame.font.SysFont("segoeui", 39, bold=True)
        self.card_title_font = pygame.font.SysFont("segoeui", 20, bold=True)

        self.category_font = pygame.font.SysFont("segoeui", 11, bold=True)
        self.body_font = pygame.font.SysFont("segoeui", 14)
        self.small_font = pygame.font.SysFont("segoeui", 12)
        self.number_font = pygame.font.SysFont("segoeui", 14, bold=True)
        self.symbol_font = pygame.font.SysFont("segoeui", 14, bold=True)
        self.footer_font = pygame.font.SysFont("segoeui", 12)
        self.map_label_font = pygame.font.SysFont("segoeui", 10, bold=True)

        self.hovered_index = None
        self.selected_experiment = None

        self.city = load_city_map()

        self.left_panel = pygame.Rect(48, 112, 330, 570)
        self.right_panel = pygame.Rect(408, 112, 744, 570)

        self.card_rects = []
        self._build_card_rects()

    # -----------------------------------------------------
    # CARD LAYOUT
    # -----------------------------------------------------

    def _build_card_rects(self):
        self.card_rects.clear()

        start_x = 426
        start_y = 205

        card_width = 354
        card_height = 148

        horizontal_gap = 18
        vertical_gap = 15

        for index in range(6):
            column = index % 2
            row = index // 2

            x = start_x + column * (card_width + horizontal_gap)
            y = start_y + row * (card_height + vertical_gap)

            self.card_rects.append(
                pygame.Rect(x, y, card_width, card_height)
            )

    # -----------------------------------------------------
    # INPUT
    # -----------------------------------------------------

    def handle_event(self, event):

        if event.type == pygame.MOUSEMOTION:
            mouse_x = int(event.pos[0] * MENU_WIDTH / WINDOW_WIDTH)
            mouse_y = int(event.pos[1] * MENU_HEIGHT / WINDOW_HEIGHT)
            mouse_pos = (mouse_x, mouse_y)

            self.hovered_index = None

            for index, rect in enumerate(self.card_rects):
                if rect.collidepoint(mouse_pos):
                    self.hovered_index = index
                    break

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_x = int(event.pos[0] * MENU_WIDTH / WINDOW_WIDTH)
                mouse_y = int(event.pos[1] * MENU_HEIGHT / WINDOW_HEIGHT)
                mouse_pos = (mouse_x, mouse_y)

                for index, rect in enumerate(self.card_rects):
                    if rect.collidepoint(mouse_pos):
                        self.selected_experiment = EXPERIMENTS[index]["key"]
                        return self.selected_experiment

        elif event.type == pygame.KEYDOWN:
            if pygame.K_1 <= event.key <= pygame.K_6:
                index = event.key - pygame.K_1
                self.selected_experiment = EXPERIMENTS[index]["key"]
                return self.selected_experiment

        return None

    # -----------------------------------------------------
    # MAIN DRAW
    # -----------------------------------------------------

    def draw(self, screen):

        menu_surface = pygame.Surface((MENU_WIDTH, MENU_HEIGHT))

        menu_surface.fill(BG)

        self._draw_background(menu_surface)
        self._draw_topbar(menu_surface)
        self._draw_left_panel(menu_surface)
        self._draw_right_panel(menu_surface)
        self._draw_footer(menu_surface)

        scaled_menu = pygame.transform.smoothscale(
            menu_surface,
            screen.get_size()
        )

        screen.blit(scaled_menu, (0, 0))

    # -----------------------------------------------------
    # BACKGROUND
    # -----------------------------------------------------

    def _draw_background(self, screen):

        width, height = screen.get_size()

        pygame.draw.circle(
            screen,
            (36, 33, 44),
            (width - 30, 30),
            260,
            1
        )

        pygame.draw.circle(
            screen,
            (36, 33, 44),
            (width - 30, 30),
            210,
            1
        )

        pygame.draw.rect(
            screen,
            BLUE,
            (0, 0, width, 3)
        )
    
    # -----------------------------------------------------
    # TOP BAR
    # -----------------------------------------------------

    def _draw_topbar(self, screen):

        # Compact project mark
        pygame.draw.rect(
            screen,
            BLUE,
            (48, 31, 29, 29),
            border_radius=6
        )

        pygame.draw.line(
            screen,
            WHITE,
            (55, 45),
            (70, 45),
            2
        )

        pygame.draw.line(
            screen,
            WHITE,
            (62, 38),
            (62, 52),
            2
        )

        brand = self.small_font.render(
            "Z-ROUTE",
            True,
            WHITE
        )
        screen.blit(brand, (88, 32))

        sub_brand = self.small_font.render(
            "ALGORITHM VISUALIZATION LAB",
            True,
            SUBTLE
        )
        screen.blit(sub_brand, (88, 47))

        course = self.small_font.render(
            "CS3101  /  DESIGN AND ANALYSIS OF ALGORITHMS",
            True,
            MUTED
        )
        course_rect = course.get_rect(
            midright=(1152, 45)
        )
        screen.blit(course, course_rect)

        pygame.draw.line(
            screen,
            BORDER,
            (48, 80),
            (1152, 80),
            1
        )

    # -----------------------------------------------------
    # LEFT PANEL
    # -----------------------------------------------------

    def _draw_left_panel(self, screen):

        rect = self.left_panel

        pygame.draw.rect(
            screen,
            PANEL,
            rect,
            border_radius=12
        )

        pygame.draw.rect(
            screen,
            BORDER,
            rect,
            width=1,
            border_radius=12
        )

        x = rect.x + 24

        # Section label
        label = self.category_font.render(
            "PROJECT OVERVIEW",
            True,
            LAVENDER
        )
        screen.blit(label, (x, rect.y + 23))

        # Main title
        title = self.hero_font.render(
            "Z-ROUTE",
            True,
            WHITE
        )
        screen.blit(title, (x - 2, rect.y + 48))

        # Short project statement
        line1 = self.body_font.render(
            "An algorithmic study of urban",
            True,
            MUTED
        )
        line2 = self.body_font.render(
            "navigation during an outbreak.",
            True,
            MUTED
        )

        screen.blit(line1, (x, rect.y + 104))
        screen.blit(line2, (x, rect.y + 123))

        pygame.draw.line(
            screen,
            BORDER,
            (x, rect.y + 158),
            (rect.right - 24, rect.y + 158),
            1
        )

        # City map heading
        map_heading = self.category_font.render(
            "CITY NETWORK",
            True,
            WHITE
        )
        screen.blit(map_heading, (x, rect.y + 177))

        map_info = self.small_font.render(
            "10 x 10  /  FOUR-DIRECTIONAL GRAPH",
            True,
            SUBTLE
        )
        screen.blit(map_info, (x, rect.y + 195))

        self._draw_city_map(screen, x + 12, rect.y + 226)

        # Map legend
        legend_y = rect.y + 465

        self._draw_legend_item(
            screen, x, legend_y, BLUE, "START"
        )
        self._draw_legend_item(
            screen, x + 145, legend_y, YELLOW, "GOAL"
        )

        self._draw_legend_item(
            screen, x, legend_y + 24, RED, "INFECTION"
        )
        self._draw_legend_item(
            screen, x + 145, legend_y + 24, GRID_BORDER, "BLOCKED"
        )

        self._draw_legend_item(
            screen, x, legend_y + 48, (104, 91, 67), "DANGER"
        )
        self._draw_legend_item(
            screen, x + 145, legend_y + 48, ROAD, "ROAD"
        )

    # -----------------------------------------------------
    # CITY NETWORK VISUAL
    # -----------------------------------------------------


    def _draw_city_map(self, screen, start_x, start_y):
        cell_size = 19
        gap = 3

        for row in range(self.city.rows):
            for col in range(self.city.cols):
                cell = (row, col)

                x = start_x + col * (cell_size + gap)
                y = start_y + row * (cell_size + gap)

                # Determine special cells from the City model,
                # not from the raw grid characters.
                if cell == self.city.start:
                    cell_type = "S"
                    color = BLUE

                elif cell == self.city.goal:
                    cell_type = "G"
                    color = YELLOW

                elif cell in self.city.zombie_sources:
                    cell_type = "Z"
                    color = RED

                elif not is_walkable(self.city, cell):
                    cell_type = "#"
                    color = BUILDING

                elif cell in self.city.danger_map:
                    cell_type = "D"
                    color = (104, 91, 67)

                else:
                    cell_type = "."
                    color = ROAD

                cell_rect = pygame.Rect(
                    x, y, cell_size, cell_size
                )

                pygame.draw.rect(
                    screen,
                    color,
                    cell_rect,
                    border_radius=3
                )

                # Subtle outline for blocked cells.
                if cell_type == "#":
                    pygame.draw.rect(
                        screen,
                        GRID_BORDER,
                        cell_rect,
                        width=1,
                        border_radius=3
                    )

                # Clear labels on special cells.
                if cell_type in ("S", "G", "Z"):
                    label = self.map_label_font.render(
                        cell_type,
                        True,
                        BG
                    )

                    label_rect = label.get_rect(
                        center=cell_rect.center
                    )
                    screen.blit(label, label_rect)

                # Danger cells get a restrained central marker.
                elif cell_type == "D":
                    pygame.draw.circle(
                        screen,
                        YELLOW,
                        cell_rect.center,
                        3
                    )


    def _draw_legend_item(self, screen, x, y, color, label):

        pygame.draw.rect(
            screen,
            color,
            (x, y + 2, 9, 9),
            border_radius=2
        )

        text = self.small_font.render(
            label,
            True,
            MUTED
        )
        screen.blit(text, (x + 16, y))

    # -----------------------------------------------------
    # RIGHT PANEL
    # -----------------------------------------------------

    def _draw_right_panel(self, screen):

        rect = self.right_panel

        pygame.draw.rect(
            screen,
            PANEL,
            rect,
            border_radius=12
        )

        pygame.draw.rect(
            screen,
            BORDER,
            rect,
            width=1,
            border_radius=12
        )

        heading = self.title_font.render(
            "Experiments",
            True,
            WHITE
        )
        screen.blit(heading, (rect.x + 20, rect.y + 18))

        subheading = self.small_font.render(
            "SELECT A MODULE",
            True,
            LAVENDER
        )
        subheading_rect = subheading.get_rect(
            midright=(rect.right - 22, rect.y + 39)
        )
        screen.blit(subheading, subheading_rect)

        pygame.draw.line(
            screen,
            BORDER,
            (rect.x + 20, rect.y + 76),
            (rect.right - 20, rect.y + 76),
            1
        )

        for index, experiment in enumerate(EXPERIMENTS):
            self._draw_experiment_card(
                screen,
                self.card_rects[index],
                experiment,
                index == self.hovered_index
            )

    # -----------------------------------------------------
    # EXPERIMENT CARD
    # -----------------------------------------------------

    def _draw_experiment_card(
        self,
        screen,
        rect,
        experiment,
        hovered
    ):

        background = CARD_HOVER if hovered else CARD

        pygame.draw.rect(
            screen,
            background,
            rect,
            border_radius=9
        )

        border_color = (
            BORDER_HOVER if hovered else BORDER
        )

        pygame.draw.rect(
            screen,
            border_color,
            rect,
            width=1,
            border_radius=9
        )

        accent = experiment["accent"]

        # Accent line
        pygame.draw.rect(
            screen,
            accent,
            (rect.x, rect.y + 15, 3, rect.height - 30),
            border_radius=2
        )

        # Number
        number = self.number_font.render(
            experiment["number"],
            True,
            accent
        )
        screen.blit(number, (rect.x + 19, rect.y + 19))

        # Category
        category = self.category_font.render(
            experiment["category"],
            True,
            SUBTLE
        )
        screen.blit(category, (rect.x + 52, rect.y + 21))

        # Title
        title = self.card_title_font.render(
            experiment["title"],
            True,
            WHITE
        )
        screen.blit(title, (rect.x + 19, rect.y + 58))

        # Description
        description = self.body_font.render(
            experiment["description"],
            True,
            MUTED
        )
        screen.blit(description, (rect.x + 19, rect.y + 91))

        # Algorithm symbol
        symbol_rect = pygame.Rect(
            rect.right - 54,
            rect.y + 16,
            35,
            27
        )

        pygame.draw.rect(
            screen,
            PANEL_ALT,
            symbol_rect,
            border_radius=5
        )

        symbol = self.symbol_font.render(
            experiment["symbol"],
            True,
            accent
        )
        symbol_pos = symbol.get_rect(
            center=symbol_rect.center
        )
        screen.blit(symbol, symbol_pos)

        # Bottom shortcut hint
        shortcut = self.small_font.render(
            f"KEY  {experiment['shortcut']}",
            True,
            SUBTLE
        )
        screen.blit(
            shortcut,
            (rect.x + 19, rect.bottom - 24)
        )

        if hovered:
            open_text = self.small_font.render(
                "OPEN MODULE  >",
                True,
                accent
            )
            open_rect = open_text.get_rect(
                midright=(rect.right - 18, rect.bottom - 18)
            )
            screen.blit(open_text, open_rect)

    # -----------------------------------------------------
    # FOOTER
    # -----------------------------------------------------

    def _draw_footer(self, screen):

        pygame.draw.line(
            screen,
            BORDER,
            (48, 711),
            (1152, 711),
            1
        )

        left = self.footer_font.render(
            "Z-ROUTE  /  GRAPH SEARCH AND PATHFINDING",
            True,
            SUBTLE
        )
        screen.blit(left, (48, 729))

        right = self.footer_font.render(
            "MOUSE OR KEYS 1–6 TO SELECT",
            True,
            MUTED
        )
        right_rect = right.get_rect(
            midright=(1152, 735)
        )
        screen.blit(right, right_rect)
