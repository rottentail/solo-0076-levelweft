from dataclasses import dataclass

from .geometry import Rect


@dataclass(frozen=True)
class Projection:
    view: Rect
    aperture: Rect
    scale: float

    @classmethod
    def fit(cls, recipe):
        view = recipe.view or recipe.bounds
        width, height, margin = recipe.sheet.values()
        scale = min((width - margin * 2) / view.width, (height - margin * 2) / view.height)
        w, h = view.width * scale, view.height * scale
        x, y = (width - w) / 2, (height - h) / 2
        return cls(view, Rect(x, y, x + w, y + h), scale)

    def project(self, point):
        x, y = point
        return (self.aperture.left + (x - self.view.left) * self.scale,
                self.aperture.top + (y - self.view.top) * self.scale)

    def values(self):
        return {"view": self.view.values(), "aperture": self.aperture.values(), "scale": self.scale}
