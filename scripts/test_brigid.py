import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from scripts import brigid as cli


class TestBrigidCLI(unittest.TestCase):
    def test_new_preserves_pdf_inputs_and_removes_compound_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            templates = root / "templates"
            source = templates / "report"
            (source / "figures").mkdir(parents=True)
            (source / "main.tex").write_text(r"\documentclass{brigid}")
            (source / "main.pdf").write_bytes(b"generated preview")
            (source / "figures" / "plot.pdf").write_bytes(b"PDF input")
            (source / "appendix.pdf").write_bytes(b"PDF attachment")
            for name in ("main.synctex.gz", "main.run.xml", "main.aux"):
                (source / name).write_bytes(b"build state")
            dest = root / "new-report"
            with mock.patch.object(cli, "TEMPLATES_DIR", templates):
                self.assertEqual(cli.main(["new", "report", str(dest)]), 0)
            self.assertEqual((dest / "figures/plot.pdf").read_bytes(), b"PDF input")
            self.assertEqual((dest / "appendix.pdf").read_bytes(), b"PDF attachment")
            for name in ("main.pdf", "main.synctex.gz", "main.run.xml", "main.aux"):
                self.assertFalse((dest / name).exists(), name)

    def test_archive_preserves_pdf_inputs_and_excludes_itself(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)
            (src / "main.tex").write_text(r"\documentclass{brigid}")
            for name in ("main.pdf", "custom-job.pdf", "attachment.pdf", "main.synctex.gz", "main.run.xml"):
                (src / name).write_bytes(name.encode())
            (src / "main.fls").write_text(
                f"PWD {src}\nOUTPUT custom-job.pdf\nINPUT attachment.pdf\nOUTPUT attachment.pdf\n"
            )
            archive = src / "bundle.zip"
            archive.write_bytes(b"previous archive")
            cli._zip_directory(src, archive)
            with zipfile.ZipFile(archive) as zf:
                self.assertEqual(set(zf.namelist()), {"main.tex", "attachment.pdf"})
                self.assertEqual(zf.read("attachment.pdf"), b"attachment.pdf")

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
