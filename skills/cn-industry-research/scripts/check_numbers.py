"""离线复核已对齐口径的数字，Python 3.9+。不解析报告，不执行输入中的表达式。"""
import argparse
from decimal import Decimal as D, DecimalException, ROUND_HALF_UP, localcontext
import json
from pathlib import Path
import re
import sys

# Operations refer to named observations only. Interval arithmetic allows for
# rounding in the source (for example, displayed component totals).
CHANGES = {"同比", "环比", "预测修订率"}
MULTIPLES = {"市盈率", "市销率"}
BINARY = CHANGES | MULTIPLES | {"差额", "占比", "相除", "百分点", "毛利额"}
OPS = BINARY | {"合计", "乘积"}


def object_without_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result or not key.strip() or key.strip() != key:
            raise ValueError(f"重复、空白或带首尾空格的键名 {key!r}")
        result[key] = value
    return result


def observed(value):
    # A number is exact. A decimal string is a rounded publication value.
    if isinstance(value, D):
        number = value
    elif isinstance(value, str) and re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", value):
        number = D(value)
    else:
        raise ValueError("请用十进制数，显示值加双引号。单位单列，不能填空值、百分号或千分位")
    if not number.is_finite() or len(number.as_tuple().digits) > 30 or abs(number.as_tuple().exponent) > 30:
        raise ValueError("数值或精度超出范围")
    half = D(5).scaleb(number.as_tuple().exponent - 1) if isinstance(value, str) else D(0)
    return number - half, number + half


def fits(interval, records):
    """Intersect observations. Resolve a point on a rounding boundary explicitly."""
    low, high = interval
    for value in records.values():
        a, b = observed(value)
        low, high = max(low, a), min(high, b)
    if low > high:
        return None
    if low == high:
        for value in records.values():
            if isinstance(value, str) and low.quantize(D(value), rounding=ROUND_HALF_UP) != D(value):
                return None
    return low, high


def calc(op, args):
    if op == "合计":
        return tuple(sum(c) for c in zip(*args))
    if op == "毛利额":
        revenue, margin = args
        return calc("乘积", [revenue, tuple(x / 100 for x in margin)])
    if op == "乘积":
        low = high = D(1)
        for pair in args:
            products = [x * y for x in (low, high) for y in pair]
            low, high = min(products), max(products)
        return low, high
    (a, b), (c, d) = args
    if op in {"差额", "百分点"}:
        return a - d, b - c
    if c <= 0 <= d:
        raise ArithmeticError("分母为零或显示区间包含零，需原始精度")
    if c <= 0 and (op in CHANGES or op in MULTIPLES or op == "占比"):
        raise ArithmeticError("分母非正，不能据此比较增速、修订率、份额或估值倍数")
    ratios = [x / y for x in (a, b) for y in (c, d)]
    if op in CHANGES:
        ratios = [(x - 1) * 100 for x in ratios]
    elif op == "占比":
        ratios = [x * 100 for x in ratios]
    return min(ratios), max(ratios)


def describe(item):
    return "、".join(f"{loc} {value}" for loc, value in item["at"].items())


def review(data):
    if not isinstance(data, dict) or set(data) != {"values", "checks"}:
        raise ValueError("根对象须包含 values 与 checks")
    values, checks = data["values"], data["checks"]
    if not isinstance(values, dict) or not values or not isinstance(checks, list):
        raise ValueError("请提供非空的指标对象和复算清单")
    ranges, notes = {}, []
    count = 0
    for key, item in values.items():
        if not isinstance(item, dict) or set(item) != {"unit", "at"}:
            raise ValueError(f"{key} 需要 unit 与 at")
        unit, records = item["unit"], item["at"]
        if not isinstance(unit, str) or not unit.strip() or not isinstance(records, dict) or not records:
            raise ValueError(f"{key} 缺单位或位置与数值")
        try:
            interval = fits((D("-Infinity"), D("Infinity")), records)
        except ValueError as exc:
            raise ValueError(f"{key} 的记录无效。{exc}") from exc
        if len(records) > 1:
            count += 1
        if interval is None:
            notes.append(f"同口径冲突　{key}（{unit}）　{describe(item)}")
        ranges[key] = interval

    for row in checks:
        if not isinstance(row, list) or len(row) < 4 or not all(isinstance(v, str) for v in row):
            raise ValueError("每条复算需依次写运算、目标、至少两个输入指标名")
        op, target, *inputs = row
        if op not in OPS or (op in BINARY and len(inputs) != 2):
            raise ValueError(f"未知运算或参数数量错误 {op}")
        if target in inputs or (op == "合计" and len(set(inputs)) != len(inputs)):
            raise ValueError(f"{target} 自我引用或重复加总")
        for key in row[1:]:
            if key not in values:
                raise ValueError(f"找不到指标 {key}")
        count += 1
        out, *units = [values[k]["unit"] for k in row[1:]]
        same = len(set(units)) == 1
        if op in CHANGES or op == "占比":
            valid = same and out == "%"
        elif op in MULTIPLES:
            valid = same and out == "倍"
        elif op == "百分点":
            valid = same and units[0] == "%" and out == "个百分点"
        elif op == "毛利额":
            valid = out == units[0] and out not in {"%", "个百分点", "倍"} and units[1] == "%"
        elif op in {"合计", "差额"}:
            valid = same and out == units[0]
        else:
            valid = True  # Products and quotients require manual unit conversion.
        label = f"{target}（{op}，{'、'.join(inputs)}）"
        if not valid:
            notes.append(f"单位不符　{label}　{units} → {out}")
            continue
        if any(ranges[k] is None for k in row[1:]):
            notes.append(f"存在冲突，未复算　{label}")
            continue
        try:
            result = calc(op, [ranges[k] for k in inputs])
        except ArithmeticError as exc:
            notes.append(f"无法复算　{label}　{exc}")
            continue
        if fits(result, values[target]["at"]) is None:
            a, b = result
            estimate = f"{a:.12g}" if a == b else f"{a:.12g} 至 {b:.12g}"
            notes.append(f"复算差异　{label}　{describe(values[target])}　计算值 {estimate} {out}")
    if not count:
        raise ValueError("没有可比的多处读数或复算关系")
    return count, notes


def check_text(raw):
    with localcontext() as ctx:
        ctx.prec = 96
        data = json.loads(raw, parse_float=D, parse_int=D, parse_constant=D,
                          object_pairs_hook=object_without_duplicates)
        return review(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="按示例整理的 UTF-8 JSON 底稿")
    args = parser.parse_args()
    try:
        if args.path.stat().st_size > 8 * 1024 * 1024:
            raise ValueError("底稿超过 8 MiB，请分表复核")
        count, notes = check_text(args.path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError, DecimalException, RecursionError) as exc:
        print(f"输入未完成检查。{exc}", file=sys.stderr)
        return 2
    for note in notes:
        print(note)
    print(f"比较及复算共 {count} 项，提示 {len(notes)} 项。仅覆盖录入的口径与关系。")
    return int(bool(notes))


if __name__ == "__main__":
    sys.exit(main())
