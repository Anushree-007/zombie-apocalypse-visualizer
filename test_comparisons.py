
from core.city import load_city_map

from comparisons.bfs_dfs import run_bfs_dfs_comparison
from comparisons.astar_dijkstra import run_astar_dijkstra_comparison


def test_bfs_dfs_comparison_runs():
    city = load_city_map()

    result = run_bfs_dfs_comparison(city)

    assert result["bfs"].success
    assert result["dfs"].success


def test_bfs_dfs_uses_same_start_and_goal():
    city = load_city_map()

    result = run_bfs_dfs_comparison(city)

    assert result["bfs"].path[0] == city.start
    assert result["dfs"].path[0] == city.start

    assert result["bfs"].path[-1] == city.goal
    assert result["dfs"].path[-1] == city.goal


def test_bfs_dfs_statistics():
    city = load_city_map()

    result = run_bfs_dfs_comparison(city)
    statistics = result["statistics"]

    assert statistics["bfs"]["visited_nodes"] > 0
    assert statistics["dfs"]["visited_nodes"] > 0

    assert statistics["bfs"]["edges_examined"] > 0
    assert statistics["dfs"]["edges_examined"] > 0


def test_astar_dijkstra_comparison_runs():
    city = load_city_map()

    result = run_astar_dijkstra_comparison(city)

    assert result["dijkstra"].success
    assert result["astar"].success


def test_astar_and_dijkstra_have_same_optimal_cost():
    city = load_city_map()

    result = run_astar_dijkstra_comparison(city)

    assert result["statistics"]["path_costs_match"]

    assert abs(
        result["dijkstra"].total_cost - result["astar"].total_cost
    ) < 1e-9


def test_astar_dijkstra_statistics():
    city = load_city_map()

    result = run_astar_dijkstra_comparison(city)
    statistics = result["statistics"]

    assert statistics["dijkstra"]["visited_nodes"] > 0
    assert statistics["astar"]["visited_nodes"] > 0

    assert statistics["dijkstra"]["edges_examined"] > 0
    assert statistics["astar"]["edges_examined"] > 0
