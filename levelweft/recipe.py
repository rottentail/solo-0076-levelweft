import hashlib
import json
from dataclasses import dataclass

from .fields import read_sources, write_sources
from .framing import GridShape, Sheet, read_rect, read_view
from .geometry import Rect
from .ink import Ink, read_thresholds
from .values import caption, integer, record
from .windows import read_windows, write_windows


@dataclass(frozen=True)
class Recipe:
    title: str
    bounds: Rect
    grid: GridShape
    sources: tuple
    windows: tuple
    thresholds: tuple
    view: Rect | None
    sheet: Sheet
    ink: Ink

    @classmethod
    def read(cls, data):
        record(data, "recipe", {"version", "title", "bounds", "grid", "sources", "windows",
                                "thresholds", "view", "sheet", "ink"})
        integer(data.get("version"), "version", 1, 1)
        bounds = read_rect(data.get("bounds"), "bounds")
        view = data.get("view")
        return cls(caption(data.get("title")), bounds, GridShape.read(data.get("grid")),
                   read_sources(data.get("sources")), read_windows(data.get("windows", [])),
                   read_thresholds(data.get("thresholds")),
                   read_view(view, "view", bounds) if view is not None else None,
                   Sheet.read(data.get("sheet")), Ink.read(data.get("ink")))

    def values(self):
        return {"version": 1, "title": self.title, "bounds": self.bounds.values(),
                "grid": self.grid.values(), "sources": write_sources(self.sources),
                "windows": write_windows(self.windows), "thresholds": list(self.thresholds),
                "view": self.view.values() if self.view is not None else None,
                "sheet": self.sheet.values(), "ink": self.ink.values()}

    def proof_id(self):
        data = json.dumps(self.values(), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(data.encode()).hexdigest()
