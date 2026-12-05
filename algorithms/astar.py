
import heapq
from itertools import count
from time import perf_counter

from core.models import City, Cell, TraceStep, AlgorithmResult
from core.graph import get_neighbors, get_edge_cost, manhattan_distance
from core.pathfinding import reconstruct_path


def run_astar(
    city: City,
    start: Cell,
    goal: Cell
) -> AlgorithmResult:
    """
    A* pathfinding using f(n) = g(n) + h(n).
    """
    start_time = perf_counter()

    g_scores = {start: 0.0}
    h_scores = {start: float(manhattan_distance(start, goal))}
    f_scores = {start: g_scores[start] + h_scores[start]}

    predecessors = {start: None}

    priority_queue = []
    counter = count()

    heapq.heappush(
        priority_queue,
        (f_scores[start], next(counter), start)
    )

    open_set = {start}
    closed_set = set()

    visited_order = []
    trace = []

    edges_examined = 0
    successful_relaxations = 0
    max_open_size = 1
    step_number = 0

    trace.append(TraceStep(
        step_number=step_number,
        current=None,
        event="initialize",
        message=f"A* initialized at {start}.",
        frontier=[start],
        open_set=list(open_set),
        closed_set=[],
        g_scores=dict(g_scores),
        h_scores=dict(h_scores),
        f_scores=dict(f_scores),
        details={
            "heuristic": "Manhattan distance",
            "priority_queue": [(start, f_scores[start])]
        }
    ))

    while priority_queue:
        current_f, _, current = heapq.heappop(priority_queue)

        # Ignore outdated queue entries.
        if current in closed_set:
            continue

        open_set.discard(current)
        closed_set.add(current)
        visited_order.append(current)

        step_number += 1

        trace.append(TraceStep(
            step_number=step_number,
            current=current,
            event="select_current",
            message=(
                f"Selected {current}: "
                f"g={g_scores[current]:.2f}, "
                f"h={h_scores[current]:.2f}, "
                f"f={current_f:.2f}."
            ),
            visited=list(visited_order),
            frontier=list(open_set),
            open_set=list(open_set),
            closed_set=list(closed_set),
            g_scores=dict(g_scores),
            h_scores=dict(h_scores),
            f_scores=dict(f_scores),
            details={
                "current_g": g_scores[current],
                "current_h": h_scores[current],
                "current_f": current_f,
                "priority_queue": [
                    (item[2], item[0])
                    for item in sorted(priority_queue)
                ]
            }
        ))

        if current == goal:
            break

        for neighbor in get_neighbors(city, current):
            edges_examined += 1

            if neighbor in closed_set:
                continue

            edge_cost = get_edge_cost(city, current, neighbor)
            tentative_g = g_scores[current] + edge_cost

            old_g = g_scores.get(neighbor, float("inf"))

            if tentative_g < old_g:
                predecessors[neighbor] = current
                g_scores[neighbor] = tentative_g

                h_scores[neighbor] = float(
                    manhattan_distance(neighbor, goal)
                )
                f_scores[neighbor] = (
                    tentative_g + h_scores[neighbor]
                )

                heapq.heappush(
                    priority_queue,
                    (f_scores[neighbor], next(counter), neighbor)
                )

                open_set.add(neighbor)
                successful_relaxations += 1
                max_open_size = max(max_open_size, len(open_set))

                step_number += 1

                trace.append(TraceStep(
                    step_number=step_number,
                    current=current,
                    event="update_scores",
                    message=(
                        f"Updated {neighbor}: "
                        f"g={tentative_g:.2f}, "
                        f"h={h_scores[neighbor]:.2f}, "
                        f"f={f_scores[neighbor]:.2f}."
                    ),
                    visited=list(visited_order),
                    frontier=list(open_set),
                    open_set=list(open_set),
                    closed_set=list(closed_set),
                    g_scores=dict(g_scores),
                    h_scores=dict(h_scores),
                    f_scores=dict(f_scores),
                    details={
                        "neighbor": neighbor,
                        "old_g": old_g,
                        "new_g": tentative_g,
                        "edge_cost": edge_cost,
                        "priority_queue": [
                            (item[2], item[0])
                            for item in sorted(priority_queue)
                        ]
                    }
                ))

    path = reconstruct_path(predecessors, start, goal)
    success = bool(path)

    elapsed = perf_counter() - start_time

    return AlgorithmResult(
        algorithm_name="A*",
        success=success,
        path=path,
        visited_order=visited_order,
        trace=trace,
        total_cost=g_scores.get(goal) if success else None,
        metrics={
            "runtime": elapsed,
            "visited_nodes": len(visited_order),
            "edges_examined": edges_examined,
            "successful_relaxations": successful_relaxations,
            "max_open_size": max_open_size,
            "closed_nodes": len(closed_set)
        },
        message=(
            "Optimal path found."
            if success
            else "No path exists between the start and goal."
        )
    )
