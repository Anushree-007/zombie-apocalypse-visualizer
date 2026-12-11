
import json
from pathlib import Path
from copy import deepcopy

from core.models import City, Cell


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MAP_PATH = PROJECT_ROOT / "data" / "city_map.json"


def load_city_map(path=DEFAULT_MAP_PATH) -> City:
    path = Path(path)

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    rows = data["rows"]
    cols = data["cols"]
    raw_grid = data["grid"]

    if len(raw_grid) != rows:
        raise ValueError("Grid row count does not match rows.")

    if any(len(row) != cols for row in raw_grid):
        raise ValueError("One or more grid rows have an incorrect length.")

    grid = [list(row) for row in raw_grid]

    starts = []
    goals = []
    zombies = []

    for r in range(rows):
        for c in range(cols):
            value = grid[r][c]

            if value == "S":
                starts.append((r, c))
                grid[r][c] = "."

            elif value == "G":
                goals.append((r, c))
                grid[r][c] = "."

            elif value == "Z":
                zombies.append((r, c))
                grid[r][c] = "."

            elif value not in (".", "#"):
                raise ValueError(
                    f"Invalid grid character {value!r} at {(r, c)}"
                )

    if len(starts) != 1:
        raise ValueError("The map must contain exactly one start cell.")

    if len(goals) != 1:
        raise ValueError("The map must contain exactly one goal cell.")

    danger_map = {}

    for item in data.get("danger_cells", []):
        cell = (item["row"], item["col"])
        danger = float(item["danger"])

        if cell in danger_map:
            raise ValueError(f"Duplicate danger entry for {cell}")

        danger_map[cell] = danger

    city = City(
        name=data.get("name", "Unnamed City"),
        rows=rows,
        cols=cols,
        grid=grid,
        start=starts[0],
        goal=goals[0],
        zombie_sources=zombies,
        danger_map=danger_map
    )

    validate_city(city)
    return city


def is_inside_city(city: City, cell: Cell) -> bool:
    r, c = cell
    return 0 <= r < city.rows and 0 <= c < city.cols


def is_walkable(city: City, cell: Cell) -> bool:
    if not is_inside_city(city, cell):
        return False

    r, c = cell
    return city.grid[r][c] != "#"


def get_cell_type(city: City, cell: Cell) -> str:
    if not is_inside_city(city, cell):
        return "outside"

    if not is_walkable(city, cell):
        return "building"

    if cell == city.start:
        return "start"

    if cell == city.goal:
        return "goal"

    if cell in city.zombie_sources:
        return "zombie"

    if city.danger_map.get(cell, 0) > 0:
        return "danger"

    return "road"


def validate_city(city: City) -> None:
    if city.rows <= 0 or city.cols <= 0:
        raise ValueError("City dimensions must be positive.")

    if len(city.grid) != city.rows:
        raise ValueError("Incorrect grid row count.")

    if any(len(row) != city.cols for row in city.grid):
        raise ValueError("Incorrect grid column count.")

    if not is_walkable(city, city.start):
        raise ValueError("Start position is not walkable.")

    if not is_walkable(city, city.goal):
        raise ValueError("Goal position is not walkable.")

    for zombie in city.zombie_sources:
        if not is_walkable(city, zombie):
            raise ValueError(f"Zombie source {zombie} is not walkable.")

    for cell, danger in city.danger_map.items():
        if not is_walkable(city, cell):
            raise ValueError(f"Danger cell {cell} is not walkable.")

        if danger < 0:
            raise ValueError("Danger values cannot be negative.")


def create_evacuation_map(
    city: City,
    infection_times: dict[Cell, int],
    freeze_time: int
) -> City:
    """
    Return a copy of the city with cells infected at or before
    freeze_time converted into blocked cells.
    """
    new_city = deepcopy(city)

    for cell, infection_time in infection_times.items():
        if infection_time <= freeze_time:
            r, c = cell
            new_city.grid[r][c] = "#"

    # Remove zombie sources that are now blocked.
    new_city.zombie_sources = [
        cell for cell in new_city.zombie_sources
        if is_walkable(new_city, cell)
    ]

    # Remove danger entries for blocked cells.
    new_city.danger_map = {
        cell: danger
        for cell, danger in new_city.danger_map.items()
        if is_walkable(new_city, cell)
    }

    validate_city(new_city)
    return new_city
