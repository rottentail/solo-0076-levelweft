from .examples import index, load_example
from .probe import probe_recipe
from .proof import prepare
from .recipe import Recipe
from .values import record


PREFIX = "/levelweft/api"


def get_json(path):
    if path == f"{PREFIX}/examples":
        return index()
    if path.startswith(f"{PREFIX}/examples/"):
        return load_example(path.removeprefix(f"{PREFIX}/examples/"))
    return None


def post(path, data):
    if path == f"{PREFIX}/probe":
        request = record(data, "request", {"recipe", "probe"})
        return "application/json", probe_recipe(Recipe.read(request.get("recipe")), request.get("probe")), {}
    actions = {f"{PREFIX}/proof", f"{PREFIX}/print.svg", f"{PREFIX}/print.png", f"{PREFIX}/recipe"}
    if path not in actions:
        return None
    if path == f"{PREFIX}/recipe":
        recipe = Recipe.read(data)
        return "application/json", recipe.values(), {"X-Levelweft-Proof": recipe.proof_id()}
    proof = prepare(data)
    headers = {"X-Levelweft-Proof": proof.proof_id}
    if path.endswith("/proof"):
        return "application/json", {**proof.report(), "svg": proof.svg()}, headers
    if path.endswith(".svg"):
        return "image/svg+xml", proof.svg().encode(), headers
    return "image/png", proof.png(), headers
