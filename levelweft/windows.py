from dataclasses import asdict, dataclass

from .values import number, record, sequence


@dataclass(frozen=True)
class Window:
    x: float
    y: float
    radius: float

    def excludes(self, x, y):
        return (x - self.x) ** 2 + (y - self.y) ** 2 <= self.radius ** 2


def read_windows(value):
    windows = []
    for i, item in enumerate(sequence(value, "windows", 0, 6)):
        field = f"windows[{i}]"
        record(item, field, {"x", "y", "radius"})
        windows.append(Window(number(item.get("x"), f"{field}.x", -100, 100),
                              number(item.get("y"), f"{field}.y", -100, 100),
                              number(item.get("radius"), f"{field}.radius", 0.01, 200)))
    return tuple(windows)


def write_windows(windows):
    return [asdict(window) for window in windows]
