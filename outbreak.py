from collections import deque

from core.models import City, Cell
from core.graph import get_neighbors


DEFAULT_OUTBREAK_INTERVAL = 30


def compute_infection_waves(
    city: City,
    protected_cells: set[Cell] | None = None,
) -> dict[Cell, int]:
    """
    Compute the infection arrival wave (time step) for walkable cells
    using multi-source BFS starting from city.zombie_sources.
    Protected cells (such as start and goal safe hubs) are never infected.
    """
    protected = protected_cells or set()
    queue = deque()
    infection_times: dict[Cell, int] = {}

    for source in city.zombie_sources:
        if source not in protected and source not in infection_times:
            infection_times[source] = 0
            queue.append(source)

    while queue:
        current = queue.popleft()
        next_time = infection_times[current] + 1

        for neighbor in get_neighbors(city, current):
            if neighbor in protected or neighbor in infection_times:
                continue
            infection_times[neighbor] = next_time
            queue.append(neighbor)

    return infection_times


def compute_outbreak_wave(
    expansions: int,
    outbreak_spread: bool = True,
    spread_interval: int = DEFAULT_OUTBREAK_INTERVAL,
) -> int:
    """
    Determine the current outbreak wave from the number of node expansions.
    Wave 0 represents initial zombie sources; when dynamic spread is enabled,
    Wave 1 begins on the first expansion and advances every spread_interval.
    """
    if not outbreak_spread or expansions <= 0:
        return 0
    interval = max(1, spread_interval)
    return 1 + ((expansions - 1) // interval)


def get_outbreak_state(
    infection_times: dict[Cell, int],
    wave: int,
) -> tuple[list[Cell], list[Cell]]:
    """
    Return (infected_cells, frontier_cells) for the given outbreak wave.
    """
    infected = [cell for cell, t in infection_times.items() if t <= wave]
    frontier = [cell for cell, t in infection_times.items() if t == wave]
    return infected, frontier
