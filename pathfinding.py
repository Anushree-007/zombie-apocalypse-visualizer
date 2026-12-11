
from core.models import Cell


def reconstruct_path(
    predecessors: dict[Cell, Cell | None],
    start: Cell,
    goal: Cell
) -> list[Cell]:
    """
    Reconstruct a path from start to goal using predecessor links.
    Returns an empty list if the goal cannot be reached.
    """
    if start == goal:
        return [start]

    if goal not in predecessors:
        return []

    path = []
    current = goal

    while current is not None:
        path.append(current)

        if current == start:
            path.reverse()
            return path

        current = predecessors.get(current)

    return []
