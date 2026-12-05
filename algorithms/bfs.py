
from collections import deque
from time import perf_counter

from core.models import City, Cell, TraceStep, AlgorithmResult
from core.graph import get_neighbors
from core.pathfinding import reconstruct_path


def run_bfs_infection(
    city: City,
    zombie_sources: list[Cell] | None = None
) -> AlgorithmResult:
    """
    Multi-source BFS that calculates the infection time
    of every reachable cell.
    """
    start_time = perf_counter()

    sources = (
        list(city.zombie_sources)
        if zombie_sources is None
        else list(zombie_sources)
    )

    queue = deque()
    infection_times = {}
    predecessors = {}
    trace = []
    visited_order = []

    for source in sources:
        if source not in infection_times:
            infection_times[source] = 0
            queue.append(source)

    max_queue_size = len(queue)
    edges_examined = 0
    step_number = 0

    trace.append(TraceStep(
        step_number=step_number,
        current=None,
        event="initialize",
        message=f"Initialized BFS with {len(sources)} zombie sources.",
        queue=list(queue),
        frontier=list(queue),
        details={"infection_times": dict(infection_times)}
    ))

    while queue:
        current = queue.popleft()
        visited_order.append(current)
        step_number += 1

        trace.append(TraceStep(
            step_number=step_number,
            current=current,
            event="dequeue",
            message=f"Processing cell {current}.",
            visited=list(visited_order),
            queue=list(queue),
            frontier=list(queue),
            details={
                "infection_time": infection_times[current]
            }
        ))

        for neighbor in get_neighbors(city, current):
            edges_examined += 1

            if neighbor not in infection_times:
                infection_times[neighbor] = infection_times[current] + 1
                predecessors[neighbor] = current
                queue.append(neighbor)

                max_queue_size = max(max_queue_size, len(queue))
                step_number += 1

                trace.append(TraceStep(
                    step_number=step_number,
                    current=current,
                    event="infect",
                    message=(
                        f"Cell {neighbor} becomes infected at time "
                        f"{infection_times[neighbor]}."
                    ),
                    visited=list(visited_order),
                    queue=list(queue),
                    frontier=list(queue),
                    details={
                        "infected_cell": neighbor,
                        "infection_time": infection_times[neighbor]
                    }
                ))

    elapsed = perf_counter() - start_time

    return AlgorithmResult(
        algorithm_name="BFS Infection",
        success=True,
        visited_order=visited_order,
        trace=trace,
        metrics={
            "runtime": elapsed,
            "visited_nodes": len(visited_order),
            "edges_examined": edges_examined,
            "max_queue_size": max_queue_size,
            "infection_times": infection_times
        },
        message="Infection spread simulation completed."
    )


def run_bfs_traversal(
    city: City,
    start: Cell,
    goal: Cell | None = None
) -> AlgorithmResult:
    """
    Single-source BFS traversal.
    Stops when the goal is reached if a goal is supplied.
    """
    start_time = perf_counter()

    queue = deque([start])
    discovered = {start}
    predecessors = {start: None}

    visited_order = []
    trace = []

    max_queue_size = 1
    edges_examined = 0
    step_number = 0
    success = False

    trace.append(TraceStep(
        step_number=step_number,
        current=None,
        event="initialize",
        message=f"BFS initialized at {start}.",
        queue=list(queue),
        frontier=list(queue)
    ))

    while queue:
        current = queue.popleft()
        visited_order.append(current)
        step_number += 1

        trace.append(TraceStep(
            step_number=step_number,
            current=current,
            event="dequeue",
            message=f"Dequeued {current}.",
            visited=list(visited_order),
            queue=list(queue),
            frontier=list(queue)
        ))

        if goal is not None and current == goal:
            success = True

            trace.append(TraceStep(
                step_number=step_number + 1,
                current=current,
                event="goal_found",
                message=f"Goal {goal} found.",
                visited=list(visited_order),
                queue=list(queue),
                frontier=list(queue)
            ))
            break

        for neighbor in get_neighbors(city, current):
            edges_examined += 1

            if neighbor not in discovered:
                discovered.add(neighbor)
                predecessors[neighbor] = current
                queue.append(neighbor)

                max_queue_size = max(max_queue_size, len(queue))
                step_number += 1

                trace.append(TraceStep(
                    step_number=step_number,
                    current=current,
                    event="enqueue",
                    message=f"Discovered {neighbor}; added it to the queue.",
                    visited=list(visited_order),
                    queue=list(queue),
                    frontier=list(queue),
                    details={"discovered_cell": neighbor}
                ))

    if goal is None:
        success = True
        path = []
    else:
        path = reconstruct_path(predecessors, start, goal)

    elapsed = perf_counter() - start_time

    return AlgorithmResult(
        algorithm_name="BFS",
        success=success,
        path=path,
        visited_order=visited_order,
        trace=trace,
        total_cost=float(len(path) - 1) if path else None,
        metrics={
            "runtime": elapsed,
            "visited_nodes": len(visited_order),
            "edges_examined": edges_examined,
            "max_queue_size": max_queue_size
        },
        message="BFS traversal completed."
    )
