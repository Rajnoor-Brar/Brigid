# Safe library upgrades

## Ownership

New projects include `.brigid.json`, containing the schema version, template,
class, linked/standalone mode, the last Brigid tool version, a deterministic
library inventory fingerprint, and baseline digests of managed files.

Only the bundled class, supplied logos/fonts, and generated `latexmkrc` can be
managed. Author content, `main.tex`, `params.tex`, bibliography, and Oleafly
settings remain outside that set. The fingerprint identifies library contents;
it is not a signature or an authenticity guarantee. The manifest's library
fingerprint describes the last operation's upstream inventory, not a claim that
every locally customized file equals upstream.

Keep the manifest when sharing or moving a project. ZIP export carries it and
records newly bundled files in the staged copy. Export preserves the source
project and its ownership baselines. Vendoring never treats unmatched custom
files as pristine generated files.

## Preview and apply

```bash
brigid upgrade /path/to/project --dry-run --diff
brigid upgrade /path/to/project
```

The preview lists every library file and text differences. It writes nothing.
Binary differences are identified without dumping binary contents.

- `UNCHANGED`: already matches the supplied library.
- `ADD`: a new library file with no prior ownership record.
- `UPDATE`: the existing file still matches its recorded baseline.
- `PRESERVE`: locally edited, with no upstream change from that baseline.
- `CONFLICT`: both sides changed, the file is unowned, the managed file was
  deleted, or its location is not a regular file.

Any conflict stops the entire upgrade before files are written. Successful
updates replace files individually using staged writes and retain recovery
information until the operation finishes. This is not a multi-file filesystem
transaction: interrupted processes can leave some files updated until rollback.
Application rechecks the class/configuration/asset and manifest digests captured
during preflight, and refuses edits detected before replacement. Existing file
permissions are preserved; new files obey the process umask. Do not edit managed
library files while an upgrade is running: this is optimistic change detection,
not an editor or filesystem lock.

Retired logos/fonts stay in the project and in its ownership history. They are
not deleted or rewritten merely because a newer library no longer supplies them.

Linked projects should use their TEXMF installation or run `vendor` to make a
standalone project first. Before moving older documents to the new class,
review the [module migration guide](compatibility.md).

## Older projects and conflicts

For a project without a manifest:

```bash
brigid vendor /path/to/project
brigid upgrade /path/to/project --dry-run --diff
```

Vendoring supplies missing classes/assets and records files that match known
upstream contents. It preserves custom files and build commands. It may append
the bundled asset search path to `latexmkrc`. A pre-existing custom class remains
unowned and will not be silently overwritten on upgrade.

Use the preview to merge required changes manually. To stop maintaining a custom
library file, save it outside the project, replace it with the chosen upstream
file, then rerun `vendor` to recognize that exact content. There is no force flag
that overwrites conflicts. A deliberately deleted managed asset must be restored
or handled manually before applying an upgrade.

Upgrades refresh library files; they do not migrate document structure or edit
configuration to adopt new features. Keep local work under version control and
use explicit modules or the legacy profile when appropriate.

## Interrupted operations

If an upgrade is interrupted, `.brigid-upgrade/` holds a journal and before/after
copies. Further upgrades, vendoring, and directory export refuse to proceed.
Restore the previous library state with:

```bash
brigid upgrade /path/to/project --rollback
```

Rollback verifies backup digests and refuses to overwrite edits made after the
interruption. If it reports newer edits, save/merge them before recovering.
Rollback can be retried after resolving those edits. Do not delete the recovery
directory while it is needed. An incomplete journal requires manual inspection;
the command will preserve it rather than guess which files to restore.

Ordinary write errors attempt rollback automatically. Keyboard interruption or
process termination leaves recovery data for the explicit command. Rollback
cannot be combined with `--dry-run` or `--diff`.

## Portable and repeatable exports

Generated class contents do not contain a wall-clock timestamp. Archive entry
order, timestamps, and permissions are normalized (0644 for data, 0755 for
executable inputs). Identical inputs produce
identical archives with the same Python compression implementation. Different
source content or library versions intentionally changes the archive.

This covers source-bundle reproducibility; it does not guarantee identical PDF
bytes across TeX distributions, fonts, build configurations, or timestamps.
