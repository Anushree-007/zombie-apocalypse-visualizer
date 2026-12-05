
from time import perf_counter

from core.models import City, Cell, TraceStep, AlgorithmResult
from core.graph import get_neighbors
from core.pathfinding import reconstruct_path


def run_dfs(
    city: City,
    start: Cell,
    goal: Cell | None = None
) -> AlgorithmResult:
    """
    Iterative Depth-First Search using a LIFO stack.
    """
    start_time = perf_counter()

    stack = [start]
    discovered = {start}
    predecessors = {start: None}

    visited_order = []
    trace = []

    max_stack_size = 1
    edges_examined = 0
    step_number = 0
    success = False

    trace.append(TraceStep(
        step_number=step_number,
        current=None,
        event="initialize",
        message=f"DFS initialized at {start}.",
        stack=list(stack),
        frontier=list(stack)
    ))

    while stack:
        current = stack.pop()
        visited_order.append(current)
        step_number += 1

        trace.append(TraceStep(
            step_number=step_number,
            current=current,
            event="pop",
            message=f"Popped {current} from the stack.",
            visited=list(visited_order),
            stack=list(stack),
            frontier=list(stack)
        ))

        if goal is not None and current == goal:
            success = True

            trace.append(TraceStep(
                step_number=step_number + 1,
                current=current,
                event="goal_found",
                message=f"Goal {goal} found.",
                visited=list(visited_order),
                stack=list(stack),
                frontier=list(stack)
            ))
            break

        neighbors = get_neighbors(city, current)
        new_neighbors = []

        for neighbor in neighbors:
            edges_examined += 1

            if neighbor not in discovered:
                discovered.add(neighbor)
                predecessors[neighbor] = current
                new_neighbors.append(neighbor)

        # Reverse insertion preserves the shared neighbor order
        # when the LIFO stack is popped.
        for neighbor in reversed(new_neighbors):
            stack.append(neighbor)
            step_number += 1

            trace.append(TraceStep(
                step_number=step_number,
                current=current,
                event="push",
                message=f"Pushed {neighbor} onto the stack.",
                visited=list(visited_order),
                stack=list(stack),
                frontier=list(stack),
                details={"discovered_cell": neighbor}
            ))

        max_stack_size = max(max_stack_size, len(stack))

        if not new_neighbors and stack:
            step_number += 1

            trace.append(TraceStep(
                step_number=step_number,
                current=current,
                event="backtrack",
                message=f"No new neighbors at {current}; backtracking.",
                visited=list(visited_order),
                stack=list(stack),
                frontier=list(stack)
            ))

    if goal is None:
        success = True
        path = []
    else:
        path = reconstruct_path(predecessors, start, goal)

    elapsed = perf_counter() - start_time

    return AlgorithmResult(
        algorithm_name="DFS",
        success=success,
        path=path,
        visited_order=visited_order,
        trace=trace,
        total_cost=float(len(path) - 1) if path else None,
        metrics={
            "runtime": elapsed,
            "visited_nodes": len(visited_order),
            "edges_examined": edges_examined,
            "max_stack_size": max_stack_size
        },
        message="DFS traversal completed."
    )
