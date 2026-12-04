from dataclasses import dataclass

from .contours import trace_grid
from .grid import sample_recipe
from .raster import draw_png
from .recipe import Recipe
from .strokes import plan_print
from .svg import draw_svg


@dataclass(frozen=True)
class Proof:
    recipe: Recipe
    proof_id: str
    grid: object
    contours: tuple
    plan: object

    def report(self):
        metrics = []
        for contour, ink in zip(self.contours, self.plan.levels):
            metrics.append({**contour.metrics(), "paper_length_px": ink.visible_length(self.plan.projection.aperture),
                            "color": ink.color, "width": ink.width})
        return {"proof_id": self.proof_id, "recipe": self.recipe.values(), "grid": self.grid.summary(),
                "projection": self.plan.projection.values(), "levels": metrics}

    def svg(self):
        return draw_svg(self.plan, self.recipe.title, self.proof_id)

    def png(self):
        return draw_png(self.plan, self.proof_id)


def prepare(data):
    recipe = Recipe.read(data)
    grid = sample_recipe(recipe)
    contours = trace_grid(grid, recipe.thresholds)
    return Proof(recipe, recipe.proof_id(), grid, contours, plan_print(recipe, contours))
