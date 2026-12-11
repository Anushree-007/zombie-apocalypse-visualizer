from core.city import load_city_map
from algorithms.bfs import run_bfs_infection, run_bfs_traversal
from algorithms.dfs import run_dfs
from algorithms.dijkstra import run_dijkstra
from algorithms.astar import run_astar


def test_bfs_infection_populates_red_trace_fields():
    city = load_city_map()
    result = run_bfs_infection(city)

    assert result.success
    assert len(result.trace[-1].infected) > len(city.zombie_sources)


def test_all_algorithms_spread_zombie_outbreak():
    city = load_city_map()

    for runner in (run_bfs_traversal, run_dfs, run_dijkstra, run_astar):
        result = runner(city, city.start, city.goal)
        assert result.success
        assert result.metrics["path_steps"] == len(result.path) - 1
        assert result.metrics["cells_explored"] == len(result.visited_order)

        # Outbreak spreads beyond initial zombie sources in every algorithm.
        final_infected = set(result.trace[-1].infected)
        assert len(final_infected) > len(city.zombie_sources)
        for source in city.zombie_sources:
            assert source in final_infected

        # Final path must never step through any cell infected at completion.
        for cell in result.path:
            assert cell not in final_infected


def test_fast_outbreak_can_block_route_dynamically():
    city = load_city_map()
    # With a very fast spread interval (every 5 expansions), outbreak engulfs corridors.
    bfs_result = run_bfs_traversal(
        city, city.start, city.goal, outbreak_spread=True, spread_interval=5
    )
    assert not bfs_result.success
    assert bfs_result.path == []
    assert len(bfs_result.trace[-1].infected) > len(city.zombie_sources)
