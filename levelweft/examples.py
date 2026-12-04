import json
from pathlib import Path

from .errors import InputError

_EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
CATALOG = {"undertow": ("叠潮", "同心涟漪叠加异向坡度"),
           "crosswind": ("风脊", "交叉平面波与成对高斯脊"),
           "cutglass": ("穿窗", "圆形留白切开两片密集线群")}


def index():
    return [{"id": key, "title": name, "description": description}
            for key, (name, description) in CATALOG.items()]


def load_example(key):
    if key not in CATALOG:
        raise InputError("example", "没有这张版样。")
    return json.loads((_EXAMPLES / f"{key}.json").read_text(encoding="utf-8"))
