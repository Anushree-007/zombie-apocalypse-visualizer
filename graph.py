
from core.models import City, Cell
from core.city import is_walkable


# Fixed neighbor order: up, right, down, left.
# Keep this order consistent for fair BFS/DFS comparisons.
DIRECTIONS = [
    (-1, 0),
    (0, 1),
    (1, 0),
    (0, -1)
]


def get_neighbors(city: City, cell: Cell) -> list[Cell]:
    r, c = cell
    neighbors = []

    for dr, dc in DIRECTIONS:
        neighbor = (r + dr, c + dc)

        if is_walkable(city, neighbor):
            neighbors.append(neighbor)

    return neighbors


def get_edge_cost(city: City, current: Cell, neighbor: Cell) -> float:
    """
    Cost of moving from current to neighbor.

    Every move costs at least 1.
    Entering a dangerous destination cell adds its danger penalty.
    """
    if neighbor not in get_neighbors(city, current):
        raise ValueError(f"{neighbor} is not a valid neighbor of {current}")

    danger = city.danger_map.get(neighbor, 0)
    return 1.0 + danger


def manhattan_distance(a: Cell, b: Cell) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def build_adjacency_list(city: City) -> dict[Cell, list[Cell]]:
    adjacency = {}

    for r in range(city.rows):
        for c in range(city.cols):
            cell = (r, c)

            if is_walkable(city, cell):
                adjacency[cell] = get_neighbors(city, cell)

    return adjacency
