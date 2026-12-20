import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts import brigid as cli


class TestBrigidCLI(unittest.TestCase):
    def test_amalgamate_all_classes(self) -> None:
        for cls_name in ("brigid", "brigid-poster", "brigid-slides", "brigid-cv"):
            content = cli.amalgamate_class(cls_name)
            self.assertIn(f"\\ProvidesClass{{{cls_name}}}", content)
            # Ensure no raw local \RequirePackage{brigid-...} remains unexpanded
            self.assertNotRegex(content, r"(?m)^\\RequirePackage(?:\[[^\]]*\])?\{brigid-")

    def test_new_standalone_and_linked_and_vendor_upgrade(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            standalone = tmp_path / "standalone-report"
            rc = cli.main([
                "new", "report", str(standalone),
                "--theme", "navy", "--institution", "lpu",
                "--title", "Custom Test Title", "--modules", "units,plots"
            ])
            self.assertEqual(rc, 0)
            self.assertTrue((standalone / "brigid.cls").exists())
            self.assertTrue((standalone / "project.json").exists())
            self.assertTrue((standalone / "assets" / "lpu.png").exists())
            params_text = (standalone / "params.tex").read_text(encoding="utf-8")
            self.assertIn("navy", params_text)
            self.assertIn("Lovely Professional University", params_text)
            self.assertIn("Custom Test Title", params_text)
            self.assertIn("units,plots", params_text)

            # Linked mode should not write brigid.cls
            linked = tmp_path / "linked-notes"
            rc2 = cli.main(["new", "notes", str(linked), "--linked"])
            self.assertEqual(rc2, 0)
            self.assertFalse((linked / "brigid.cls").exists())

            # Vendor should bundle brigid.cls into linked project
            self.assertEqual(cli.main(["vendor", str(linked)]), 0)
            self.assertTrue((linked / "brigid.cls").exists())

            # Upgrade should refresh brigid.cls cleanly
            (linked / "brigid.cls").write_text("% stale", encoding="utf-8")
            self.assertEqual(cli.main(["upgrade", str(linked)]), 0)
            self.assertIn(r"\ProvidesClass{brigid}", (linked / "brigid.cls").read_text(encoding="utf-8"))

            # Zip export should bundle cleanly without project.json or .oleafly
            out_zip = tmp_path / "assignment.zip"
            self.assertEqual(cli.main(["zip", "assignment", str(out_zip)]), 0)
            with zipfile.ZipFile(out_zip) as zf:
                names = set(zf.namelist())
                self.assertIn("main.tex", names)
                self.assertIn("brigid.cls", names)
                self.assertNotIn("project.json", names)


if __name__ == "__main__":
    unittest.main()
