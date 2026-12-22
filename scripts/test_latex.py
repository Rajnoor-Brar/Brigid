"""Local TeX integration tests: python3 -m unittest scripts.test_latex -v."""

import os
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts import brigid as cli


@unittest.skipUnless(shutil.which("latexmk") and shutil.which("pdflatex") and shutil.which("kpsewhich"), "TeX tools are required")
class TestLatexWorkflows(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="brigid-latex-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.env = os.environ.copy()
        self.env.update(TEXMFHOME=str(self.root / "empty-texmf"), TEXINPUTS="", BIBINPUTS="")

    def build(self, directory: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["latexmk", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
            cwd=directory, env=self.env, capture_output=True, text=True, timeout=120,
        )

    def test_optional_modules_and_legacy_profile(self) -> None:
        cases = [
            ("minimal", "", r"\begin{notebox}A shared box.\end{notebox}", False, False),
            ("code", "modules={code}", "\\begin{lstlisting}\nx = 1\n\\end{lstlisting}", True, False),
            ("plots", "modules={plots}", r"\begin{tikzpicture}\begin{axis}\addplot coordinates {(0,0) (1,1)};\end{axis}\end{tikzpicture}", False, True),
            ("legacy", "module profile=legacy", "\\begin{lstlisting}\nx = 1\n\\end{lstlisting}", True, True),
        ]
        for name, setup, body, code, plots in cases:
            with self.subTest(profile=name):
                project = self.root / name
                cli.main(["new", "letter", str(project)])
                (project / "main.tex").write_text(
                    r"\documentclass[letter]{brigid}\BrigidSetup{" + setup + "}\n"
                    + r"\begin{document}\makeatletter" + "\n"
                    + r"\@ifpackageloaded{listings}{\typeout{CODE:YES}}{\typeout{CODE:NO}}" + "\n"
                    + r"\@ifpackageloaded{pgfplots}{\typeout{PLOTS:YES}}{\typeout{PLOTS:NO}}" + "\n"
                    + "\\makeatother\n" + body + "\n\\end{document}\n"
                )
                result = self.build(project)
                self.assertEqual(result.returncode, 0, (result.stdout + result.stderr)[-3000:])
                log = (project / "main.log").read_text(errors="replace")
                self.assertIn("CODE:" + ("YES" if code else "NO"), log)
                self.assertIn("PLOTS:" + ("YES" if plots else "NO"), log)

    def test_modular_source_loading_and_unknown_module_error(self) -> None:
        project = self.root / "modular"
        project.mkdir()
        self.env["TEXINPUTS"] = str(cli.CORE_DIR) + "//:"
        (project / "main.tex").write_text(
            r"\documentclass[letter]{brigid}\BrigidSetup{modules=code}\begin{document}" + "\n"
            + "\\begin{lstlisting}\nx = 1\n\\end{lstlisting}\n\\end{document}\n"
        )
        result = self.build(project)
        self.assertEqual(result.returncode, 0, (result.stdout + result.stderr)[-3000:])
        (project / "main.tex").write_text(
            r"\documentclass[letter]{brigid}\BrigidSetup{modules=typo}\begin{document}Text\end{document}"
        )
        result = self.build(project)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unknown module 'typo'", (project / "main.log").read_text(errors="replace"))

    def test_bibliography_defaults_and_missing_engine_diagnostic(self) -> None:
        has_biblatex = bool(subprocess.run(
            ["kpsewhich", "biblatex.sty"], capture_output=True, text=True
        ).stdout.strip())
        for engine, expected_style in (("natbib", "unsrtnat"), ("biblatex", "numeric")):
            with self.subTest(engine=engine):
                project = self.root / engine
                cli.main(["new", "article", str(project), "--bib", engine])
                (project / "main.tex").write_text(
                    r"\documentclass[article]{brigid}\input{params}\begin{document}" + "\n"
                    + r"\typeout{BRIGID-STYLE:\BrigidGet{bib style}}" + "\n"
                    + r"Reference \cite{sample2024}.\BrigidBackMatter{references}\end{document}"
                )
                result = self.build(project)
                log = (project / "main.log").read_text(errors="replace")
                if engine == "biblatex" and not has_biblatex:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("Requested biblatex.sty not found", log)
                elif engine == "biblatex" and not shutil.which("biber"):
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("BRIGID-STYLE:numeric", log)
                else:
                    self.assertEqual(result.returncode, 0, (result.stdout + result.stderr)[-3000:])
                    self.assertIn(f"BRIGID-STYLE:{expected_style}", log)
                    self.assertNotIn("There were undefined", log)

    def test_linked_archive_builds_with_pdf_figure_and_attachment(self) -> None:
        # Produce a real PDF input independently of Brigid.
        asset = self.root / "asset"
        asset.mkdir()
        (asset / "main.tex").write_text(r"\documentclass{article}\begin{document}PDF input retained.\end{document}")
        result = self.build(asset)
        self.assertEqual(result.returncode, 0, result.stdout[-2000:])
        source = self.root / "linked"
        cli.main(["new", "report", str(source), "--linked"])
        shutil.copy2(asset / "main.pdf", source / "figure.pdf")
        shutil.copy2(asset / "main.pdf", source / "attachment.pdf")
        (source / "main.tex").write_text(
            r"\documentclass[report]{brigid}\begin{document}"
            r"\includegraphics[width=2cm]{figure.pdf}\BrigidAppendPDF{attachment.pdf}\end{document}"
        )
        archive = source / "bundle.zip"
        self.assertEqual(cli.main(["zip", str(source), str(archive)]), 0)
        exported = self.root / "extracted"
        with zipfile.ZipFile(archive) as zf:
            zf.extractall(exported)
        shutil.rmtree(source)
        result = self.build(exported)
        self.assertEqual(result.returncode, 0, (result.stdout + result.stderr)[-3000:])
        log = (exported / "main.log").read_text(errors="replace")
        self.assertIn("figure.pdf", log)
        self.assertIn("attachment.pdf", log)
        self.assertTrue((exported / "main.pdf").is_file())


if __name__ == "__main__":
    unittest.main()
