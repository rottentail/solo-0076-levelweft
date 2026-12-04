from dataclasses import dataclass

from .fit import Projection
from .geometry import hypot


def intersects(a, b, radius, aperture):
    return (min(a[0], b[0]) - radius <= aperture.right and
            max(a[0], b[0]) + radius >= aperture.left and
            min(a[1], b[1]) - radius <= aperture.bottom and
            max(a[1], b[1]) + radius >= aperture.top)


def clip_length(a, b, aperture):
    x, y = a
    dx, dy = b[0] - x, b[1] - y
    start, stop = 0.0, 1.0
    for p, q in ((-dx, x - aperture.left), (dx, aperture.right - x),
                 (-dy, y - aperture.top), (dy, aperture.bottom - y)):
        if not p:
            if q < 0:
                return 0.0
        elif p < 0:
            start = max(start, q / p)
        else:
            stop = min(stop, q / p)
        if start >= stop:
            return 0.0
    return (stop - start) * hypot(dx, dy)


@dataclass(frozen=True)
class StrokePath:
    points: tuple
    closed: bool


@dataclass(frozen=True)
class StrokeLevel:
    color: str
    width: float
    paths: tuple

    def visible_length(self, aperture):
        return sum(clip_length(a, b, aperture) for path in self.paths
                   for a, b in zip(path.points, path.points[1:]))


@dataclass(frozen=True)
class PrintPlan:
    width: int
    height: int
    paper: str
    projection: Projection
    levels: tuple


def plan_print(recipe, contours):
    projection = Projection.fit(recipe)
    levels = []
    for index, contour in enumerate(contours):
        color, width = recipe.ink.stroke(index)
        paths = []
        for path in contour.paths:
            points = tuple(map(projection.project, path.points))
            if any(intersects(a, b, width / 2, projection.aperture)
                   for a, b in zip(points, points[1:])):
                paths.append(StrokePath(points, path.closed))
        levels.append(StrokeLevel(color, width, tuple(paths)))
    return PrintPlan(recipe.sheet.width, recipe.sheet.height, recipe.ink.paper, projection, tuple(levels))
