from io import BytesIO
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from tools import package_skill as pkg


class RuntimePackage(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / pkg.NAME
        shutil.copytree(pkg.SOURCE, self.source)

    def test_deterministic_and_isolated(self):
        original = pkg.build(self.source)
        (self.source / "agent.md").write_text("development only", encoding="utf-8")
        (self.source / "assets" / "client.md").write_text("private", encoding="utf-8")
        self.assertEqual(original, pkg.build(self.source))
        with ZipFile(BytesIO(original)) as z:
            self.assertIsNone(z.testzip())
            self.assertTrue(all(n.startswith(pkg.NAME + "/") for n in z.namelist()))
            self.assertFalse(any(Path(n).name.lower() in {"agent.md", "readme.md"} for n in z.namelist()))

    def test_all_relevant_files_listed(self):
        real = {p.relative_to(pkg.SOURCE).as_posix() for p in pkg.SOURCE.rglob("*")
                if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith(".")}
        self.assertEqual(set(pkg.FILES), real)

    def test_unreviewed_form_blocked(self):
        form = self.source / "assets/data-request.xlsx"
        with form.open("ab") as f:
            f.write(b"unreviewed change")
        with self.assertRaisesRegex(ValueError, "空白版本"):
            pkg.build(self.source)

    def test_changed_number_example_blocked(self):
        case = self.source / "assets/numbers-example.json"
        case.write_text('{"project":"demo"}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "数字样例"):
            pkg.build(self.source)

    def test_missing_guide(self):
        (self.source / "references/intake.md").unlink()
        with self.assertRaises(ValueError):
            pkg.build(self.source)

    def test_link_outside_runtime(self):
        (self.source / "agent.md").write_text("dev only", encoding="utf-8")
        with (self.source / "SKILL.md").open("a", encoding="utf-8") as file:
            file.write("\n[开发材料](agent.md)\n")
        with self.assertRaises(ValueError):
            pkg.build(self.source)

    def test_symlink_rejected(self):
        guide = self.source / "references/analysis.md"
        backup = self.source.parent / "example.md"
        guide.rename(backup)
        try:
            guide.symlink_to(backup)
        except OSError as err:
            self.skipTest(str(err))
        with self.assertRaises(ValueError):
            pkg.build(self.source)


if __name__ == "__main__":
    unittest.main()
