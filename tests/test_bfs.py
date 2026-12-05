
from core.city import load_city_map
from algorithms.bfs import run_bfs_infection, run_bfs_traversal


def test_bfs_infection():
    city = load_city_map()
    result = run_bfs_infection(city)

    assert result.success
    assert len(result.metrics["infection_times"]) > 0

    for source in city.zombie_sources:
        assert result.metrics["infection_times"][source] == 0


def test_bfs_traversal():
    city = load_city_map()

    result = run_bfs_traversal(
        city,
        city.start,
        city.goal
    )

    assert result.success
    assert result.path[0] == city.start
    assert result.path[-1] == city.goal


def test_bfs_path_is_valid():
    city = load_city_map()
    result = run_bfs_traversal(city, city.start, city.goal)

    assert result.success

    for cell in result.path:
        r, c = cell
        assert city.grid[r][c] != "#"


def test_bfs_trace_exists():
    city = load_city_map()
    result = run_bfs_traversal(city, city.start, city.goal)

    assert len(result.trace) > 0
