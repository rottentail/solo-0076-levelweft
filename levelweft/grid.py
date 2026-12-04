from bisect import bisect_right
from dataclasses import dataclass

from .fields import evaluate
from .framing import GridShape
from .geometry import Rect


@dataclass(frozen=True)
class Grid:
    bounds: Rect
    shape: GridShape
    values: tuple

    @property
    def x_step(self):
        return self.bounds.width / (self.shape.columns - 1)

    @property
    def y_step(self):
        return self.bounds.height / (self.shape.rows - 1)

    def point(self, col, row):
        x = self.bounds.right if col == self.shape.columns - 1 else self.bounds.left + col * self.x_step
        y = self.bounds.bottom if row == self.shape.rows - 1 else self.bounds.top + row * self.y_step
        return x, y

    def sample(self, col, row):
        return self.values[row][col]

    def cell(self, col, row):
        upper, lower = self.values[row:row + 2]
        return upper[col], upper[col + 1], lower[col + 1], lower[col]

    def has_cell(self, col, row):
        return 0 <= col < self.shape.columns - 1 and 0 <= row < self.shape.rows - 1

    def locate(self, x, y):
        # Search the represented interior grid lines so an exact hit selects the next cell.
        col = bisect_right(range(1, self.shape.columns - 1), x, key=lambda index: self.point(index, 0)[0])
        row = bisect_right(range(1, self.shape.rows - 1), y, key=lambda index: self.point(0, index)[1])
        return col, row

    def summary(self):
        samples = [sample for row in self.values for sample in row if sample is not None]
        return {"min": min(samples, default=None), "max": max(samples, default=None),
                "included": len(samples), "excluded": self.shape.columns * self.shape.rows - len(samples)}


def sample_recipe(recipe):
    grid = Grid(recipe.bounds, recipe.grid, ())
    values = []
    for row in range(recipe.grid.rows):
        samples = []
        for col in range(recipe.grid.columns):
            x, y = grid.point(col, row)
            masked = any(window.excludes(x, y) for window in recipe.windows)
            samples.append(None if masked else evaluate(recipe.sources, x, y))
        values.append(tuple(samples))
    return Grid(recipe.bounds, recipe.grid, tuple(values))
