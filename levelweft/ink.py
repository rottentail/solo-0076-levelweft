import re
from dataclasses import asdict, dataclass

from .errors import InputError
from .values import integer, number, record, sequence


def color(value, field):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise InputError(field, "颜色应使用 # 加六位十六进制值。")
    return value.lower()


def rgb(hex_color):
    return tuple(bytes.fromhex(hex_color[1:]))


def read_thresholds(value):
    levels = tuple(number(val, f"thresholds[{index}]", -2000, 2000)
                   for index, val in enumerate(sequence(value, "thresholds", 1, 18)))
    if any(a >= b for a, b in zip(levels, levels[1:])):
        raise InputError("thresholds", "等值级必须严格从小到大排列。")
    return levels


@dataclass(frozen=True)
class Ink:
    paper: str
    light: str
    dark: str
    width: float
    accent_every: int

    @classmethod
    def read(cls, item):
        record(item, "ink", {"paper", "light", "dark", "width", "accent_every"})
        return cls(color(item.get("paper"), "ink.paper"),
                   color(item.get("light"), "ink.light"),
                   color(item.get("dark"), "ink.dark"),
                   number(item.get("width"), "ink.width", 0.5, 4),
                   integer(item.get("accent_every"), "ink.accent_every", 1, 18))

    def stroke(self, index):
        if index % self.accent_every == 0:
            return self.dark, self.width * 1.6
        return self.light, self.width

    def values(self):
        return asdict(self)
