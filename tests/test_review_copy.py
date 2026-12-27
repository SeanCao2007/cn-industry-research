import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "cn-industry-research"
spec = importlib.util.spec_from_file_location("review_copy", SKILL / "scripts/review_copy.py")
reviewer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reviewer)


class CopyChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.doc = Path(self.tmp.name) / "report.md"

    def check_text(self, value):
        self.doc.write_text(value, encoding="utf-8")
        matches = list(reviewer.review(self.doc))
        self.assertEqual(value, self.doc.read_text(encoding="utf-8"))
        return matches

    def test_draft_tokens(self):
        labels = [k for _, k, _ in self.check_text(
            "客户进展**待核查**。\n具体以最新公告为准。\n尚未检索到。\n{{项目}}"
        )]
        self.assertEqual(["工作批注", "泛化表述", "写作痕迹", "占位符"], labels)

    def test_preserve_material_conditions(self):
        self.assertEqual(self.check_text(
            "董事会已通过预案，拟募资不超过 3 亿元。交易尚需股东会审议。"
            "若客户行使解约权，二期项目投产将推迟。该诉讼仍在审理。"
        ), [])

    def test_unresolved_interview_note(self):
        flagged = self.check_text("上述看法尚无数据印证。")
        self.assertEqual([m[1] for m in flagged], ["写作痕迹"])
        self.assertFalse(self.check_text("共同持股本身不足以认定共同控制。该笔诉讼仍在审理。"))

    def test_sample_boundary_editing_hints(self):
        notes = self.check_text("仅凭两年资料，尚无法判断增速是否加快。\n这批资料不能直接外推全国。")
        self.assertEqual([row[1] for row in notes], ["边界表达", "边界表达"])
        self.assertFalse(self.check_text("固定样本覆盖20家门店。营业额预计同比增长4%。"))

    def test_repeated_tail(self):
        found = self.check_text("甲公司已投产。建议关注行业变化趋势。\n乙公司已签约。建议关注行业变化趋势。")
        self.assertIn("重复段尾", [f[1] for f in found])

    def test_opposite_timing_points_to_both_passages(self):
        found = self.check_text("全年销售前高后低。\n\n**销售前低后高**，下半年交付。")
        self.assertEqual(len(found), 1)
        where, kind, hint = found[0]
        self.assertEqual((where, kind), ("行 1 / 行 3", "节奏对照"))
        self.assertIn("前高后低", hint)
        self.assertIn("前低后高", hint)
        self.assertEqual(self.check_text("全年前高后低。\n销量前高后低。"), [])

    def test_opposite_timing_inside_word_table(self):
        path = self.doc.with_suffix(".docx")
        xml = (f'<w:document xmlns:w="{reviewer.WORD[1:-1]}">'
               '<w:p><w:r><w:t>先升后降</w:t></w:r></w:p><w:tbl><w:tr><w:tc>'
               '<w:p><w:r><w:t>先降</w:t></w:r><w:r><w:t>后升</w:t></w:r></w:p>'
               '</w:tc></w:tr></w:tbl></w:document>')
        with ZipFile(path, "w") as f:
            f.writestr("word/document.xml", xml)
        matches = list(reviewer.review(path))
        self.assertEqual(matches[0][:2], ("document 段 1 / document 段 2", "节奏对照"))

    def test_company_notes_copy(self):
        for filename in ("quarter-example.md", "announcement-example.md"):
            with self.subTest(filename=filename):
                sample = (SKILL / "references" / filename).read_text(encoding="utf-8")
                self.assertEqual(self.check_text(sample.split("## 成稿")[1]), [])

    def test_word_parts(self):
        p = self.doc.with_suffix(".docx")
        ns = reviewer.WORD[1:-1]
        def xml(t):
            return f'<w:document xmlns:w="{ns}">{t}</w:document>'
        with ZipFile(p, "w") as f:
            f.writestr("word/document.xml", xml(
                "<w:tbl><w:tr><w:tc><w:p><w:r><w:t>待</w:t></w:r>"
                "<w:r><w:t>核实</w:t></w:r></w:p></w:tc></w:tr></w:tbl><w:del/>"))
            f.writestr("word/comments.xml", xml("<w:comment/>"))
            f.writestr("word/footnotes.xml", xml("<w:p><w:r><w:t>以公司公告为准</w:t></w:r></w:p>"))
        result = list(reviewer.review(p))
        self.assertEqual({k for _, k, _ in result}, {"工作批注","批注","修订","泛化表述"})
        self.assertTrue(any(loc.startswith("footnotes") for loc, _, _ in result))

    def test_empty_is_not_clean(self):
        with self.assertRaises(ValueError):
            self.check_text("  \n")

    def test_strategy_example_copy(self):
        example = (SKILL / "references/strategy-example.md").read_text(encoding="utf-8")
        self.assertEqual(self.check_text(example.split("## 策略成稿")[1]), [])

    def test_event_example_copy(self):
        example = (SKILL / "references/event-example.md").read_text(encoding="utf-8")
        self.assertEqual(self.check_text(example.split("## 快评成稿")[1]), [])

    def test_ib_example_copy(self):
        example = (SKILL / "references/ib-example.md").read_text(encoding="utf-8")
        self.assertEqual(self.check_text(example.split("## 交给业务读者的成稿示例")[1]), [])


if __name__ == "__main__":
    unittest.main()
