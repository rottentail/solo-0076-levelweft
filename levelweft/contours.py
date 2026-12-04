from dataclasses import dataclass

from .cell import cut_cell, edge_key
from .errors import InputError
from .paths import assemble

_SEGMENT_LIMIT = 28000


@dataclass(frozen=True)
class Contour:
    threshold: float
    paths: tuple
    saddles: int

    def metrics(self):
        return {"value": self.threshold, "closed": sum(p.closed for p in self.paths),
                "open": sum(not p.closed for p in self.paths),
                "window_ends": sum(p.ends.count("window") for p in self.paths),
                "boundary_ends": sum(p.ends.count("boundary") for p in self.paths),
                "saddles": self.saddles, "length": sum(path.length for path in self.paths),
                "segments": sum(len(path.keys) - 1 for path in self.paths)}


def trace_grid(grid, thresholds):
    batches = [[] for _ in thresholds]
    saddle_counts = [0] * len(thresholds)
    segment_count = 0
    for row in range(grid.shape.rows - 1):
        for col in range(grid.shape.columns - 1):
            values = grid.cell(col, row)
            if None in values:
                continue
            low, high = min(values), max(values)
            for i, threshold in enumerate(thresholds):
                if threshold <= low or threshold > high:
                    continue
                cut = cut_cell(values, threshold)
                saddle_counts[i] += cut.state == "saddle"
                for a, b in cut.pairs:
                    batches[i].append((edge_key(col, row, a), edge_key(col, row, b)))
                    segment_count += 1
                if segment_count > _SEGMENT_LIMIT:
                    raise InputError("grid", "等值片段超过 28000 条，请降低采样密度或减少等值级。")
    return tuple(Contour(value, assemble(grid, value, batch), saddles)
                 for value, batch, saddles in zip(thresholds, batches, saddle_counts))
