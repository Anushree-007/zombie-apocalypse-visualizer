
from core.models import City, Cell
from algorithms.bfs import run_bfs_traversal
from algorithms.dfs import run_dfs


def run_bfs_dfs_comparison(
    city: City,
    start: Cell | None = None,
    goal: Cell | None = None
) -> dict:
    """
    Run BFS and DFS on identical city conditions.

    If start or goal is omitted, use the city's default positions.
    """
    start = city.start if start is None else start
    goal = city.goal if goal is None else goal

    bfs_result = run_bfs_traversal(city, start, goal)
    dfs_result = run_dfs(city, start, goal)

    statistics = get_bfs_dfs_statistics(
        bfs_result,
        dfs_result
    )

    return {
        "bfs": bfs_result,
        "dfs": dfs_result,
        "statistics": statistics,
        "explanation": get_bfs_dfs_explanation()
    }


def get_bfs_dfs_statistics(
    bfs_result,
    dfs_result
) -> dict:
    """
    Collect comparable performance metrics from BFS and DFS.
    """
    bfs_metrics = bfs_result.metrics
    dfs_metrics = dfs_result.metrics

    bfs_visited = bfs_metrics["visited_nodes"]
    dfs_visited = dfs_metrics["visited_nodes"]

    return {
        "bfs": {
            "success": bfs_result.success,
            "visited_nodes": bfs_visited,
            "edges_examined": bfs_metrics["edges_examined"],
            "runtime": bfs_metrics["runtime"],
            "max_frontier_size": bfs_metrics["max_queue_size"],
            "path_length": len(bfs_result.path)
        },
        "dfs": {
            "success": dfs_result.success,
            "visited_nodes": dfs_visited,
            "edges_examined": dfs_metrics["edges_examined"],
            "runtime": dfs_metrics["runtime"],
            "max_frontier_size": dfs_metrics["max_stack_size"],
            "path_length": len(dfs_result.path)
        },
        "visited_node_difference": abs(bfs_visited - dfs_visited),
        "same_start_and_goal": True,
        "theoretical_complexity": {
            "bfs": "O(V + E)",
            "dfs": "O(V + E)"
        }
    }


def get_bfs_dfs_explanation() -> dict:
    return {
        "bfs": {
            "name": "Breadth-First Search",
            "strategy": "Explore level by level.",
            "data_structure": "FIFO Queue",
            "advantage": (
                "Finds a shortest path in an unweighted graph."
            ),
            "limitation": (
                "May store many frontier nodes in memory."
            )
        },
        "dfs": {
            "name": "Depth-First Search",
            "strategy": "Explore one branch deeply before backtracking.",
            "data_structure": "LIFO Stack",
            "advantage": (
                "Can explore deep paths without maintaining "
                "a broad frontier."
            ),
            "limitation": (
                "Does not guarantee a shortest path."
            )
        },
        "shared": {
            "time_complexity": "O(V + E)",
            "space_complexity": "O(V)",
            "fairness": (
                "Both algorithms use the same city, start, goal, "
                "and neighbor ordering."
            )
        }
    }
