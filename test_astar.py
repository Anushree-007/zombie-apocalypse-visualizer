
from core.city import load_city_map
from algorithms.astar import run_astar


def test_astar_finds_goal():
    city = load_city_map()

    result = run_astar(city, city.start, city.goal)

    assert result.success
    assert result.path[0] == city.start
    assert result.path[-1] == city.goal


def test_astar_returns_cost():
    city = load_city_map()

    result = run_astar(city, city.start, city.goal)

    assert result.success
    assert result.total_cost is not None
    assert result.total_cost >= 0


def test_astar_trace_exists():
    city = load_city_map()

    result = run_astar(city, city.start, city.goal)

    assert len(result.trace) > 0


def test_astar_has_score_updates():
    city = load_city_map()

    result = run_astar(city, city.start, city.goal)

    events = {step.event for step in result.trace}

    assert "update_scores" in events
    assert "select_current" in events


def test_astar_matches_dijkstra():
    from algorithms.dijkstra import run_dijkstra

    city = load_city_map()

    dijkstra_result = run_dijkstra(
        city, city.start, city.goal
    )

    astar_result = run_astar(
        city, city.start, city.goal
    )

    assert dijkstra_result.success
    assert astar_result.success

    assert abs(
        dijkstra_result.total_cost - astar_result.total_cost
    ) < 1e-9
