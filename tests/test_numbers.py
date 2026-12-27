import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "cn-industry-research"
SCRIPT = SKILL / "scripts/check_numbers.py"
EXAMPLE = SKILL / "assets/numbers-example.json"
spec = importlib.util.spec_from_file_location("check_numbers", SCRIPT)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def item(value, unit="万台"):
    return {"at": {"原表": value}, "unit": unit}


def calculation(operation, left, right, output):
    return checker.check_text(json.dumps({
        "values": {"a": left, "b": right, "c": output},
        "checks": [[operation, "c", "a", "b"]]
    }))[1]


class NumberReview(unittest.TestCase):
    def test_growth_and_forecast_revision_use_different_bases(self):
        p = item(18, "亿元")
        self.assertFalse(calculation("同比", p, item(16, "亿元"), item(12.5, "%")))
        self.assertFalse(calculation("预测修订率", p, item(20, "亿元"), item(-10, "%")))
        self.assertTrue(calculation("预测修订率", p, item(20, "亿元"), item(12.5, "%")))
        self.assertTrue(calculation("预测修订率", p, item(-20, "亿元"), item(-190, "%")))
        self.assertFalse(calculation("环比", item(12), item(15), item(-20, "%")))
        self.assertTrue(calculation("环比", item(12), item("0.0"), item(5, "%")))

    def test_margin_is_percent_and_can_be_negative(self):
        for sales, margin, gp in [(15, 20, 3), (12, 25, 3), ("12.0", "-5.0", "-0.60")]:
            self.assertFalse(calculation("毛利额", item(sales, "亿元"), item(margin, "%"), item(gp, "亿元")))
        self.assertTrue(calculation("毛利额", item(12, "亿元"), item(25, "%"), item(300, "亿元")))
        self.assertTrue(calculation("毛利额", item(12, "亿元"), item(25, "个百分点"), item(3, "亿元")))
        self.assertTrue(calculation("毛利额", item(12, "亿元"), item(25, "%"), item(3, "元")))

    def test_price_to_sales(self):
        self.assertFalse(calculation("市销率", item(43.2, "亿元"), item(18, "亿元"), item(2.4, "倍")))
        self.assertTrue(calculation("市销率", item(43.2, "亿港元"), item(18, "亿元"), item(2.4, "倍")))
        self.assertTrue(calculation("市销率", item(43.2, "亿元"), item(-18, "亿元"), item(-2.4, "倍")))

    def test_portable_example(self):
        self.assertEqual(checker.check_text(EXAMPLE.read_text(encoding="utf-8")), (4, []))

    def test_conflict_blocks_only_affected_checks(self):
        data = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        data["values"]["样本验收量26E"]["at"]["上版摘要"] = 96
        data["values"]["甲PE27E"]["at"]["表3市盈率"] = "18.0"
        n, notes = checker.check_text(json.dumps(data))
        self.assertEqual((n, len(notes)), (5, 3))
        self.assertIn("上版摘要", notes[0])
        self.assertIn("未复算", notes[1])
        self.assertIn("甲PE27E", notes[2])

    def test_rounded_operands_and_exact_conflict(self):
        self.assertFalse(calculation("合计", item("56"), item("53"), item("108")))
        self.assertTrue(calculation("合计", item(56), item(53), item(108)))
        self.assertFalse(calculation("差额", item(13.25), item(5), item("8.3")))
        self.assertTrue(calculation("差额", item(13.25), item(5), item("8.2")))
        self.assertFalse(calculation("差额", item(5), item(13.25), item("-8.3")))
        self.assertTrue(calculation("差额", item(5), item(13.25), item("-8.2")))

    def test_percentage_points_and_units(self):
        self.assertFalse(calculation("同比", item(108), item(96), item("12.5", "%")))
        self.assertTrue(calculation("同比", item(108), item(90), item("12.5", "%")))
        self.assertFalse(calculation("占比", item(3), item(7), item("42.86", "%")))
        self.assertFalse(calculation("百分点", item(12.5, "%"), item(10, "%"), item(2.5, "个百分点")))
        self.assertTrue(calculation("百分点", item(12.5, "%"), item(10, "%"), item(2.5, "%")))
        self.assertTrue(calculation("合计", item(2, "台"), item(4), item(6)))

    def test_signed_multiply_divide_and_zero(self):
        self.assertFalse(calculation("乘积", item(-3), item(1.25, "万元/台"), item(-3.75, "亿元")))
        self.assertFalse(calculation("相除", item(21, "元"), item(-3, "股"), item(-7, "元/股")))
        self.assertFalse(calculation("同比", item(0), item(42), item(-100, "%")))
        self.assertTrue(calculation("同比", item(12), item(0), item(0, "%")))
        self.assertTrue(calculation("相除", item(11), item("0.0"), item(1)))
        self.assertTrue(calculation("市盈率", item(11, "元/股"), item(-1, "元/股"), item(-11, "倍")))

    def test_duplicates_invalid_or_missing_inputs_fail(self):
        for bad in [None, True, "", "3,000", "4%", float("nan"), float("inf")]:
            with self.subTest(value=bad), self.assertRaises(ValueError):
                calculation("合计", item(3), item(bad), item(4))
        for raw in ['{}', '{"values":{},"values":{},"checks":[]}',
                    '{"values":{"a":{"unit":"台","at":{"来源":1}}},"checks":[]}']:
            with self.assertRaises(ValueError):
                checker.check_text(raw)
        for row in [["合计", "销量", "销量", "出口"], ["合计", "销量", "出口", "出口"],
                    ["相除", "销量", "漏项", "出口"], ["未知", "销量", "出口", "出口"]]:
            with self.assertRaises(ValueError):
                checker.check_text(json.dumps({"values": {"销量": item(6), "出口": item(3)},
                                               "checks": [row]}))

    def test_cli_returns_and_read_only(self):
        raw = EXAMPLE.read_text(encoding="utf-8")
        with TemporaryDirectory() as folder:
            path = Path(folder) / "数据.json"
            for payload, code in [(raw, 0), (raw.replace('"5.0"', '"6.0"'), 1), ("{", 2)]:
                path.write_text(payload, encoding="utf-8")
                result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(path)], capture_output=True)
                self.assertEqual(result.returncode, code, result)
                self.assertEqual(path.read_text(encoding="utf-8"), payload)


if __name__ == "__main__":
    unittest.main()
