from dataclasses import dataclass

# 边按上、右、下、左编号。角按顺时针从左上开始。
_EDGE_CORNERS = ((0, 1), (1, 2), (3, 2), (0, 3))
_VERTEX_INSET = 1e-8


@dataclass(frozen=True)
class CellCut:
    state: str
    corner_mask: int | None
    pairs: tuple
    determinant: float | None = None


def cut_cell(values, threshold):
    if None in values:
        return CellCut("masked", None, ())
    high = tuple(value >= threshold for value in values)
    mask = sum(1 << index for index, value in enumerate(high) if value)
    if mask in (0, 15):
        return CellCut("uniform", mask, ())
    sides = tuple(edge for edge, (a, b) in enumerate(_EDGE_CORNERS) if high[a] != high[b])
    if len(sides) == 2:
        return CellCut("crossing", mask, (sides,))
    a, b, c, d = (value - threshold for value in values)
    determinant = a * c - b * d
    pairs = ((0, 1), (2, 3)) if determinant >= 0 else ((0, 3), (1, 2))
    return CellCut("saddle", mask, pairs, determinant)


def edge_key(col, row, index):
    return (("h", col, row), ("v", col + 1, row),
            ("h", col, row + 1), ("v", col, row))[index]


def edge_point(grid, key, threshold):
    axis, col, row = key
    col2, row2 = (col + 1, row) if axis == "h" else (col, row + 1)
    a, b = grid.sample(col, row), grid.sample(col2, row2)
    t = (threshold - a) / (b - a)
    # 精确落在顶点时仍以格边为拓扑身份，并避免零长度片段。
    if t == 0:
        t = _VERTEX_INSET
    elif t == 1:
        t = 1 - _VERTEX_INSET
    x, y = grid.point(col, row)
    x2, y2 = grid.point(col2, row2)
    return x + (x2 - x) * t, y + (y2 - y) * t


def endpoint_reason(grid, key):
    axis, col, row = key
    neighbors = ((col, row - 1), (col, row)) if axis == "h" else ((col - 1, row), (col, row))
    if any(not grid.has_cell(c, r) for c, r in neighbors):
        return "boundary"
    return "window"
