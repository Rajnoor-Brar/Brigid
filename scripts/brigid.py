#!/usr/bin/env python3
"""Brigid LaTeX Template Suite CLI (zero-dependency Python 3 stdlib)."""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
CORE_DIR = ROOT_DIR / "core"
TEMPLATES_DIR = ROOT_DIR / "templates"
ASSETS_DIR = ROOT_DIR / "assets"

TEMPLATES = {
    "assignment": {"cls": "brigid", "desc": "Coursework & problem sets (compact header, solution/marks toggle)"},
    "report": {"cls": "brigid", "desc": "Technical/project report (cover page, abstract, acknowledgement, TOC)"},
    "thesis": {"cls": "brigid", "desc": "Multi-chapter thesis (declaration, certificate, LOF/LOT, nomenclature, appendices)"},
    "article": {"cls": "brigid", "desc": "Academic paper/chapter (banner header, framed abstract, twocolumn preprint option)"},
    "letter": {"cls": "brigid", "desc": "Formal/modern/minimal correspondence with signature & enclosures"},
    "notes": {"cls": "brigid", "desc": "Lecture study notes & multi-column formula cheat sheet"},
    "proposal": {"cls": "brigid", "desc": "Research proposal / SOP with executive summary & milestone schedule"},
    "poster": {"cls": "brigid-poster", "desc": "A0/A1/A2 conference poster with multi-column tcolorbox grid & QR badge"},
    "presentation": {"cls": "brigid-slides", "desc": "Metropolis 16:9 Beamer slides with theme presets & source footnotes"},
    "cv": {"cls": "brigid-cv", "desc": "Curriculum vitae (CormorantGaramond/Quattrocento on LuaLaTeX; pdfLaTeX fallback)"},
}

INSTITUTIONS = {
    "iit-mandi": {
        "university": "Indian Institute of Technology Mandi",
        "place": "Mandi, Himachal Pradesh",
        "logo": "iit-mandi.png",
        "institute": "Indian Institute of Technology Mandi",
    },
    "lpu": {
        "university": "Lovely Professional University",
        "place": "Phagwara, Punjab",
        "logo": "lpu.png",
        "institute": "Lovely Professional University",
    },
}

THEMES = ["classic", "navy", "crimson", "forest", "slate", "darkgray"]
FONTS = ["lmodern", "pagella", "charter", "termes"]
MODULES = ["code", "plots", "units", "algorithms", "draft"]

BUILD_ARTIFACTS = {
    ".aux", ".bbl", ".blg", ".fdb_latexmk", ".fls", ".lof", ".log",
    ".lot", ".nav", ".out", ".run.xml", ".snm", ".synctex.gz",
    ".toc", ".vrb", ".xdv", ".bcf",
}

PROJECT_STATE_DIRS = {".git", ".oleafly", "__pycache__", "_preview"}


def generated_pdfs(project_dir: Path) -> set[Path]:
    """Identify build PDFs while retaining PDFs recorded as source inputs."""
    project_dir = project_dir.resolve()
    outputs = set()
    inputs = set()
    # main.tex is the entry point supported by the CLI and bundled templates.
    if (project_dir / "main.tex").is_file():
        outputs.add(project_dir / "main.pdf")
    for recorder in project_dir.rglob("*.fls"):
        if any(part in PROJECT_STATE_DIRS for part in recorder.relative_to(project_dir).parts):
            continue
        if recorder.is_symlink():
            continue
        build_dir = project_dir
        for line in recorder.read_text(encoding="utf-8", errors="replace").splitlines():
            kind, _, value = line.partition(" ")
            if kind == "PWD":
                build_dir = Path(value)
            elif kind in {"INPUT", "OUTPUT"} and value.endswith(".pdf"):
                path = (build_dir / value).resolve()
                if path.is_relative_to(project_dir):
                    (inputs if kind == "INPUT" else outputs).add(path)
    return outputs - inputs


def is_build_artifact(path: Path, pdf_outputs: set[Path]) -> bool:
    return path.name.endswith(tuple(BUILD_ARTIFACTS)) or path.resolve() in pdf_outputs


def amalgamate_class(cls_name: str) -> str:
    """Inline all local brigid-*.sty packages into a single self-contained .cls string."""
    cls_path = CORE_DIR / f"{cls_name}.cls"
    if not cls_path.exists():
        raise FileNotFoundError(f"Class not found: {cls_path}")

    seen: set[str] = set()
    req_re = re.compile(r"^\\RequirePackage(?:\[[^\]]*\])?\{(brigid-[a-zA-Z0-9_-]+)\}\s*(?:%.*)?$")

    def expand_package(pkg: str) -> list[str]:
        if pkg in seen:
            return [f"% (already inlined {pkg}.sty)"]
        seen.add(pkg)
        pkg_path = CORE_DIR / f"{pkg}.sty"
        if not pkg_path.exists():
            raise FileNotFoundError(f"Core package not found: {pkg_path}")

        lines = [f"% >>> Begin amalgamated {pkg}.sty"]
        lines.append(f"\\@namedef{{ver@{pkg}.sty}}{{2026/12/09}}")
        for raw in pkg_path.read_text(encoding="utf-8").splitlines():
            stripped = raw.strip()
            if stripped.startswith(r"\NeedsTeXFormat") or stripped.startswith(r"\ProvidesPackage"):
                continue
            m = req_re.match(stripped)
            if m:
                lines.extend(expand_package(m.group(1)))
            else:
                lines.append(raw)
        lines.append(f"% <<< End amalgamated {pkg}.sty")
        return lines

    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out_lines = [
        f"% Brigid Amalgamated Class ({cls_name}.cls) — generated {timestamp}",
        "% Self-contained bundle for oleafly-cli, latexmk, tectonic, and Overleaf.",
    ]
    for raw in cls_path.read_text(encoding="utf-8").splitlines():
        m = req_re.match(raw.strip())
        if m:
            out_lines.extend(expand_package(m.group(1)))
        else:
            out_lines.append(raw)
    return "\n".join(out_lines) + "\n"


def detect_class_in_dir(project_dir: Path) -> str:
    """Detect which brigid class a project directory uses from main.tex."""
    main_tex = project_dir / "main.tex"
    if not main_tex.exists():
        raise FileNotFoundError(f"No main.tex found in {project_dir}")
    text = main_tex.read_text(encoding="utf-8")
    m = re.search(r"\\documentclass(?:\[[^\]]*\])?\{(brigid(?:-[a-zA-Z0-9_-]+)?)\}", text)
    if not m:
        raise ValueError(f"Could not detect a brigid documentclass in {main_tex}")
    return m.group(1)


def update_params_file(params_path: Path, updates: dict[str, str]) -> None:
    """Update or insert pgfkeys entries inside params.tex."""
    if not params_path.exists() or not updates:
        return
    text = params_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    applied: set[str] = set()

    for idx, line in enumerate(lines):
        for key, val in updates.items():
            pattern = re.compile(rf"^(\s*{re.escape(key)}\s*=\s*)\{{[^}}]*\}}(\s*,?.*)$")
            m = pattern.match(line)
            if m:
                lines[idx] = f"{m.group(1)}{{{val}}}{m.group(2)}"
                applied.add(key)

    remaining = {k: v for k, v in updates.items() if k not in applied}
    if remaining:
        # Insert before the closing brace of the first *Setup{...} block
        for idx in range(len(lines) - 1, -1, -1):
            if lines[idx].strip() == "}":
                insert_lines = []
                # Ensure previous non-comment line ends with comma
                for prev in range(idx - 1, -1, -1):
                    s = lines[prev].strip()
                    if s and not s.startswith("%"):
                        if not s.endswith(","):
                            # Insert comma before trailing inline comment if present
                            code_part, *comment_part = lines[prev].split("%", 1)
                            trailing = f" %{comment_part[0]}" if comment_part else ""
                            lines[prev] = code_part.rstrip() + "," + trailing
                        break
                for k, v in remaining.items():
                    insert_lines.append(f"  {k:<16} = {{{v}}},")
                if insert_lines:
                    insert_lines[-1] = insert_lines[-1].rstrip(",")
                lines[idx:idx] = insert_lines
                break

    params_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_latexmkrc(dest: Path, cls_name: str, linked: bool) -> None:
    """Write latexmkrc tailored to standalone or linked mode."""
    texinputs = "" if linked else "$ENV{'TEXINPUTS'} = './assets//:' . ($ENV{'TEXINPUTS'} // '');\n"
    if cls_name in ("brigid-cv", "brigid-slides"):
        body = (
            f"{texinputs}"
            "my $has_luaotfload = `kpsewhich luaotfload-main.lua 2>/dev/null`;\n"
            "chomp($has_luaotfload);\n"
            "$pdf_mode = ($has_luaotfload ne '') ? 4 : 1;\n"
            "$pdflatex = 'pdflatex -interaction=nonstopmode -shell-escape %O %S';\n"
            "$lualatex = 'lualatex -interaction=nonstopmode -shell-escape %O %S';\n"
        )
    else:
        body = (
            f"{texinputs}"
            "$pdf_mode = 1;\n"
            "$bibtex_use = 2;\n"
            "$pdflatex = 'pdflatex -interaction=nonstopmode -shell-escape %O %S';\n"
            "$lualatex = 'lualatex -interaction=nonstopmode -shell-escape %O %S';\n"
        )
    (dest / "latexmkrc").write_text(body, encoding="utf-8")


def write_project_json(dest: Path, name: str) -> None:
    """Write Oleafly project.json without requiring oleafly-cli at export time."""
    data = {
        "name": name,
        "main_doc": "main.tex",
        "engine": "latexmk",
        "color": "",
        "kind": "",
        "exports": [],
        "hidden": False,
        "forked_from": None,
        "checkpoints": {"mode": "engine_dependencies"},
    }
    (dest / "project.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def copy_assets_for_class(dest: Path, cls_name: str, *, overwrite: bool = True) -> None:
    """Copy needed logos or fonts into standalone project directory."""
    assets_dest = dest / "assets"
    assets_dest.mkdir(parents=True, exist_ok=True)
    if cls_name == "brigid-cv":
        for f in (ASSETS_DIR / "fonts").glob("*.ttf"):
            if overwrite or not (dest / f.name).exists():
                shutil.copy2(f, dest / f.name)
    else:
        for f in (ASSETS_DIR / "logos").iterdir():
            if f.is_file():
                if overwrite or not (assets_dest / f.name).exists():
                    shutil.copy2(f, assets_dest / f.name)


def ensure_standalone(project: Path, cls_name: str) -> None:
    """Fill missing bundled files while preserving existing class/config edits."""
    cls_file = project / f"{cls_name}.cls"
    if not cls_file.exists():
        cls_file.write_text(amalgamate_class(cls_name), encoding="utf-8")
    copy_assets_for_class(project, cls_name, overwrite=False)
    config = project / "latexmkrc"
    if not config.exists():
        write_latexmkrc(project, cls_name, linked=False)
    else:
        # Append, so a preceding user TEXINPUTS assignment cannot erase the
        # bundled asset path. Preserve custom engine/build commands verbatim.
        asset_path = "$ENV{'TEXINPUTS'} = './assets//:' . ($ENV{'TEXINPUTS'} // '');"
        text = config.read_text(encoding="utf-8")
        if asset_path not in text.splitlines():
            config.write_text(text + "\n# Brigid bundled assets\n" + asset_path + "\n", encoding="utf-8")


def stage_project(source: Path, destination: Path, out_zip: Path) -> None:
    """Copy shareable inputs; reject links that would copy external files."""
    pdf_outputs = generated_pdfs(source)

    def copy_directory(directory: Path, target: Path) -> None:
        target.mkdir()
        for path in sorted(directory.iterdir()):
            if path.name in PROJECT_STATE_DIRS or path.resolve() == out_zip:
                continue
            if is_build_artifact(path, pdf_outputs) or path.name == "project.json":
                continue
            if path.is_symlink():
                if not path.resolve().is_relative_to(source):
                    raise ValueError(f"External symlink cannot be bundled: {path}. Copy the intended input into the project first.")
                if path.is_dir():
                    raise ValueError(f"Directory symlink cannot be bundled: {path}. Use a regular project directory.")
            if path.is_dir():
                copy_directory(path, target / path.name)
            else:
                shutil.copy2(path, target / path.name)

    copy_directory(source, destination)


def cmd_list(_: argparse.Namespace) -> int:
    print("Templates:")
    for name, info in TEMPLATES.items():
        print(f"  {name:<14} ({info['cls']:<13}) {info['desc']}")
    print("\nThemes:      " + ", ".join(THEMES))
    print("Fonts:       " + ", ".join(FONTS))
    print("Modules:     " + ", ".join(MODULES))
    print("Institutions:" + " " + ", ".join(INSTITUTIONS.keys()))
    return 0


def cmd_install(args: argparse.Namespace) -> int:
    res = subprocess.run(["kpsewhich", "-var-value", "TEXMFHOME"], capture_output=True, text=True)
    texmf_home = Path(res.stdout.strip() or os.path.expanduser("~/texmf"))
    target = texmf_home / "tex" / "latex" / "brigid"
    target.mkdir(parents=True, exist_ok=True)

    for sub, src in [("core", CORE_DIR), ("assets", ASSETS_DIR)]:
        link = target / sub
        if link.is_symlink() or link.exists():
            if link.is_symlink():
                link.unlink()
            else:
                shutil.rmtree(link)
        link.symlink_to(src)
    print(f"Linked core & assets into {target}")

    if args.cli:
        bin_dir = Path.home() / ".local" / "bin"
        bin_dir.mkdir(parents=True, exist_ok=True)
        cli_link = bin_dir / "brigid"
        if cli_link.is_symlink() or cli_link.exists():
            cli_link.unlink()
        cli_link.symlink_to(ROOT_DIR / "scripts" / "brigid")
        print(f"Linked CLI into {cli_link}")
    return 0


def cmd_new(args: argparse.Namespace) -> int:
    tpl = args.template
    if tpl not in TEMPLATES:
        print(f"Error: Unknown template '{tpl}'. Run 'brigid list' to see options.", file=sys.stderr)
        return 1

    dest = Path(args.destination).resolve()
    if dest.exists():
        print(f"Error: Destination '{dest}' already exists.", file=sys.stderr)
        return 1

    src = TEMPLATES_DIR / tpl
    pdf_outputs = generated_pdfs(src)
    shutil.copytree(src, dest)

    # Clean any build artifacts or .oleafly state copied from template
    oleafly_dir = dest / ".oleafly"
    if oleafly_dir.exists():
        shutil.rmtree(oleafly_dir)
    for item in dest.rglob("*"):
        if item.is_file() and is_build_artifact(src / item.relative_to(dest), pdf_outputs):
            item.unlink()

    cls_name = TEMPLATES[tpl]["cls"]
    if not args.linked:
        (dest / f"{cls_name}.cls").write_text(amalgamate_class(cls_name), encoding="utf-8")
        copy_assets_for_class(dest, cls_name)

    write_latexmkrc(dest, cls_name, linked=args.linked)

    if args.no_oleafly:
        pj = dest / "project.json"
        if pj.exists():
            pj.unlink()
    else:
        write_project_json(dest, args.title or f"Brigid {tpl.capitalize()}")

    updates: dict[str, str] = {}
    if args.theme:
        updates["theme"] = args.theme
    if args.font and cls_name == "brigid":
        updates["font"] = args.font
    if args.title:
        updates["title"] = args.title
    if args.author:
        updates["author" if cls_name != "brigid-cv" else "name"] = args.author
    if args.author_id and cls_name == "brigid":
        updates["author id"] = args.author_id
    if args.bib and cls_name == "brigid":
        updates["bib engine"] = args.bib
    if args.modules and cls_name == "brigid":
        updates["modules"] = args.modules
    if args.institution:
        inst = INSTITUTIONS[args.institution]
        if cls_name == "brigid":
            updates["university"] = inst["university"]
            updates["place"] = inst["place"]
            updates["logo"] = inst["logo"]
        elif cls_name in ("brigid-slides", "brigid-poster"):
            updates["logo"] = inst["logo"]
            if cls_name == "brigid-slides":
                updates["institute"] = inst["institute"]

    update_params_file(dest / "params.tex", updates)

    mode_label = "linked (TEXMFHOME)" if args.linked else f"standalone (amalgamated {cls_name}.cls)"
    print(f"Created {mode_label} '{tpl}' project at: {dest}")
    return 0


def cmd_vendor(args: argparse.Namespace) -> int:
    proj = Path(args.directory).resolve()
    cls_name = detect_class_in_dir(proj)
    ensure_standalone(proj, cls_name)
    print(f"Vendored {cls_name}.cls and assets into: {proj}")
    return 0


def cmd_upgrade(args: argparse.Namespace) -> int:
    proj = Path(args.directory).resolve()
    cls_name = detect_class_in_dir(proj)
    cls_file = proj / f"{cls_name}.cls"
    cls_file.write_text(amalgamate_class(cls_name), encoding="utf-8")
    print(f"Upgraded {cls_file} from {CORE_DIR}")
    return 0


def cmd_zip(args: argparse.Namespace) -> int:
    target = args.source
    out_zip = Path(args.output).resolve()
    if out_zip.suffix.lower() != ".zip":
        raise ValueError("Archive output must have a .zip extension.")
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    if target in TEMPLATES:
        with tempfile.TemporaryDirectory() as tmp:
            export_dir = Path(tmp) / target
            ns = argparse.Namespace(
                template=target, destination=str(export_dir), linked=False,
                theme=None, font=None, title=None, author=None, author_id=None,
                bib=None, modules=None, institution=None, no_oleafly=True,
            )
            cmd_new(ns)
            _zip_directory(export_dir, out_zip)
    else:
        src_dir = Path(target).resolve()
        if not src_dir.is_dir():
            print(f"Error: '{target}' is neither a template name nor a directory.", file=sys.stderr)
            return 1
        cls_name = detect_class_in_dir(src_dir)
        with tempfile.TemporaryDirectory() as tmp:
            staged = Path(tmp) / "project"
            stage_project(src_dir, staged, out_zip)
            ensure_standalone(staged, cls_name)
            _zip_directory(staged, out_zip)

    print(f"Created bundle archive: {out_zip}")
    return 0


def _zip_directory(src_dir: Path, out_zip: Path) -> None:
    src_dir = src_dir.resolve()
    out_zip = out_zip.resolve()
    pdf_outputs = generated_pdfs(src_dir)
    # Snapshot before creating the temporary archive, and exclude even an old
    # destination archive located inside the source directory.
    files = []
    for path in sorted(src_dir.rglob("*")):
        rel = path.relative_to(src_dir)
        if any(part in PROJECT_STATE_DIRS for part in rel.parts):
            continue
        if path.resolve() == out_zip or not path.is_file():
            continue
        if is_build_artifact(path, pdf_outputs) or path.name == "project.json":
            continue
        files.append((path, rel))
    # Replace an existing archive only after its replacement is complete.
    with tempfile.TemporaryDirectory(dir=out_zip.parent, prefix=".brigid-zip-") as tmp:
        archive = Path(tmp) / "bundle.zip"
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for path, rel in files:
                zf.write(path, arcname=str(rel))
        os.replace(archive, out_zip)


def cmd_doctor(_: argparse.Namespace) -> int:
    binaries = ["pdflatex", "lualatex", "xelatex", "latexmk", "bibtex", "biber", "oleafly-cli", "inkscape", "pygmentize", "pdftoppm"]
    packages = ["tcolorbox.sty", "tcbposter.code.tex", "pgfplots.sty", "pgfplotstable.sty", "cleveref.sty", "svg.sty", "minted.sty", "siunitx.sty", "biblatex.sty", "algorithm.sty", "lineno.sty", "qrcode.sty", "luaotfload-main.lua"]

    print("Binaries:")
    for b in binaries:
        loc = shutil.which(b)
        status = f"PASS ({loc})" if loc else "WARN (missing)"
        print(f"  {b:<14} {status}")

    print("\nLaTeX Packages / Libraries:")
    for pkg in packages:
        res = subprocess.run(["kpsewhich", pkg], capture_output=True, text=True)
        loc = res.stdout.strip()
        status = "PASS" if loc else "WARN (missing — guarded fallback active)"
        print(f"  {pkg:<20} {status}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    targets = args.templates if args.templates else list(TEMPLATES.keys())
    failures = 0

    for tpl in targets:
        tpl_dir = TEMPLATES_DIR / tpl
        if not tpl_dir.is_dir():
            print(f"[FAIL] Unknown template: {tpl}", file=sys.stderr)
            failures += 1
            continue

        print(f"==> Checking {tpl}...")
        res = subprocess.run(
            ["latexmk", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
            cwd=tpl_dir,
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            print(f"[FAIL] {tpl} failed to compile:\n{res.stdout[-1200:]}\n{res.stderr}", file=sys.stderr)
            failures += 1
            continue

        log_path = tpl_dir / "main.log"
        if log_path.exists():
            log_text = log_path.read_text(encoding="utf-8", errors="replace")
            if re.search(r"(Undefined control sequence|Fatal error|There were undefined references)", log_text):
                print(f"[FAIL] {tpl} has undefined references or fatal errors in main.log", file=sys.stderr)
                failures += 1
                continue
            if args.strict and "Overfull \\hbox" in log_text:
                overfulls = [ln for ln in log_text.splitlines() if "Overfull \\hbox" in ln]
                print(f"[WARN] {tpl}: {len(overfulls)} overfull hbox line(s)")

        print(f"[PASS] {tpl}")

    if args.oleafly and shutil.which("oleafly-cli"):
        sample_checks = ["report", "poster", "notes", "proposal", "cv"]
        with tempfile.TemporaryDirectory() as tmp:
            for tpl in sample_checks:
                if args.templates and tpl not in args.templates:
                    continue
                export_dir = Path(tmp) / tpl
                cmd_new(argparse.Namespace(
                    template=tpl, destination=str(export_dir), linked=False,
                    theme=None, font=None, title=None, author=None, author_id=None,
                    bib=None, modules=None, institution=None, no_oleafly=False,
                ))
                res = subprocess.run(
                    ["oleafly-cli", "build", "-C", str(export_dir), "--quiet"],
                    capture_output=True, text=True,
                )
                if res.returncode != 0:
                    print(f"[FAIL] oleafly-cli build failed for exported {tpl}:\n{res.stdout}\n{res.stderr}", file=sys.stderr)
                    failures += 1
                else:
                    print(f"[PASS] oleafly-cli standalone build: {tpl}")

    return 1 if failures else 0


def cmd_gallery(args: argparse.Namespace) -> int:
    if not shutil.which("pdftoppm"):
        print("Error: pdftoppm is required to render gallery previews.", file=sys.stderr)
        return 1
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    for tpl in TEMPLATES:
        pdf = TEMPLATES_DIR / tpl / "main.pdf"
        if not pdf.exists():
            subprocess.run(["latexmk", "-interaction=nonstopmode", "-halt-on-error", "main.tex"], cwd=TEMPLATES_DIR / tpl, check=True)
        prefix = out_dir / tpl
        subprocess.run(["pdftoppm", "-png", "-r", "120", "-f", "1", "-l", "1", "-singlefile", str(pdf), str(prefix)], check=True)
        print(f"Rendered {prefix}.png")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="brigid", description="Brigid modular LaTeX suite CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List available templates, themes, fonts, and modules").set_defaults(func=cmd_list)

    p_inst = sub.add_parser("install", help="Link core & assets into TEXMFHOME (and optionally CLI to ~/.local/bin)")
    p_inst.add_argument("--cli", action="store_true", help="Also symlink brigid into ~/.local/bin/brigid")
    p_inst.set_defaults(func=cmd_install)

    p_new = sub.add_parser("new", help="Create an independent project directory outside Brigid")
    p_new.add_argument("template", choices=sorted(TEMPLATES.keys()))
    p_new.add_argument("destination")
    p_new.add_argument("--linked", action="store_true", help="Use TEXMFHOME instead of bundling amalgamated .cls")
    p_new.add_argument("--theme", choices=THEMES)
    p_new.add_argument("--font", choices=FONTS)
    p_new.add_argument("--institution", choices=sorted(INSTITUTIONS.keys()))
    p_new.add_argument("--title")
    p_new.add_argument("--author")
    p_new.add_argument("--author-id")
    p_new.add_argument("--bib", choices=["natbib", "biblatex"])
    p_new.add_argument("--modules", help="Comma-separated list: code,plots,units,algorithms,draft")
    p_new.add_argument("--no-oleafly", action="store_true", help="Skip generating Oleafly project.json")
    p_new.set_defaults(func=cmd_new)

    p_vendor = sub.add_parser("vendor", help="Convert a --linked project into a self-contained project")
    p_vendor.add_argument("directory", nargs="?", default=".")
    p_vendor.set_defaults(func=cmd_vendor)

    p_up = sub.add_parser("upgrade", help="Refresh amalgamated brigid*.cls in a standalone project")
    p_up.add_argument("directory", nargs="?", default=".")
    p_up.set_defaults(func=cmd_upgrade)

    p_zip = sub.add_parser("zip", help="Package a template or project directory as an Overleaf-ready .zip")
    p_zip.add_argument("source", help="Template name or project directory path")
    p_zip.add_argument("output", help="Destination .zip file path")
    p_zip.set_defaults(func=cmd_zip)

    sub.add_parser("doctor", help="Check installed LaTeX engines, tools, and packages").set_defaults(func=cmd_doctor)

    p_chk = sub.add_parser("check", help="Locally compile templates and audit logs")
    p_chk.add_argument("templates", nargs="*", help="Subset of templates to check (default: all)")
    p_chk.add_argument("--strict", action="store_true", help="Report overfull hbox warnings")
    p_chk.add_argument("--oleafly", action="store_true", help="Also verify standalone oleafly-cli builds")
    p_chk.set_defaults(func=cmd_check)

    p_gal = sub.add_parser("gallery", help="Render page-1 PNG previews for templates")
    p_gal.add_argument("--out", default=str(ROOT_DIR / "docs" / "gallery"))
    p_gal.set_defaults(func=cmd_gallery)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
