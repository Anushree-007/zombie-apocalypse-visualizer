
from dataclasses import dataclass, field
from typing import Any

Cell = tuple[int, int]


@dataclass
class City:
    name: str
    rows: int
    cols: int
    grid: list[list[str]]
    start: Cell
    goal: Cell
    zombie_sources: list[Cell]
    danger_map: dict[Cell, float] = field(default_factory=dict)


@dataclass
class TraceStep:
    step_number: int
    current: Cell | None
    event: str
    message: str

    visited: list[Cell] = field(default_factory=list)
    frontier: list[Cell] = field(default_factory=list)
    infected: list[Cell] = field(default_factory=list)
    infection_frontier: list[Cell] = field(default_factory=list)

    queue: list[Cell] = field(default_factory=list)
    stack: list[Cell] = field(default_factory=list)

    open_set: list[Cell] = field(default_factory=list)
    closed_set: list[Cell] = field(default_factory=list)

    distances: dict[Cell, float] = field(default_factory=dict)
    g_scores: dict[Cell, float] = field(default_factory=dict)
    h_scores: dict[Cell, float] = field(default_factory=dict)
    f_scores: dict[Cell, float] = field(default_factory=dict)

    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class AlgorithmResult:
    algorithm_name: str
    success: bool

    path: list[Cell] = field(default_factory=list)
    visited_order: list[Cell] = field(default_factory=list)
    trace: list[TraceStep] = field(default_factory=list)

    total_cost: float | None = None
    metrics: dict[str, Any] = field(default_factory=dict)
    message: str = ""
