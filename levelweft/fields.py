from dataclasses import asdict, dataclass
from math import cos, exp, tau

from .errors import InputError
from .values import number, record, sequence


@dataclass(frozen=True)
class Ripple:
    x: float
    y: float
    amplitude: float
    frequency: float
    twist: float
    phase: float
    kind = "ripple"

    def at(self, x, y):
        u, v = x - self.x, y - self.y
        radius = (u * u + v * v) ** 0.5
        return self.amplitude * cos(tau * (self.frequency * radius + self.twist * u + self.phase))


@dataclass(frozen=True)
class Ridge:
    x: float
    y: float
    amplitude: float
    spread_x: float
    spread_y: float
    kind = "ridge"

    def at(self, x, y):
        u, v = (x - self.x) / self.spread_x, (y - self.y) / self.spread_y
        return self.amplitude * exp(-0.5 * (u * u + v * v))


@dataclass(frozen=True)
class Slope:
    dx: float
    dy: float
    bias: float
    kind = "slope"

    def at(self, x, y):
        return self.dx * x + self.dy * y + self.bias


@dataclass(frozen=True)
class Wave:
    kx: float
    ky: float
    amplitude: float
    phase: float
    kind = "wave"

    def at(self, x, y):
        return self.amplitude * cos(tau * (self.kx * x + self.ky * y + self.phase))


_CENTER = {"x": (-100, 100), "y": (-100, 100), "amplitude": (-12, 12)}
_DEFINITIONS = {
    "ripple": (Ripple, _CENTER | {"frequency": (0, 15), "twist": (-15, 15), "phase": (-4, 4)}),
    "ridge": (Ridge, _CENTER | {"spread_x": (0.03, 100), "spread_y": (0.03, 100)}),
    "slope": (Slope, {"dx": (-12, 12), "dy": (-12, 12), "bias": (-12, 12)}),
    "wave": (Wave, {"kx": (-15, 15), "ky": (-15, 15), "amplitude": (-12, 12), "phase": (-4, 4)}),
}


def read_sources(value):
    sources = []
    for i, entry in enumerate(sequence(value, "sources", 1, 8)):
        field = f"sources[{i}]"
        kind = entry.get("kind") if isinstance(entry, dict) else None
        if not isinstance(kind, str) or kind not in _DEFINITIONS:
            raise InputError(f"{field}.kind", "请选择涟漪、山脊、斜坡或平面波。")
        factory, parameters = _DEFINITIONS[kind]
        record(entry, field, parameters.keys() | {"kind"})
        sources.append(factory(**{key: number(entry.get(key), f"{field}.{key}", *limit)
                                  for key, limit in parameters.items()}))
    return tuple(sources)


def write_sources(sources):
    return [{"kind": source.kind, **asdict(source)} for source in sources]


def evaluate(sources, x, y):
    return sum(source.at(x, y) for source in sources)
