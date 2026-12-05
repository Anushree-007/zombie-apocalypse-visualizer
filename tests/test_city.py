
from core.city import load_city_map, is_walkable, get_cell_type
from core.graph import (
    get_neighbors,
    get_edge_cost,
    manhattan_distance,
    build_adjacency_list
)


def test_city_loads():
    city = load_city_map()

    assert city.rows == 10
    assert city.cols == 10
    assert city.start == (0, 0)
    assert city.goal == (9, 9)
    assert len(city.zombie_sources) == 2


def test_buildings_are_blocked():
    city = load_city_map()

    assert not is_walkable(city, (1, 1))
    assert is_walkable(city, (0, 1))


def test_cell_types():
    city = load_city_map()

    assert get_cell_type(city, city.start) == "start"
    assert get_cell_type(city, city.goal) == "goal"
    assert get_cell_type(city, city.zombie_sources[0]) == "zombie"


def test_neighbors():
    city = load_city_map()

    neighbors = get_neighbors(city, (0, 0))

    assert (0, 1) in neighbors
    assert (1, 0) in neighbors
    assert (0, -1) not in neighbors
    assert (-1, 0) not in neighbors


def test_edge_cost():
    city = load_city_map()

    assert get_edge_cost(city, (0, 3), (1, 3)) == 3.0
    assert get_edge_cost(city, (0, 0), (0, 1)) == 1.0


def test_manhattan_distance():
    assert manhattan_distance((0, 0), (3, 4)) == 7


def test_adjacency_list():
    city = load_city_map()
    graph = build_adjacency_list(city)

    assert city.start in graph
    assert (1, 1) not in graph
