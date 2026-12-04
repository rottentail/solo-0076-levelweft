import json

from .errors import InputError


MAX_BODY = 32 * 1024


def no_duplicates(items):
    result = {}
    for field, value in items:
        if field in result:
            raise InputError(field, "同一对象内的字段不能重复。")
        result[field] = value
    return result


def invalid_constant(value):
    raise InputError("body", f"JSON 不允许 {value}。")


def load_document(raw):
    if len(raw) > MAX_BODY:
        raise InputError("body", "配方请求须小于或等于 32 KiB。")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates, parse_constant=invalid_constant)
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError, OverflowError) as exc:
        raise InputError("body", "需要一份有效的 UTF-8 JSON。") from exc
    except InputError:
        raise
    except ValueError as exc:
        raise InputError("body", "JSON 数值超出可读取范围。") from exc


def encode_document(payload):
    return json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")
