from dataclasses import dataclass

from .errors import InputError
from .geometry import Rect
from .values import integer, number, sequence


def read_rect(value, field):
    bounds = Rect(*(number(v, f"{field}[{i}]", -100, 100)
                    for i, v in enumerate(sequence(value, field, 4, 4))))
    if bounds.width < 0.1 or bounds.height < 0.1:
        raise InputError(field, "右、下边必须在左、上边之后，宽高至少 0.1。")
    return bounds


def read_view(value, field, bounds):
    view = read_rect(value, field)
    if not (bounds.contains(view.left, view.top) and bounds.contains(view.right, view.bottom)):
        raise InputError(field, "取景必须落在采样范围内。")
    if view.width < bounds.width / 30 or view.height < bounds.height / 30:
        raise InputError(field, "取景宽高须分别达到全幅的三十分之一。")
    return view


@dataclass(frozen=True)
class GridShape:
    columns: int
    rows: int

    @classmethod
    def read(cls, value):
        columns, rows = sequence(value, "grid", 2, 2)
        return cls(integer(columns, "grid[0]", 2, 150), integer(rows, "grid[1]", 2, 150))

    def values(self):
        return [self.columns, self.rows]


@dataclass(frozen=True)
class Sheet:
    width: int
    height: int
    margin: int

    @classmethod
    def read(cls, value):
        w, h, margin = sequence(value, "sheet", 3, 3)
        width = integer(w, "sheet[0]", 128, 1440)
        height = integer(h, "sheet[1]", 128, 1440)
        inset = integer(margin, "sheet[2]", 0, 96)
        if min(width, height) - inset * 2 < 64:
            raise InputError("sheet[2]", "边距以内至少需要 64 像素。")
        return cls(width, height, inset)

    def values(self):
        return [self.width, self.height, self.margin]
