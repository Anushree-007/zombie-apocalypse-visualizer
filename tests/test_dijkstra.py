
from core.city import load_city_map
from algorithms.dijkstra import run_dijkstra


def test_dijkstra_finds_goal():
    city = load_city_map()

    result = run_dijkstra(city, city.start, city.goal)

    assert result.success
    assert result.path[0] == city.start
    assert result.path[-1] == city.goal


def test_dijkstra_returns_cost():
    city = load_city_map()

    result = run_dijkstra(city, city.start, city.goal)

    assert result.success
    assert result.total_cost is not None
    assert result.total_cost >= 0


def test_dijkstra_trace_exists():
    city = load_city_map()

    result = run_dijkstra(city, city.start, city.goal)

    assert len(result.trace) > 0


def test_dijkstra_has_relaxation_events():
    city = load_city_map()

    result = run_dijkstra(city, city.start, city.goal)

    events = {step.event for step in result.trace}

    assert "relax" in events
    assert "extract_min" in events
