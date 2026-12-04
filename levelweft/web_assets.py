from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1] / "web"
_TYPES = {".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8"}
_FILES = {f"/levelweft/web/{file.name}": (file, _TYPES[file.suffix])
          for file in _ROOT.iterdir() if file.suffix in _TYPES and file.is_file()}
_FILES["/"] = (_ROOT / "index.html", "text/html; charset=utf-8")


def asset(path):
    entry = _FILES.get(path)
    if entry is None:
        return None
    file, kind = entry
    return kind, file.read_bytes()
