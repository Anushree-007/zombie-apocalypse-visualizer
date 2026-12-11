
from core.city import load_city_map
from algorithms.dfs import run_dfs


def test_dfs_finds_goal():
    city = load_city_map()

    result = run_dfs(city, city.start, city.goal)

    assert result.success
    assert result.path[0] == city.start
    assert result.path[-1] == city.goal


def test_dfs_path_is_valid():
    city = load_city_map()
    result = run_dfs(city, city.start, city.goal)

    assert result.success

    for cell in result.path:
        r, c = cell
        assert city.grid[r][c] != "#"


def test_dfs_trace_exists():
    city = load_city_map()
    result = run_dfs(city, city.start, city.goal)

    assert len(result.trace) > 0


def test_dfs_has_stack_events():
    city = load_city_map()
    result = run_dfs(city, city.start, city.goal)

    events = {step.event for step in result.trace}

    assert "push" in events
    assert "pop" in events
