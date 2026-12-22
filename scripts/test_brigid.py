import tempfile
import unittest
import zipfile
import contextlib
import io
import subprocess
from pathlib import Path
from unittest import mock

from scripts import brigid as cli


class TestBrigidCLI(unittest.TestCase):
    def test_doctor_handles_missing_tex_without_claiming_fallbacks(self) -> None:
        output = io.StringIO()
        with mock.patch.object(cli.shutil, "which", return_value=None), mock.patch.object(cli.subprocess, "run") as run, contextlib.redirect_stdout(output):
            self.assertEqual(cli.main(["doctor"]), 1)
        run.assert_not_called()
        self.assertIn("SKIP", output.getvalue())
        self.assertNotIn("fallback active", output.getvalue())

    def test_install_refuses_unmanaged_directory_and_cli_collision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            texmf = root / "texmf"
            target = texmf / "tex/latex/brigid/core"
            target.mkdir(parents=True)
            (target / "custom.sty").write_text("preserve")
            result = subprocess.CompletedProcess([], 0, str(texmf) + "\n", "")
            with mock.patch.object(cli.shutil, "which", return_value="/bin/kpsewhich"), mock.patch.object(cli.subprocess, "run", return_value=result), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["install"]), 1)
            self.assertEqual((target / "custom.sty").read_text(), "preserve")
            self.assertFalse((target.parent / "assets").exists())

            home = root / "home"
            launcher = home / ".local/bin/brigid"
            launcher.parent.mkdir(parents=True)
            launcher.write_text("custom launcher")
            fresh_texmf = root / "fresh-texmf"
            result = subprocess.CompletedProcess([], 0, str(fresh_texmf) + "\n", "")
            with mock.patch.object(cli.shutil, "which", return_value="/bin/kpsewhich"), mock.patch.object(cli.subprocess, "run", return_value=result), mock.patch.object(cli.Path, "home", return_value=home), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["install", "--cli"]), 1)
            self.assertEqual(launcher.read_text(), "custom launcher")
            self.assertFalse(fresh_texmf.exists())

    def test_install_is_idempotent_for_own_links(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            texmf = Path(tmp) / "texmf"
            result = subprocess.CompletedProcess([], 0, str(texmf) + "\n", "")
            with mock.patch.object(cli.shutil, "which", return_value="/bin/kpsewhich"), mock.patch.object(cli.subprocess, "run", return_value=result):
                self.assertEqual(cli.main(["install"]), 0)
                self.assertEqual(cli.main(["install"]), 0)
            self.assertEqual((texmf / "tex/latex/brigid/core").resolve(), cli.CORE_DIR)

    def test_missing_requested_integration_is_reported_as_incomplete(self) -> None:
        def run(command, **kwargs):
            (kwargs["cwd"] / "main.log").write_text("Successful build")
            return subprocess.CompletedProcess(command, 0, "", "")

        output = io.StringIO()
        with mock.patch.object(cli.shutil, "which", side_effect=lambda name: None if name == "oleafly-cli" else "/bin/latexmk"), mock.patch.object(cli.subprocess, "run", side_effect=run), contextlib.redirect_stdout(output):
            self.assertEqual(cli.main(["check", "report", "--oleafly"]), 1)
        self.assertIn("1 passed, 0 failed, 1 skipped", output.getvalue())

    def test_strict_check_fails_on_overfull_boxes(self) -> None:
        def run(command, **kwargs):
            (kwargs["cwd"] / "main.log").write_text(r"Overfull \hbox (10pt too wide)")
            return subprocess.CompletedProcess(command, 0, "", "")

        output = io.StringIO()
        with mock.patch.object(cli.shutil, "which", return_value="/bin/latexmk"), mock.patch.object(cli.subprocess, "run", side_effect=run), contextlib.redirect_stdout(output):
            self.assertEqual(cli.main(["check", "report", "--strict"]), 1)
        self.assertIn("0 passed, 1 failed, 0 skipped", output.getvalue())

    def test_oleafly_error_details_are_reported(self) -> None:
        def run(command, **kwargs):
            if "--json" in command:
                return subprocess.CompletedProcess(command, 5, cli.json.dumps({
                    "ok": False, "error": {"code": "build.failed", "message": "Build failed"},
                    "build": {"ok": False, "errors": [{"kind": "error", "file": "brigid.cls", "message": "xurl.sty is missing", "hints": ["Install xurl in the selected TeX distribution"]}]}
                }), "")
            (kwargs["cwd"] / "main.log").write_text("Successful build")
            return subprocess.CompletedProcess(command, 0, "", "")

        output = io.StringIO()
        with mock.patch.object(cli.shutil, "which", side_effect=lambda name: "/bin/" + name), mock.patch.object(cli.subprocess, "run", side_effect=run), contextlib.redirect_stdout(output):
            self.assertEqual(cli.main(["check", "report", "--oleafly"]), 1)
        self.assertIn("xurl.sty is missing", output.getvalue())
        self.assertIn("Install xurl", output.getvalue())

    def test_installed_style_from_other_engine_is_rejected(self) -> None:
        def locate(command, **kwargs):
            return subprocess.CompletedProcess(command, 0, "/tex/unsrtnat.bst" if command[-1].endswith(".bst") else "", "")

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "project"
            with mock.patch.object(cli.shutil, "which", return_value="/bin/kpsewhich"), mock.patch.object(cli.subprocess, "run", side_effect=locate), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["new", "report", str(dest), "--bib", "biblatex", "--bib-style", "unsrtnat"]), 1)
            self.assertFalse(dest.exists())

    def test_linked_archive_is_standalone_and_leaves_source_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "linked"
            self.assertEqual(cli.main(["new", "report", str(src), "--linked"]), 0)
            custom_config = (src / "latexmkrc").read_text() + "\n$max_repeat = 7;\n"
            (src / "latexmkrc").write_text(custom_config)
            (src / "figure.pdf").write_bytes(b"source figure")
            (src / "main.pdf").write_bytes(b"explicit PDF input")
            (src / "main.fls").write_text(f"PWD {src}\nINPUT main.pdf\nOUTPUT main.pdf\n")
            (src / "assets").mkdir()
            (src / "assets/iit-mandi.png").write_bytes(b"custom logo")
            before = {p.relative_to(src): p.read_bytes() for p in src.rglob("*") if p.is_file()}
            archive = src / "bundle.zip"
            self.assertEqual(cli.main(["zip", str(src), str(archive)]), 0)
            after = {p.relative_to(src): p.read_bytes() for p in src.rglob("*") if p.is_file() and p != archive}
            self.assertEqual(before, after)
            with zipfile.ZipFile(archive) as zf:
                names = set(zf.namelist())
                self.assertIn("brigid.cls", names)
                self.assertNotIn("bundle.zip", names)
                self.assertNotIn("project.json", names)
                self.assertEqual(zf.read("assets/iit-mandi.png"), b"custom logo")
                self.assertEqual(zf.read("figure.pdf"), b"source figure")
                self.assertEqual(zf.read("main.pdf"), b"explicit PDF input")
                self.assertTrue(zf.read("latexmkrc").decode().startswith(custom_config))
                self.assertIn("./assets//:", zf.read("latexmkrc").decode())

    def test_vendor_preserves_customized_files_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            cli.main(["new", "report", str(project)])
            (project / "brigid.cls").write_text("% locally edited class")
            (project / "latexmkrc").write_text("$max_repeat = 8;\n")
            (project / "assets/iit-mandi.png").write_bytes(b"custom logo")
            cli.main(["vendor", str(project)])
            config = (project / "latexmkrc").read_text()
            cli.main(["vendor", str(project)])
            self.assertEqual((project / "latexmkrc").read_text(), config)
            self.assertTrue(config.startswith("$max_repeat = 8;\n"))
            self.assertEqual((project / "brigid.cls").read_text(), "% locally edited class")
            self.assertEqual((project / "assets/iit-mandi.png").read_bytes(), b"custom logo")

    def test_external_symlink_does_not_replace_existing_archive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "project"
            cli.main(["new", "report", str(source), "--linked"])
            external = root / "external.tex"
            external.write_text("external content")
            (source / "linked.tex").symlink_to(external)
            archive = root / "bundle.zip"
            archive.write_bytes(b"old archive")
            error = io.StringIO()
            with contextlib.redirect_stderr(error):
                self.assertEqual(cli.main(["zip", str(source), str(archive)]), 1)
            self.assertIn("External symlink", error.getvalue())
            self.assertEqual(archive.read_bytes(), b"old archive")

    def test_invalid_options_fail_before_creating_project(self) -> None:
        cases = [
            ["cv", "--title", "Title"], ["cv", "--institution", "lpu"],
            ["presentation", "--theme", "classic"], ["report", "--theme", "darkgray"],
            ["poster", "--font", "charter"], ["poster", "--modules", "code"],
            ["assignment", "--modules", "units,typo"],
            ["report", "--bib-style", "numeric.bbx"],
        ]
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "project"
            for template, *options in cases:
                with self.subTest(template=template, options=options), contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(cli.main(["new", template, str(dest), *options]), 1)
                    self.assertFalse(dest.exists())

    def test_failed_creation_does_not_leave_partial_destination(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "project"
            with mock.patch.object(cli, "amalgamate_class", side_effect=OSError("source read failed")), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(cli.main(["new", "report", str(dest)]), 1)
            self.assertFalse(dest.exists())
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_creation_overrides_keep_nested_tex_and_map_poster_author(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            params = root / "params.tex"
            original = r"\BrigidSetup{title={Original \textbf{nested} title}}" + "\n"
            params.write_text(original)
            cli.update_params_file(params, {"title": r"New \emph{nested} title"})
            self.assertTrue(params.read_text().startswith(original))
            self.assertIn(r"{New \emph{nested} title}", params.read_text())
            poster = root / "poster"
            self.assertEqual(cli.main(["new", "poster", str(poster), "--author", "Test Author"]), 0)
            overrides = (poster / "params.tex").read_text().split("% CLI creation overrides")[1]
            self.assertIn("authors", overrides)
            self.assertIn("Test Author", overrides)

    def test_bibliography_and_module_options_are_written(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "report"
            self.assertEqual(cli.main([
                "new", "report", str(dest), "--bib", "biblatex", "--bib-style", "numeric",
                "--modules", " units, plots,units "
            ]), 0)
            params = (dest / "params.tex").read_text()
            self.assertIn("{biblatex}", params)
            self.assertIn("{numeric}", params)
            self.assertIn("{units,plots}", params)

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

            # Upgrade preserves a local class edit when upstream is unchanged.
            (linked / "brigid.cls").write_text("% stale", encoding="utf-8")
            self.assertEqual(cli.main(["upgrade", str(linked)]), 0)
            self.assertEqual((linked / "brigid.cls").read_text(encoding="utf-8"), "% stale")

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
