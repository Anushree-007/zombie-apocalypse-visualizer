
import heapq
from itertools import count
from time import perf_counter

from core.models import City, Cell, TraceStep, AlgorithmResult
from core.graph import get_neighbors, get_edge_cost
from core.pathfinding import reconstruct_path


def run_dijkstra(
    city: City,
    start: Cell,
    goal: Cell
) -> AlgorithmResult:
    """
    Dijkstra's shortest-path algorithm using a min-priority queue.
    """
    start_time = perf_counter()

    distances = {start: 0.0}
    predecessors = {start: None}

    priority_queue = []
    counter = count()

    heapq.heappush(priority_queue, (0.0, next(counter), start))

    finalized = set()
    visited_order = []
    trace = []

    edges_examined = 0
    successful_relaxations = 0
    max_queue_size = 1
    step_number = 0

    trace.append(TraceStep(
        step_number=step_number,
        current=None,
        event="initialize",
        message=f"Dijkstra initialized at {start}.",
        frontier=[start],
        distances=dict(distances),
        details={"priority_queue": [(start, 0.0)]}
    ))

    while priority_queue:
        current_distance, _, current = heapq.heappop(priority_queue)

        # Ignore outdated priority-queue entries.
        if current in finalized:
            continue

        if current_distance > distances.get(current, float("inf")):
            continue

        finalized.add(current)
        visited_order.append(current)
        step_number += 1

        trace.append(TraceStep(
            step_number=step_number,
            current=current,
            event="extract_min",
            message=(
                f"Selected {current} with distance "
                f"{current_distance:.2f}."
            ),
            visited=list(visited_order),
            frontier=[
                item[2] for item in sorted(priority_queue)
            ],
            closed_set=list(finalized),
            distances=dict(distances),
            details={
                "selected_distance": current_distance,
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

            if neighbor in finalized:
                continue

            edge_cost = get_edge_cost(city, current, neighbor)
            candidate_distance = current_distance + edge_cost

            old_distance = distances.get(neighbor, float("inf"))

            if candidate_distance < old_distance:
                distances[neighbor] = candidate_distance
                predecessors[neighbor] = current

                heapq.heappush(
                    priority_queue,
                    (candidate_distance, next(counter), neighbor)
                )

                successful_relaxations += 1
                max_queue_size = max(max_queue_size, len(priority_queue))

                step_number += 1

                trace.append(TraceStep(
                    step_number=step_number,
                    current=current,
                    event="relax",
                    message=(
                        f"Updated {neighbor}: "
                        f"{old_distance if old_distance != float('inf') else '∞'} "
                        f"→ {candidate_distance:.2f}."
                    ),
                    visited=list(visited_order),
                    frontier=[
                        item[2] for item in sorted(priority_queue)
                    ],
                    closed_set=list(finalized),
                    distances=dict(distances),
                    details={
                        "neighbor": neighbor,
                        "old_distance": old_distance,
                        "new_distance": candidate_distance,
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
        algorithm_name="Dijkstra",
        success=success,
        path=path,
        visited_order=visited_order,
        trace=trace,
        total_cost=distances.get(goal) if success else None,
        metrics={
            "runtime": elapsed,
            "visited_nodes": len(visited_order),
            "edges_examined": edges_examined,
            "successful_relaxations": successful_relaxations,
            "max_queue_size": max_queue_size,
            "finalized_nodes": len(finalized)
        },
        message=(
            "Shortest path found."
            if success
            else "No path exists between the start and goal."
        )
    )
