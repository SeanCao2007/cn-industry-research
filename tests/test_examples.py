"""Recompute the fictional reports from their actual Markdown tables."""
from decimal import Decimal as D
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / "skills" / "cn-industry-research" / "references"


def report_rows(filename):
    rows = {}
    for line in (REFS / filename).read_text(encoding="utf-8").splitlines():
        if line.startswith("| "):
            cells = [item.strip() for item in line.strip("|").split("|")]
            if cells[0] == "指标" or not re.match(r"^[+−\d.]+%?$", cells[1]):
                continue
            def number(raw):
                raw = raw.partition("（")[0].replace("−", "-")
                return D(raw.rstrip("%")) / (100 if raw.endswith("%") else 1)
            rows[cells[0]] = [number(c) for c in cells[1:]]
    return rows


class WorkedReports(unittest.TestCase):
    def test_announcement_profit_bridge(self):
        t = report_rows("announcement-example.md")
        old, new = t["营业收入（亿元）"]
        rd0, rd1 = t["研发费用（亿元）"]
        p0, p1 = t["净利润（亿元）"]
        self.assertEqual((new / old - 1, new / 16 - 1), (D("-.10"), D(".125")))
        self.assertEqual(p1 - p0, (new - old) * D(".40") - (rd1 - rd0))
        self.assertTrue(p1 < 0 < p0)
        self.assertEqual(D(".32") - D(".56"), D("-.24"))
        self.assertEqual(((4 * D(".58") + D(".76")) / D("4.80")).quantize(D(".001")), D(".642"))

    def test_announcement_ps_and_fx(self):
        t = report_rows("announcement-example.md")
        for sales, ps, value, price in zip(t["营业收入（亿元）"], t["市销率假设（倍）"],
                                           t["股权价值（亿元）"], t["每股测算值（港元）"]):
            self.assertEqual(sales * ps, value)
            self.assertEqual((value / 5 / D(".90")).quantize(D(".01")), price)
        implicit = t["股权价值（亿元）"][0] / t["营业收入（亿元）"][1]
        self.assertEqual(implicit.quantize(D(".01")), D("2.67"))

    def test_quarter_uses_flows_and_weighted_margins(self):
        t = report_rows("quarter-example.md")
        self.assertEqual([sales * m for sales, m in zip(t["营业收入（亿元）"], t["毛利率"])],
                         t["毛利额（亿元）"])
        for metric, h1, nine in (("营业收入（亿元）", 28, 40), ("毛利额（亿元）", 5.8, 8.8),
                                 ("归母净利润（亿元）", 1.8, 2.7)):
            self.assertEqual(t[metric][2], D(str(nine)) - D(str(h1)))
        for i in (0, 1):
            sales = [t[k + "收入（亿元）"][i] for k in ("设备", "服务")]
            gross = [s * t[k + "毛利率"][i] for s, k in zip(sales, ("设备", "服务"))]
            self.assertEqual(sum(sales), t["营业收入（亿元）"][i + 1])
            self.assertEqual(sum(gross), t["毛利额（亿元）"][i + 1])
        w0, w1 = (s / r for s, r in zip(t["服务收入（亿元）"], t["营业收入（亿元）"][1:]))
        mix = (w1 - w0) * (t["服务毛利率"][0] - t["设备毛利率"][0])
        within = (1 - w1) * (t["设备毛利率"][1] - t["设备毛利率"][0])
        self.assertEqual((mix, within), (D("0.04375"), D("0.00625")))
        self.assertEqual(mix + within, t["毛利率"][2] - t["毛利率"][1])

    def test_quarter_income_quality_and_slippage(self):
        t = report_rows("quarter-example.md")
        past, _, actual = t["归母净利润（亿元）"]
        self.assertEqual((actual - D(".15")) / past - 1, D("-.0625"))
        net_per_yuan = t["服务毛利率"][1] * (1 - D(".25"))
        base = D("2.70") + D("1.00")
        full, half = base + net_per_yuan, base + net_per_yuan / 2
        self.assertEqual((full, half, half / full - 1), (4, D("3.85"), D("-.0375")))

    def test_full_year_and_first_year(self):
        table = report_rows("event-example.md")
        for i, delta in enumerate(table["乙组配送费占商品净额"]):
            a = 1600 * D(".02")
            b = 4000 * delta
            self.assertEqual(a, table["甲组全年等效增量（万元）"][i])
            self.assertEqual(b, table["乙组全年等效增量（万元）"][i])
            self.assertEqual(a + b, table["全部样本全年等效增量（万元）"][i])
            self.assertEqual((a + b) * 9 / 12, table["2027 年执行九个月的增量（万元）"][i])
        self.assertEqual(table["2027 年执行九个月的增量（万元）"][1] / 8000, D(".0255"))

    def test_market_and_sensitivity(self):
        table = report_rows("strategy-example.md")
        for first, renew, home, abroad, total in zip(*[
            table[k] for k in ["国内新项目", "国内更新", "国内合计", "出口", "合计"]
        ]):
            self.assertEqual(first + renew, home)
            self.assertEqual(home + abroad, total)
        for i, rate in enumerate(table["到龄设备更换率"]):
            renew = rate * 70
            domestic = renew + table["国内新项目"][2]
            export = table["出口"][2]
            revenue = domestic * table["国内单价（万元）"][1] + export * table["出口单价（万元）"][1]
            self.assertEqual(renew, table["国内更新（万台）"][i])
            self.assertEqual(domestic + export, table["总验收量（万台）"][i])
            self.assertEqual(revenue, table["销售额（亿元）"][i])
        self.assertEqual(table["总验收量（万台）"][1], table["合计"][2])

    def test_company_income_earnings_and_valuation(self):
        t = report_rows("strategy-example.md")
        for i, price in enumerate([32, 32, D("12.80"), D("12.80")]):
            volume = [t[region + "销量（万台）"][i] for region in ("国内", "出口")]
            sales = sum(volume[j] * t[r + "单价（万元）"][i] for j, r in enumerate(("国内", "出口")))
            cost = sum(volume[j] * t[r + "单位成本（万元）"][i] for j, r in enumerate(("国内", "出口")))
            profit = (sales - cost - t["期间费用（亿元）"][i]) * (1 - t["所得税率"][i])
            eps = profit / t["加权平均股数（亿股）"][i]
            self.assertEqual(sales, t["营业收入（亿元）"][i])
            self.assertEqual(sales - cost, t["毛利（亿元）"][i])
            self.assertEqual(profit, t["归母净利润（亿元）"][i])
            self.assertEqual(eps, t["每股收益（元）"][i])
            self.assertEqual(price / eps, t["市盈率（倍）"][i])


if __name__ == "__main__":
    unittest.main()
