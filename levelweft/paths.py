from dataclasses import dataclass

from .cell import edge_point, endpoint_reason
from .geometry import line_length


@dataclass(frozen=True)
class Trace:
    keys: tuple
    points: tuple
    closed: bool
    ends: tuple

    @property
    def length(self):
        return line_length(self.points)


def follow(adjacency, start, used):
    keys = [start]
    current = start
    while True:
        choices = [n for n in sorted(adjacency[current]) if (current, n) not in used]
        if not choices:
            return tuple(keys), False
        neighbor = choices[0]
        used.add((current, neighbor))
        used.add((neighbor, current))
        keys.append(neighbor)
        if neighbor == start:
            return tuple(keys), True
        current = neighbor


def assemble(grid, threshold, segments):
    adjacency = {}
    for a, b in segments:
        adjacency.setdefault(a, set()).add(b)
        adjacency.setdefault(b, set()).add(a)
    endpoints = sorted(key for key in adjacency if len(adjacency[key]) == 1)
    loops = sorted(key for key in adjacency if len(adjacency[key]) == 2)
    used = set()
    traces = []
    for key in endpoints + loops:
        if all((key, neighbor) in used for neighbor in adjacency[key]):
            continue
        keys, closed = follow(adjacency, key, used)
        points = tuple(edge_point(grid, entry, threshold) for entry in keys)
        reasons = () if closed else tuple(endpoint_reason(grid, end) for end in (keys[0], keys[-1]))
        traces.append(Trace(keys, points, closed, reasons))
    return tuple(traces)
