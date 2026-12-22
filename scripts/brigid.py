#!/usr/bin/env python3
"""Brigid LaTeX Template Suite CLI (zero-dependency Python 3 stdlib)."""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

if __package__:
    from . import project_state
else:
    import project_state

ROOT_DIR = Path(__file__).resolve().parent.parent
CORE_DIR = ROOT_DIR / "core"
TEMPLATES_DIR = ROOT_DIR / "templates"
ASSETS_DIR = ROOT_DIR / "assets"

VERSION = (ROOT_DIR / "VERSION").read_text(encoding="utf-8").strip()
CAPABILITIES = json.loads((ROOT_DIR / "capabilities.json").read_text(encoding="utf-8"))
TEMPLATES = CAPABILITIES["templates"]
CLASS_CAPABILITIES = CAPABILITIES["classes"]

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

CLASS_THEMES = {name: spec["themes"] for name, spec in CLASS_CAPABILITIES.items()}
THEMES = sorted({theme for themes in CLASS_THEMES.values() for theme in themes})
FONTS = CAPABILITIES["fonts"]
MODULES = CAPABILITIES["modules"]

BUILD_ARTIFACTS = {
    ".aux", ".bbl", ".blg", ".fdb_latexmk", ".fls", ".lof", ".log",
    ".lot", ".nav", ".out", ".run.xml", ".snm", ".synctex.gz",
    ".toc", ".vrb", ".xdv", ".bcf",
}

PROJECT_STATE_DIRS = {".git", ".oleafly", "__pycache__", "_preview", project_state.TRANSACTION}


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
        package_text = pkg_path.read_text(encoding="utf-8")
        version = re.search(r"(?m)^\\ProvidesPackage\{[^}]+\}\[([^\]]+)\]", package_text)
        lines.append(f"\\@namedef{{ver@{pkg}.sty}}{{{version.group(1) if version else ''}}}")
        for raw in package_text.splitlines():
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

    out_lines = [
        f"% Brigid Amalgamated Class ({cls_name}.cls) — version {VERSION}",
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
    """Append creation overrides without rewriting the template's TeX values."""
    if not params_path.exists() or not updates:
        return
    text = params_path.read_text(encoding="utf-8")
    setup = re.search(r"(?m)^\s*\\(Brigid(?:CV|Poster|Slide)?Setup)\s*\{", text)
    if not setup:
        raise ValueError(f"No supported Brigid setup block in {params_path}")
    entries = ",\n".join(f"  {key:<16} = {{{value}}}" for key, value in updates.items())
    params_path.write_text(
        text.rstrip() + "\n\n% CLI creation overrides (edit these values to customize)\n"
        + "\\" + setup.group(1) + "{\n" + entries + "\n}\n", encoding="utf-8"
    )


def validate_new_options(args: argparse.Namespace) -> None:
    cls_name = TEMPLATES[args.template]["cls"]
    if args.theme and args.theme not in CLASS_THEMES[cls_name]:
        raise ValueError(f"Theme '{args.theme}' is not supported by {args.template}; choose {', '.join(CLASS_THEMES[cls_name])}.")
    supported = CLASS_CAPABILITIES[cls_name]["creation_options"]
    options = ("font", "author_id", "bib", "bib_style", "modules", "module_profile", "title", "institution")
    unsupported = [name for name in options if getattr(args, name, None) is not None and name not in supported]
    if unsupported:
        flags = ", ".join("--" + name.replace("_", "-") for name in unsupported)
        hint = " Use --author to set a CV name." if cls_name == "brigid-cv" else ""
        raise ValueError(f"{args.template} does not support {flags}.{hint}")
    if args.modules is not None:
        modules = [part.strip() for part in args.modules.split(",") if part.strip()]
        unknown = sorted(set(modules) - set(MODULES))
        if unknown:
            raise ValueError(f"Unknown modules: {', '.join(unknown)}. Choose {', '.join(MODULES)}.")
        args.modules = ",".join(dict.fromkeys(modules))
    style = getattr(args, "bib_style", None)
    if style and not re.fullmatch(r"[A-Za-z0-9_-]+", style):
        raise ValueError("Bibliography style must be a style name without a file extension or path.")
    if style and shutil.which("kpsewhich"):
        engine = args.bib or "natbib"
        expected, other = ("bbx", "bst") if engine == "biblatex" else ("bst", "bbx")
        found = subprocess.run(["kpsewhich", f"{style}.{expected}"], capture_output=True, text=True)
        if not found.stdout.strip():
            incompatible = subprocess.run(["kpsewhich", f"{style}.{other}"], capture_output=True, text=True)
            if incompatible.stdout.strip():
                raise ValueError(f"Style '{style}' is installed for the other bibliography engine, not {engine}. Choose a {expected} style or omit --bib-style.")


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


def library_files(cls_name: str, *, linked: bool = False) -> dict[str, bytes]:
    """The only files an upgrade may manage; never includes author content."""
    if cls_name not in CLASS_CAPABILITIES:
        raise ValueError(f"Unsupported Brigid class: {cls_name}")
    with tempfile.TemporaryDirectory(prefix="brigid-library-") as tmp:
        directory = Path(tmp)
        write_latexmkrc(directory, cls_name, linked=linked)
        files = {"latexmkrc": (directory / "latexmkrc").read_bytes()}
    if not linked:
        files[f"{cls_name}.cls"] = amalgamate_class(cls_name).encode("utf-8")
        if cls_name == "brigid-cv":
            files.update({path.name: path.read_bytes() for path in sorted((ASSETS_DIR / "fonts").glob("*.ttf"))})
        else:
            files.update({f"assets/{path.name}": path.read_bytes() for path in sorted((ASSETS_DIR / "logos").iterdir()) if path.is_file()})
    return files


def source_digest(files: dict[str, bytes]) -> str:
    inventory = {name: project_state.digest(content) for name, content in files.items()}
    return project_state.digest(project_state.encode_manifest(inventory))


def manifest_data(cls_name: str, mode: str, template: str | None, files: dict[str, bytes], managed: dict) -> dict:
    return {
        "schema_version": 1, "class": cls_name, "mode": mode, "template": template,
        "last_tool_version": VERSION, "library_digest": source_digest(files),
        "managed_files": managed,
    }


def record_project(project: Path, cls_name: str, *, mode: str, template: str | None = None,
                   candidates: dict[str, bytes] | None = None, newly_owned: set[str] | None = None) -> None:
    files = candidates if candidates is not None else library_files(cls_name)
    allowed = set(library_files(cls_name)) if mode == "linked" else set(files)
    previous = project_state.read_manifest(project, allowed)
    if previous and previous["class"] != cls_name:
        raise ValueError("Manifest class does not match main.tex; no ownership changes were made.")
    managed = dict(previous["managed_files"]) if previous else {}
    for name, content in files.items():
        path = project_state.project_path(project, name)
        if path.is_file() and (path.read_bytes() == content or name in (newly_owned or set())):
            managed[name] = project_state.digest(path.read_bytes())
    data = manifest_data(cls_name, mode, template or (previous or {}).get("template"), files, managed)
    project_state.atomic_write(project / project_state.MANIFEST, project_state.encode_manifest(data))


def ensure_standalone(project: Path, cls_name: str) -> None:
    """Fill missing bundled files while preserving existing class/config edits."""
    candidates = library_files(cls_name)
    previous = project_state.read_manifest(project, set(candidates))
    if previous and previous["class"] != cls_name:
        raise ValueError("Manifest class does not match main.tex.")
    if project_state.project_path(project, project_state.TRANSACTION).exists():
        raise ValueError("An interrupted upgrade exists; run upgrade --rollback first.")
    # Check every managed location before creating anything (including parent links).
    for name in candidates:
        path = project_state.project_path(project, name)
        if path.exists() and not path.is_file():
            raise ValueError(f"Managed location is not a regular file: {path}")
    config = project / "latexmkrc"
    previous_config = project_state.digest(config.read_bytes()) if config.exists() else None
    known_config = (previous or {}).get("managed_files", {}).get("latexmkrc")
    newly_owned = set()
    cls_file = project / f"{cls_name}.cls"
    if not cls_file.exists():
        cls_file.write_text(amalgamate_class(cls_name), encoding="utf-8")
    copy_assets_for_class(project, cls_name, overwrite=False)
    if not config.exists():
        write_latexmkrc(project, cls_name, linked=False)
    else:
        # Append, so a preceding user TEXINPUTS assignment cannot erase the
        # bundled asset path. Preserve custom engine/build commands verbatim.
        asset_path = "$ENV{'TEXINPUTS'} = './assets//:' . ($ENV{'TEXINPUTS'} // '');"
        text = config.read_text(encoding="utf-8")
        if asset_path not in text.splitlines():
            project_state.atomic_write(config, (text + "\n# Brigid bundled assets\n" + asset_path + "\n").encode("utf-8"))
            if known_config is not None and known_config == previous_config:
                newly_owned.add("latexmkrc")
    record_project(project, cls_name, mode="standalone", candidates=candidates, newly_owned=newly_owned)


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


def cmd_list(args: argparse.Namespace) -> int:
    if args.json:
        print(json.dumps({"version": VERSION, **CAPABILITIES}, indent=2))
        return 0
    print("Templates:")
    for name, info in TEMPLATES.items():
        print(f"  {name:<14} ({info['cls']:<13}) {info['desc']}")
    print("\nThemes:      " + ", ".join(THEMES))
    print("Fonts:       " + ", ".join(FONTS))
    print("Modules:     " + ", ".join(MODULES))
    print("Institutions:" + " " + ", ".join(INSTITUTIONS.keys()))
    return 0


def cmd_install(args: argparse.Namespace) -> int:
    if not shutil.which("kpsewhich"):
        raise ValueError("kpsewhich is missing. Install a TeX distribution before running brigid install.")
    res = subprocess.run(["kpsewhich", "-var-value", "TEXMFHOME"], capture_output=True, text=True)
    if res.returncode or not res.stdout.strip():
        raise ValueError("Could not determine TEXMFHOME with kpsewhich; check your TeX installation.")
    texmf_home = Path(res.stdout.strip()).expanduser()
    if not texmf_home.is_absolute():
        raise ValueError(f"TEXMFHOME must be an absolute path: {texmf_home}")
    target = texmf_home / "tex" / "latex" / "brigid"
    if target.is_symlink():
        raise ValueError(f"Refusing to install through an unmanaged symlink: {target}")
    links = [(target / "core", CORE_DIR), (target / "assets", ASSETS_DIR)]
    if args.cli:
        links.append((Path.home() / ".local" / "bin" / "brigid", ROOT_DIR / "scripts" / "brigid"))
    # Check every target first, so a CLI collision cannot leave a partial install.
    for link, src in links:
        if link.is_symlink() and link.resolve() == src.resolve():
            continue
        if link.exists() or link.is_symlink():
            raise ValueError(f"Refusing to replace unmanaged installation target: {link}. Move it aside explicitly before installing.")
    for link, src in links:
        if not link.is_symlink():
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(src)
        print(f"Linked {link} -> {src}")
    return 0


def cmd_new(args: argparse.Namespace) -> int:
    tpl = args.template
    if tpl not in TEMPLATES:
        print(f"Error: Unknown template '{tpl}'. Run 'brigid list' to see options.", file=sys.stderr)
        return 1

    validate_new_options(args)

    requested = Path(args.destination).expanduser()
    if requested.is_symlink():
        raise ValueError(f"Destination is an existing symlink: {requested}")
    dest = requested.resolve()
    if dest.exists() or dest.is_symlink():
        print(f"Error: Destination '{dest}' already exists.", file=sys.stderr)
        return 1

    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".brigid-new-") as tmp:
        staged = Path(tmp) / "project"
        populate_new_project(args, staged)
        if dest.exists():
            raise ValueError(f"Destination appeared during creation: {dest}")
        staged.rename(dest)

    cls_name = TEMPLATES[tpl]["cls"]
    mode_label = "linked (TEXMFHOME)" if args.linked else f"standalone (amalgamated {cls_name}.cls)"
    print(f"Created {mode_label} '{tpl}' project at: {dest}")
    return 0


def populate_new_project(args: argparse.Namespace, dest: Path) -> None:
    tpl = args.template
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
        author_key = CLASS_CAPABILITIES[cls_name]["author_key"]
        updates[author_key] = args.author
    if args.author_id and cls_name == "brigid":
        updates["author id"] = args.author_id
    if args.bib and cls_name == "brigid":
        updates["bib engine"] = args.bib
        # Do not inherit a template's explicit style from the other engine.
        updates["bib style"] = ""
    if getattr(args, "bib_style", None):
        updates["bib style"] = args.bib_style
    if args.modules is not None and cls_name == "brigid":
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

    if getattr(args, "module_profile", None):
        updates["module profile"] = args.module_profile
    update_params_file(dest / "params.tex", updates)
    record_project(dest, cls_name, mode="linked" if args.linked else "standalone",
                   template=tpl, candidates=library_files(cls_name, linked=args.linked))


def cmd_vendor(args: argparse.Namespace) -> int:
    proj = Path(args.directory).resolve()
    cls_name = detect_class_in_dir(proj)
    ensure_standalone(proj, cls_name)
    print(f"Vendored {cls_name}.cls and assets into: {proj}")
    return 0


def cmd_upgrade(args: argparse.Namespace) -> int:
    if args.rollback and (args.dry_run or args.diff):
        raise ValueError("--rollback cannot be combined with --dry-run or --diff.")
    proj = Path(args.directory).resolve()
    cls_name = detect_class_in_dir(proj)
    files = library_files(cls_name)
    if args.rollback:
        project_state.rollback(proj, set(files))
        print(f"Restored files from interrupted upgrade: {proj}")
        return 0
    if project_state.project_path(proj, project_state.TRANSACTION).exists():
        raise ValueError("An interrupted upgrade exists. Run upgrade --rollback first.")
    manifest_path = project_state.project_path(proj, project_state.MANIFEST)
    manifest_before = manifest_path.read_bytes() if manifest_path.is_file() else None
    manifest = project_state.read_manifest(proj, set(files))
    if not manifest:
        raise ValueError("No Brigid ownership manifest. Run vendor to record known files; custom files will remain unowned.")
    if manifest["class"] != cls_name:
        raise ValueError("Manifest class does not match main.tex.")
    if manifest["mode"] == "linked":
        raise ValueError("Linked projects use TEXMFHOME. Run vendor before upgrading bundled files.")
    managed = dict(manifest["managed_files"])
    expected_files = {project_state.MANIFEST: project_state.digest(manifest_before) if manifest_before is not None else None}
    changes = {}
    conflicts = []
    for name, content in sorted(files.items()):
        path = project_state.project_path(proj, name)
        before = managed.get(name)
        current = path.read_bytes() if path.is_file() else None
        current_digest = project_state.digest(current) if current is not None else None
        expected_files[name] = current_digest
        expected = project_state.digest(content)
        if path.exists() and not path.is_file():
            status = "CONFLICT (not a regular file)"
        elif current_digest == expected:
            status = "UNCHANGED"
            managed[name] = expected
        elif before is not None and current_digest == before:
            status = "UPDATE"
            changes[name] = content
            managed[name] = expected
        elif current is None and before is None:
            status = "ADD"
            changes[name] = content
            managed[name] = expected
        elif before == expected and current is not None:
            status = "PRESERVE (local edit; no upstream change)"
        else:
            status = "CONFLICT (locally modified, deleted, or unowned)"
        print(f"{status}: {name}")
        if status.startswith("CONFLICT"):
            conflicts.append(name)
        if args.diff and current != content:
            try:
                old_lines = (current or b"").decode("utf-8").splitlines(keepends=True)
                new_lines = content.decode("utf-8").splitlines(keepends=True)
                print("".join(difflib.unified_diff(old_lines, new_lines, fromfile=name, tofile=f"{name} (upstream)")), end="")
            except UnicodeDecodeError:
                print(f"Binary file differs: {name}")
    if cls_name == "brigid":
        print("Compatibility: older documents may need module profile=legacy, or explicit modules={code,plots} in params.tex.")
    if conflicts:
        print("Upgrade stopped before writing files. Review --dry-run --diff, merge local changes manually, then retry.")
        return 1
    data = manifest_data(cls_name, "standalone", manifest.get("template"), files, managed)
    encoded = project_state.encode_manifest(data)
    if manifest_before != encoded:
        changes[project_state.MANIFEST] = encoded
    if args.dry_run:
        print(f"Preview: {len(changes)} file(s) would change. No files written.")
        return 0
    if changes:
        project_state.update_files(proj, changes, set(files), expected=expected_files)
    print(f"Upgrade complete: {len(changes)} file(s) changed in {proj}")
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
            _zip_directory(export_dir, out_zip, filter_pdf_outputs=False)
    else:
        src_dir = Path(target).resolve()
        if not src_dir.is_dir():
            print(f"Error: '{target}' is neither a template name nor a directory.", file=sys.stderr)
            return 1
        cls_name = detect_class_in_dir(src_dir)
        if project_state.project_path(src_dir, project_state.TRANSACTION).exists():
            raise ValueError("An interrupted upgrade exists; run upgrade --rollback before exporting.")
        with tempfile.TemporaryDirectory() as tmp:
            staged = Path(tmp) / "project"
            stage_project(src_dir, staged, out_zip)
            ensure_standalone(staged, cls_name)
            _zip_directory(staged, out_zip, filter_pdf_outputs=False)

    print(f"Created bundle archive: {out_zip}")
    return 0


def _zip_directory(src_dir: Path, out_zip: Path, *, filter_pdf_outputs: bool = True) -> None:
    src_dir = src_dir.resolve()
    out_zip = out_zip.resolve()
    # Staging already filtered PDFs using the original recorder files. Do not
    # guess again after those recorder files have been removed.
    pdf_outputs = generated_pdfs(src_dir) if filter_pdf_outputs else set()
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
                info = zipfile.ZipInfo(str(rel), date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = ((0o100755 if path.stat().st_mode & 0o111 else 0o100644) << 16)
                zf.writestr(info, path.read_bytes())
        os.replace(archive, out_zip)


def cmd_doctor(_: argparse.Namespace) -> int:
    binaries = ["kpsewhich", "pdflatex", "lualatex", "xelatex", "latexmk", "bibtex", "biber", "oleafly-cli", "inkscape", "pygmentize", "pdftoppm"]
    packages = ["tcolorbox.sty", "tcbposter.code.tex", "pgfplots.sty", "pgfplotstable.sty", "cleveref.sty", "svg.sty", "minted.sty", "siunitx.sty", "biblatex.sty", "algorithm.sty", "lineno.sty", "qrcode.sty", "luaotfload-main.lua"]

    print("Binaries:")
    for b in binaries:
        loc = shutil.which(b)
        status = f"PASS ({loc})" if loc else "WARN (missing)"
        print(f"  {b:<14} {status}")

    print("\nLaTeX Packages / Libraries:")
    if not shutil.which("kpsewhich"):
        print("  SKIP: package checks require kpsewhich. Install a TeX distribution and retry.")
        return 1
    for pkg in packages:
        res = subprocess.run(["kpsewhich", pkg], capture_output=True, text=True)
        loc = res.stdout.strip()
        status = "PASS" if loc else "WARN (missing; documents using this feature may fail)"
        print(f"  {pkg:<20} {status}")
    return 0


def audit_build_log(project: Path, strict: bool) -> list[str]:
    log_path = project / "main.log"
    if not log_path.exists():
        return ["main.log was not produced"]
    text = log_path.read_text(encoding="utf-8", errors="replace")
    errors = []
    if re.search(r"Undefined control sequence|Fatal error|There were undefined (?:references|citations)|(?:Citation|Reference)[^\n]*undefined|Missing character:", text):
        errors.append("undefined references/citations, missing characters, or LaTeX errors")
    overfulls = [line for line in text.splitlines() if "Overfull " in line]
    if overfulls:
        print(f"[{'FAIL' if strict else 'WARN'}] {project.name}: {len(overfulls)} overfull box warning(s)")
        if strict:
            errors.append("overfull boxes in strict mode")
    return errors


def cmd_check(args: argparse.Namespace) -> int:
    targets = list(dict.fromkeys(args.templates or TEMPLATES))
    failures = passed = skipped = 0
    valid_targets = []
    for tpl in targets:
        if tpl not in TEMPLATES:
            print(f"[FAIL] Unknown template: {tpl}")
            failures += 1
        else:
            valid_targets.append(tpl)
    if not shutil.which("latexmk"):
        print("[FAIL] latexmk is missing. Install latexmk and a TeX distribution before running checks.")
        print(f"Summary: 0 passed, {failures + 1} failed, {len(valid_targets)} skipped")
        return 1
    oleafly = shutil.which("oleafly-cli") if args.oleafly else None
    if args.oleafly and not oleafly:
        skipped = len(valid_targets)
        print(f"[SKIP] {skipped} requested Oleafly checks: oleafly-cli is missing. Install it or omit --oleafly.")

    with tempfile.TemporaryDirectory(prefix="brigid-check-") as tmp:
        root = Path(tmp)
        env = os.environ.copy()
        env.update(TEXMFHOME=str(root / "empty-texmf"), TEXINPUTS="", BIBINPUTS="")
        for tpl in valid_targets:
            print(f"==> Checking standalone export: {tpl}...", flush=True)
            source = root / (tpl + "-source")
            cmd_new(argparse.Namespace(
                template=tpl, destination=str(source), linked=True,
                theme=None, font=None, title=None, author=None, author_id=None,
                bib=None, modules=None, institution=None, no_oleafly=False,
            ))
            archive = root / (tpl + ".zip")
            cmd_zip(argparse.Namespace(source=str(source), output=str(archive)))
            project = root / tpl
            with zipfile.ZipFile(archive) as zf:
                zf.extractall(project)
            # Keep integration input free of latexmk output and cached state.
            integration = root / (tpl + "-oleafly")
            if oleafly:
                shutil.copytree(project, integration)
                write_project_json(integration, f"Brigid {tpl}")
            shutil.rmtree(source)
            res = subprocess.run(
                ["latexmk", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
                cwd=project, env=env, capture_output=True, text=True,
            )
            problems = audit_build_log(project, args.strict)
            if res.returncode or problems:
                print(f"[FAIL] {tpl}: {'; '.join(problems) or 'compiler returned an error'}\n{res.stdout[-1500:]}\n{res.stderr}")
                failures += 1
            else:
                print(f"[PASS] standalone archive build: {tpl}")
                passed += 1
            if oleafly:
                res = subprocess.run(
                    [oleafly, "--json", "--no-input", "-C", str(integration), "build", "--offline"],
                    env=env, capture_output=True, text=True,
                )
                try:
                    result = json.loads(res.stdout)
                except json.JSONDecodeError:
                    result = {"ok": False, "error": {"message": "Invalid JSON result", "hint": res.stdout[-1000:]}}
                build = result.get("build", {})
                errors = [item for item in build.get("errors", []) if item.get("kind") == "error"]
                if res.returncode or not result.get("ok") or not build.get("ok") or errors:
                    error = result.get("error", {})
                    print(f"[FAIL] Oleafly {tpl}: {error.get('code', 'build')} {error.get('message', '')} {error.get('hint', '')}\n{res.stderr}")
                    for item in errors[:3]:
                        print(f"  {item.get('file', '')}: {item.get('message', '')}")
                        for hint in item.get("hints", []):
                            print(f"  Hint: {hint}")
                    failures += 1
                else:
                    print(f"[PASS] Oleafly standalone build: {tpl}")
                    passed += 1
    print(f"Summary: {passed} passed, {failures} failed, {skipped} skipped")
    return 1 if failures or skipped else 0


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
    parser.add_argument("--version", action="version", version=f"Brigid {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List template capabilities")
    p_list.add_argument("--json", action="store_true", help="Print the versioned capability registry")
    p_list.set_defaults(func=cmd_list)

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
    p_new.add_argument("--bib-style", help="Style name for the selected engine (default: unsrtnat for natbib, numeric for biblatex)")
    p_new.add_argument("--modules", help="Comma-separated list: code,plots,units,algorithms,draft")
    p_new.add_argument("--module-profile", choices=CAPABILITIES["module_profiles"], help="Explicit modules (default) or legacy implicit code/plots")
    p_new.add_argument("--no-oleafly", action="store_true", help="Skip generating Oleafly project.json")
    p_new.set_defaults(func=cmd_new)

    p_vendor = sub.add_parser("vendor", help="Convert a --linked project into a self-contained project")
    p_vendor.add_argument("directory", nargs="?", default=".")
    p_vendor.set_defaults(func=cmd_vendor)

    p_up = sub.add_parser("upgrade", help="Refresh amalgamated brigid*.cls in a standalone project")
    p_up.add_argument("directory", nargs="?", default=".")
    p_up.add_argument("--dry-run", action="store_true", help="Preview changes without writing files")
    p_up.add_argument("--diff", action="store_true", help="Show text differences against upstream library files")
    p_up.add_argument("--rollback", action="store_true", help="Restore an interrupted upgrade after verifying no newer edits exist")
    p_up.set_defaults(func=cmd_upgrade)

    p_zip = sub.add_parser("zip", help="Package a template or project directory as an Overleaf-ready .zip")
    p_zip.add_argument("source", help="Template name or project directory path")
    p_zip.add_argument("output", help="Destination .zip file path")
    p_zip.set_defaults(func=cmd_zip)

    sub.add_parser("doctor", help="Check installed LaTeX engines, tools, and packages").set_defaults(func=cmd_doctor)

    p_chk = sub.add_parser("check", help="Compile isolated standalone archives and audit logs")
    p_chk.add_argument("templates", nargs="*", help="Subset of templates to check (default: all)")
    p_chk.add_argument("--strict", action="store_true", help="Fail on overfull box warnings")
    p_chk.add_argument("--oleafly", action="store_true", help="Also verify standalone oleafly-cli builds")
    p_chk.set_defaults(func=cmd_check)

    p_gal = sub.add_parser("gallery", help="Render page-1 PNG previews for templates")
    p_gal.add_argument("--out", default=str(ROOT_DIR / "docs" / "gallery"))
    p_gal.set_defaults(func=cmd_gallery)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
