"""Regression checks for ownership, portable manifests, and safe upgrades."""

import contextlib
import io
import json
import stat
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from scripts import brigid as cli


class TestProjectLifecycle(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = self.root / "project"

    def create(self, *options: str) -> None:
        self.assertEqual(cli.main(["new", "report", str(self.project), *options]), 0)

    def snapshot(self, root: Path | None = None) -> dict:
        directory = root or self.project
        return {str(path.relative_to(directory)): path.read_bytes()
                for path in directory.rglob("*") if path.is_file()}

    def test_creation_records_library_files_but_never_author_content(self) -> None:
        self.create()
        manifest = json.loads((self.project / ".brigid.json").read_text())
        self.assertEqual(manifest["schema_version"], 1)
        self.assertEqual(manifest["template"], "report")
        self.assertEqual(manifest["mode"], "standalone")
        self.assertIn("brigid.cls", manifest["managed_files"])
        self.assertIn("assets/iit-mandi.png", manifest["managed_files"])
        self.assertIn("latexmkrc", manifest["managed_files"])
        for name in ("main.tex", "params.tex", "references.bib", "project.json"):
            self.assertNotIn(name, manifest["managed_files"])

    def test_clean_upgrade_preview_then_apply_preserves_authored_files(self) -> None:
        self.create()
        original = (self.project / "brigid.cls").read_text()
        (self.project / "params.tex").write_text("% author custom configuration")
        before = self.snapshot()
        with mock.patch.object(cli, "amalgamate_class", return_value=original + "% upstream update\n"):
            self.assertEqual(cli.main(["upgrade", str(self.project), "--dry-run", "--diff"]), 0)
            self.assertEqual(self.snapshot(), before)
            self.assertEqual(cli.main(["upgrade", str(self.project)]), 0)
        self.assertTrue((self.project / "brigid.cls").read_text().endswith("% upstream update\n"))
        self.assertEqual((self.project / "params.tex").read_text(), "% author custom configuration")
        self.assertFalse((self.project / ".brigid-upgrade.json").exists())

    def test_conflict_stops_every_file_before_writing(self) -> None:
        self.create()
        original = (self.project / "brigid.cls").read_text()
        (self.project / "brigid.cls").write_text(original + "% local edit\n")
        before = self.snapshot()
        with mock.patch.object(cli, "amalgamate_class", return_value=original + "% upstream update\n"):
            self.assertEqual(cli.main(["upgrade", str(self.project)]), 1)
        self.assertEqual(self.snapshot(), before)

    def test_edit_between_preflight_and_transaction_is_preserved(self) -> None:
        self.create()
        original = (self.project / "brigid.cls").read_text()
        apply_changes = cli.project_state.update_files

        def edit_then_apply(project, changes, allowed, **kwargs):
            (project / "brigid.cls").write_text(original + "% concurrent local edit\n")
            return apply_changes(project, changes, allowed, **kwargs)

        with mock.patch.object(cli, "amalgamate_class", return_value=original + "% upstream update\n"), mock.patch.object(cli.project_state, "update_files", side_effect=edit_then_apply), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["upgrade", str(self.project)]), 1)
        self.assertTrue((self.project / "brigid.cls").read_text().endswith("% concurrent local edit\n"))
        self.assertFalse((self.project / ".brigid-upgrade").exists())

    def test_manifest_edit_between_preflight_and_transaction_is_preserved(self) -> None:
        self.create()
        original = (self.project / "brigid.cls").read_text()
        apply_changes = cli.project_state.update_files
        before = self.snapshot()

        def edit_then_apply(project, changes, allowed, **kwargs):
            (project / ".brigid.json").write_bytes(before[".brigid.json"] + b"\n")
            return apply_changes(project, changes, allowed, **kwargs)

        with mock.patch.object(cli, "amalgamate_class", return_value=original + "% upstream update\n"), mock.patch.object(cli.project_state, "update_files", side_effect=edit_then_apply), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["upgrade", str(self.project)]), 1)
        self.assertEqual((self.project / "brigid.cls").read_bytes(), before["brigid.cls"])
        self.assertEqual((self.project / ".brigid.json").read_bytes(), before[".brigid.json"] + b"\n")

    def test_retired_managed_asset_is_retained_through_upgrade_and_export(self) -> None:
        self.create()
        original = (self.project / "brigid.cls").read_text()
        candidates = cli.library_files("brigid")
        del candidates["assets/lpu.png"]
        candidates["brigid.cls"] = (original + "% upstream update\n").encode()
        retained = (self.project / "assets/lpu.png").read_bytes()
        with mock.patch.object(cli, "library_files", return_value=candidates):
            self.assertEqual(cli.main(["upgrade", str(self.project)]), 0)
            self.assertEqual(cli.main(["vendor", str(self.project)]), 0)
            archive = self.root / "retired.zip"
            self.assertEqual(cli.main(["zip", str(self.project), str(archive)]), 0)
        self.assertEqual((self.project / "assets/lpu.png").read_bytes(), retained)
        with zipfile.ZipFile(archive) as zf:
            self.assertEqual(zf.read("assets/lpu.png"), retained)
            self.assertIn("assets/lpu.png", json.loads(zf.read(".brigid.json"))["managed_files"])

    def test_atomic_replacement_keeps_shared_file_permissions(self) -> None:
        target = self.root / "shared.cls"
        target.write_bytes(b"before")
        target.chmod(0o640)
        cli.project_state.atomic_write(target, b"after")
        self.assertEqual(target.read_bytes(), b"after")
        self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o640)

    def test_failed_vendor_config_replacement_preserves_custom_commands(self) -> None:
        self.create("--linked")
        config = self.project / "latexmkrc"
        config.write_text("$max_repeat = 9;\n")
        real_replace = cli.project_state.os.replace
        failed = False

        def fail_config(source, destination):
            nonlocal failed
            if Path(destination) == config:
                failed = True
                raise OSError("simulated config replacement failure")
            return real_replace(source, destination)

        with mock.patch.object(cli.project_state.os, "replace", side_effect=fail_config), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["vendor", str(self.project)]), 1)
        self.assertTrue(failed)
        self.assertEqual(config.read_text(), "$max_repeat = 9;\n")

    def test_custom_assets_and_build_config_conflict_with_changed_upstream(self) -> None:
        for relative in ("assets/iit-mandi.png", "latexmkrc"):
            with self.subTest(file=relative):
                self.project = self.root / relative.replace("/", "-")
                self.create()
                target = self.project / relative
                target.write_bytes(target.read_bytes() + b"local edit")
                before = self.snapshot()
                candidates = cli.library_files("brigid")
                candidates[relative] += b"upstream edit"
                with mock.patch.object(cli, "library_files", return_value=candidates):
                    self.assertEqual(cli.main(["upgrade", str(self.project)]), 1)
                self.assertEqual(self.snapshot(), before)

    def test_unmanaged_existing_class_is_not_adopted_as_pristine(self) -> None:
        self.create("--linked")
        (self.project / "brigid.cls").write_text("% legacy customization")
        (self.project / ".brigid.json").unlink()
        self.assertEqual(cli.main(["vendor", str(self.project)]), 0)
        before = self.snapshot()
        self.assertEqual(cli.main(["upgrade", str(self.project)]), 1)
        self.assertEqual(self.snapshot(), before)

    def test_linked_export_records_new_files_without_rebaselining_local_edits(self) -> None:
        self.create("--linked")
        (self.project / "latexmkrc").write_text("$max_repeat = 8;\n")
        before = self.snapshot()
        archive = self.root / "project.zip"
        self.assertEqual(cli.main(["zip", str(self.project), str(archive)]), 0)
        self.assertEqual(self.snapshot(), before)
        with zipfile.ZipFile(archive) as zf:
            manifest = json.loads(zf.read(".brigid.json"))
        self.assertEqual(manifest["mode"], "standalone")
        self.assertIn("brigid.cls", manifest["managed_files"])
        # Retain the old baseline instead of treating local configuration as generated.
        baseline = json.loads(before[".brigid.json"])["managed_files"]["latexmkrc"]
        self.assertEqual(manifest["managed_files"]["latexmkrc"], baseline)

    def test_untracked_or_deleted_files_and_manifest_paths_are_protected(self) -> None:
        self.create()
        manifest_path = self.project / ".brigid.json"
        manifest = json.loads(manifest_path.read_text())
        manifest["managed_files"]["params.tex"] = "0" * 64
        manifest_path.write_text(json.dumps(manifest))
        before = self.snapshot()
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["upgrade", str(self.project)]), 1)
        self.assertEqual(self.snapshot(), before)

    def test_deleted_managed_file_is_a_conflict(self) -> None:
        self.create()
        (self.project / "assets/lpu.png").unlink()
        before = self.snapshot()
        self.assertEqual(cli.main(["upgrade", str(self.project)]), 1)
        self.assertEqual(self.snapshot(), before)

    def test_symlink_parent_is_not_modified_by_vendor_or_upgrade(self) -> None:
        self.create()
        assets = self.project / "assets"
        moved = self.root / "outside-assets"
        assets.rename(moved)
        assets.symlink_to(moved, target_is_directory=True)
        before = self.snapshot(moved)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["vendor", str(self.project)]), 1)
            self.assertEqual(cli.main(["upgrade", str(self.project)]), 1)
        self.assertEqual(self.snapshot(moved), before)

    def test_interrupted_upgrade_can_be_rolled_back_without_losing_newer_edits(self) -> None:
        self.create()
        before = self.snapshot()
        original = (self.project / "brigid.cls").read_text()
        real_write = cli.project_state.atomic_write

        def interrupt(path, content):
            if path.name == ".brigid.json":
                raise KeyboardInterrupt("simulated interruption after updating class")
            return real_write(path, content)

        with mock.patch.object(cli, "amalgamate_class", return_value=original + "% upstream update\n"), mock.patch.object(cli.project_state, "atomic_write", side_effect=interrupt):
            with self.assertRaises(KeyboardInterrupt):
                cli.main(["upgrade", str(self.project)])
        self.assertTrue((self.project / ".brigid-upgrade/journal.json").is_file())
        interrupted = self.snapshot()
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["upgrade", str(self.project), "--rollback", "--dry-run"]), 1)
        self.assertEqual(self.snapshot(), interrupted)
        archive = self.root / "interrupted.zip"
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["zip", str(self.project), str(archive)]), 1)
        self.assertFalse(archive.exists())
        updated = (self.project / "brigid.cls").read_bytes()
        (self.project / "brigid.cls").write_bytes(updated + b"% newer local edit")
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["upgrade", str(self.project), "--rollback"]), 1)
        self.assertTrue((self.project / "brigid.cls").read_bytes().endswith(b"% newer local edit"))
        (self.project / "brigid.cls").write_bytes(updated)
        self.assertEqual(cli.main(["upgrade", str(self.project), "--rollback"]), 0)
        self.assertEqual(self.snapshot(), before)

    def test_failed_write_restores_pre_upgrade_bytes(self) -> None:
        self.create()
        before = self.snapshot()
        original = (self.project / "brigid.cls").read_text()
        real_write = cli.project_state.atomic_write
        failed = False

        def fail_once(path, content):
            nonlocal failed
            if path.name == ".brigid.json" and not failed:
                failed = True
                raise OSError("disk write failed")
            return real_write(path, content)

        with mock.patch.object(cli, "amalgamate_class", return_value=original + "% upstream update\n"), mock.patch.object(cli.project_state, "atomic_write", side_effect=fail_once), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["upgrade", str(self.project)]), 1)
        self.assertEqual(self.snapshot(), before)

    def test_dry_run_cannot_trigger_rollback(self) -> None:
        self.create()
        before = self.snapshot()
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main(["upgrade", str(self.project), "--rollback", "--dry-run"]), 1)
        self.assertEqual(self.snapshot(), before)

    def test_deterministic_source_archives_and_capability_output(self) -> None:
        self.create()
        first = self.root / "first.zip"
        second = self.root / "second.zip"
        cli.main(["zip", str(self.project), str(first)])
        cli.main(["zip", str(self.project), str(second)])
        self.assertEqual(first.read_bytes(), second.read_bytes())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cli.main(["list", "--json"]), 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data["schema_version"], 1)
        self.assertEqual(data["classes"]["brigid-cv"]["author_key"], "name")

    def test_export_retains_executable_script_permission(self) -> None:
        self.create()
        script = self.project / "run.sh"
        script.write_text("#!/bin/sh\nexit 0\n")
        script.chmod(0o750)
        archive = self.root / "script.zip"
        self.assertEqual(cli.main(["zip", str(self.project), str(archive)]), 0)
        with zipfile.ZipFile(archive) as zf:
            self.assertEqual((zf.getinfo("run.sh").external_attr >> 16) & 0o777, 0o755)

    def test_deleted_and_unknown_manifest_fields_fail_without_writes(self) -> None:
        self.create()
        path = self.project / ".brigid.json"
        good = path.read_bytes()
        for data in ([], {"schema_version": 99}, {"schema_version": 1, "mode": "invalid"},
                     {"schema_version": 1, "mode": [], "class": "brigid", "managed_files": {}},
                     {"schema_version": 1, "mode": {}, "class": "brigid", "managed_files": {}}):
            with self.subTest(data=data):
                path.write_text(json.dumps(data))
                before = self.snapshot()
                with contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(cli.main(["vendor", str(self.project)]), 1)
                    self.assertEqual(cli.main(["upgrade", str(self.project)]), 1)
                self.assertEqual(self.snapshot(), before)
        path.write_bytes(good)


if __name__ == "__main__":
    unittest.main()
