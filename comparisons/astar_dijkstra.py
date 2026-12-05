
from core.models import City, Cell
from algorithms.dijkstra import run_dijkstra
from algorithms.astar import run_astar


def run_astar_dijkstra_comparison(
    city: City,
    start: Cell | None = None,
    goal: Cell | None = None
) -> dict:
    """
    Run Dijkstra and A* using identical start, goal,
    city layout, and movement costs.
    """
    start = city.start if start is None else start
    goal = city.goal if goal is None else goal

    dijkstra_result = run_dijkstra(city, start, goal)
    astar_result = run_astar(city, start, goal)

    statistics = get_astar_dijkstra_statistics(
        dijkstra_result,
        astar_result
    )

    return {
        "dijkstra": dijkstra_result,
        "astar": astar_result,
        "statistics": statistics,
        "explanation": get_astar_dijkstra_explanation()
    }


def get_astar_dijkstra_statistics(
    dijkstra_result,
    astar_result
) -> dict:
    """
    Collect performance metrics and compare optimal path costs.
    """
    dijkstra_metrics = dijkstra_result.metrics
    astar_metrics = astar_result.metrics

    dijkstra_visited = dijkstra_metrics["visited_nodes"]
    astar_visited = astar_metrics["visited_nodes"]

    if dijkstra_visited > 0:
        explored_node_reduction = (
            (dijkstra_visited - astar_visited)
            / dijkstra_visited
        ) * 100
    else:
        explored_node_reduction = 0.0

    if (
        dijkstra_result.success
        and astar_result.success
        and dijkstra_result.total_cost is not None
        and astar_result.total_cost is not None
    ):
        costs_match = abs(
            dijkstra_result.total_cost - astar_result.total_cost
        ) < 1e-9
    else:
        costs_match = (
            not dijkstra_result.success
            and not astar_result.success
        )

    return {
        "dijkstra": {
            "success": dijkstra_result.success,
            "visited_nodes": dijkstra_visited,
            "edges_examined": dijkstra_metrics["edges_examined"],
            "runtime": dijkstra_metrics["runtime"],
            "max_frontier_size": dijkstra_metrics["max_queue_size"],
            "path_cost": dijkstra_result.total_cost,
            "path_length": len(dijkstra_result.path)
        },
        "astar": {
            "success": astar_result.success,
            "visited_nodes": astar_visited,
            "edges_examined": astar_metrics["edges_examined"],
            "runtime": astar_metrics["runtime"],
            "max_frontier_size": astar_metrics["max_open_size"],
            "path_cost": astar_result.total_cost,
            "path_length": len(astar_result.path)
        },
        "explored_node_reduction_percent": explored_node_reduction,
        "path_costs_match": costs_match,
        "theoretical_complexity": {
            "dijkstra": "O((V + E) log V)",
            "astar": "Worst case: exponential in search depth; depends on heuristic and graph"
        }
    }


def get_astar_dijkstra_explanation() -> dict:
    return {
        "dijkstra": {
            "name": "Dijkstra's Algorithm",
            "strategy": (
                "Expand the unvisited node with the smallest "
                "known path cost."
            ),
            "priority": "g(n)",
            "advantage": (
                "Finds an optimal path with nonnegative edge costs."
            ),
            "limitation": (
                "May explore many nodes that are not close to the goal."
            )
        },
        "astar": {
            "name": "A* Search",
            "strategy": (
                "Expand the node with the smallest estimated "
                "total path cost."
            ),
            "priority": "f(n) = g(n) + h(n)",
            "advantage": (
                "Uses a heuristic to guide exploration toward the goal."
            ),
            "limitation": (
                "Performance depends on the quality of the heuristic."
            )
        },
        "shared": {
            "heuristic": "Manhattan distance",
            "edge_cost": "1 + danger of destination cell",
            "optimality": (
                "With our admissible and consistent heuristic, "
                "A* and Dijkstra should return the same optimal cost."
            )
        }
    }
