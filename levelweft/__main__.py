import argparse
import json
import sys
from pathlib import Path

from .errors import InputError
from .examples import index, load_example
from .probe import probe_recipe
from .proof import prepare
from .recipe import Recipe
from .server import serve
from .wire import MAX_BODY, load_document


def add_input(command):
    source = command.add_mutually_exclusive_group(required=True)
    source.add_argument("--example", help="使用内置版样")
    source.add_argument("--recipe", type=Path, help="读取 UTF-8 配方")


def parser():
    root = argparse.ArgumentParser(description="等纹浏览器工作台与批次成像入口")
    commands = root.add_subparsers(dest="command", required=True)
    server = commands.add_parser("serve", help="启动工作台")
    server.add_argument("--host", default="127.0.0.1")
    server.add_argument("--port", default=8776, type=int)
    commands.add_parser("examples", help="列出内置版样")
    report = commands.add_parser("report", help="取得图版统计")
    add_input(report)
    render = commands.add_parser("render", help="写矢量或位图印版")
    add_input(render)
    render.add_argument("--format", choices=("svg", "png"), required=True)
    render.add_argument("--output", type=Path)
    probe = commands.add_parser("probe", help="检查一处坐标所在的单元格")
    add_input(probe)
    probe.add_argument("--point", nargs=2, type=float, required=True)
    probe.add_argument("--index", type=int, required=True)
    normalize = commands.add_parser("recipe", help="输出规范化配方")
    add_input(normalize)
    return root


def read_recipe(args):
    if args.example:
        return load_example(args.example)
    with args.recipe.open("rb") as source:
        return load_document(source.read(MAX_BODY + 1))


def json_out(data):
    print(json.dumps(data, ensure_ascii=False, allow_nan=False))


def main():
    args = parser().parse_args()
    try:
        if args.command == "serve":
            serve(args.host, args.port)
        elif args.command == "examples":
            json_out(index())
        else:
            data = read_recipe(args)
            if args.command == "recipe":
                json_out(Recipe.read(data).values())
            elif args.command == "probe":
                recipe = Recipe.read(data)
                json_out(probe_recipe(recipe, {"point": args.point, "threshold_index": args.index}))
            else:
                proof = prepare(data)
                if args.command == "report":
                    json_out(proof.report())
                else:
                    payload = proof.svg().encode() if args.format == "svg" else proof.png()
                    if args.output:
                        args.output.write_bytes(payload)
                    else:
                        sys.stdout.buffer.write(payload)
    except (InputError, OSError) as exc:
        print(f"{exc.field}: {exc.message}" if isinstance(exc, InputError) else str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
