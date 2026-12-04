from .cell import cut_cell
from .errors import InputError
from .fields import evaluate
from .grid import sample_recipe
from .values import integer, number, record, sequence


def probe_recipe(recipe, data):
    record(data, "probe", {"point", "threshold_index"})
    point = sequence(data.get("point"), "point", 2, 2)
    x, y = (number(value, f"point[{i}]", -100, 100) for i, value in enumerate(point))
    level = integer(data.get("threshold_index"), "threshold_index", 0, len(recipe.thresholds) - 1)
    view = recipe.view or recipe.bounds
    if not view.contains(x, y):
        raise InputError("point", "这个点位于当前取景外。")
    grid = sample_recipe(recipe)
    col, row = grid.locate(x, y)
    values = grid.cell(col, row)
    threshold = recipe.thresholds[level]
    cut = cut_cell(values, threshold)
    estimate = None
    if cut.state != "masked":
        left, top = grid.point(col, row)
        right, bottom = grid.point(col + 1, row + 1)
        u, v = (x - left) / (right - left), (y - top) / (bottom - top)
        a, b, c, d = values
        estimate = (1 - v) * (a * (1 - u) + b * u) + v * (d * (1 - u) + c * u)
    return {"proof_id": recipe.proof_id(), "point": [x, y], "cell": [col, row],
            "analytic": evaluate(recipe.sources, x, y), "interpolated": estimate,
            "corners": values, "threshold": threshold, "state": cut.state,
            "corner_mask": cut.corner_mask, "pairs": cut.pairs, "determinant": cut.determinant}
