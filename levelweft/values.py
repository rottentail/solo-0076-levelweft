import math

from .errors import InputError


def record(value, field, keys):
    if not isinstance(value, dict):
        raise InputError(field, "应为对象。")
    extra = value.keys() - keys
    if extra:
        raise InputError(f"{field}.{sorted(extra)[0]}", "不识别这个字段。")
    return value


def number(value, field, lower, upper):
    if type(value) not in (int, float) or not lower <= value <= upper:
        raise InputError(field, f"请输入 {lower:g} 至 {upper:g} 之间的有限数值。")
    value = float(value)
    return value if value else 0.0


def integer(value, field, lower, upper):
    if type(value) is not int or not lower <= value <= upper:
        raise InputError(field, f"请输入 {lower} 至 {upper} 之间的整数。")
    return value


def sequence(value, field, minimum, maximum):
    if not isinstance(value, list) or not minimum <= len(value) <= maximum:
        raise InputError(field, f"需要 {minimum} 至 {maximum} 项。")
    return value


def caption(value):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 48:
        raise InputError("title", "题名应有 1 至 48 个字符。")
    if any(not character.isprintable() for character in value):
        raise InputError("title", "题名只能包含可打印字符。")
    return value.strip()


def finite_parameter(value):
    return math.isfinite(value)
