# Architecture and workflow improvements

All interfaces described here are proposed unless explicitly identified as current behavior.

## 1. Make configuration discoverable and consistent

Keep `params.tex` as the source of author configuration. Introduce a small registry for the CLI describing each template's class, supported themes, metadata keys, engines, modules, and required assets. Generate CLI choices and documentation from that registry where practical.

Do not build a comprehensive TeX parser. During creation, substitute well-defined scaffold fields or emit a generated override file loaded after the author's parameters. For existing projects, prefer a diff and a narrow supported edit format over regex replacement of arbitrary nested TeX.

Define whether CLI metadata arguments accept literal text or raw LaTeX. My preference is literal text by default, with an explicit raw mode for advanced use. Values such as `Research & Development` should not accidentally become alignment syntax.

**Done when:** unsupported template options fail before files are written; nested author-provided TeX remains intact; the documented key reference matches actual accepted values.

## 2. Separate shared primitives from optional features

Use a small common layer for configuration, colors, basic typography, and layout primitives. Keep theorem helpers, domain notation, code listings, plots, and specialized tables in explicit modules. Callout boxes should not require loading the entire plotting stack.

Resolve configuration before loading option-dependent packages. Establish one documented load sequence and test important interactions, especially bibliography packages, cross-references, colors, and optional float environments.

Do not force the CV, Beamer, and poster classes into a single layout implementation. Share tokens and utilities where their meaning is stable; retain class-specific composition.

**Compatibility advice:** existing documents may rely on currently unconditional packages. Introduce explicit feature declarations in bundled templates first, then provide a documented legacy profile or a versioned migration. Avoid silently breaking old documents in the name of modularity.

**Done when:** a basic letter does not load plotting packages; enabled features work through their documented interfaces; previous supported projects have a tested migration path.

## 3. Treat export as a verified operation

Build a temporary staging copy, resolve Brigid-owned dependencies, preserve user inputs, then package the staged project. Keep artifact classification separate from extension-based source discovery. PDF is a legitimate source format.

A `.fls` recorder file can help identify dependencies after a build, but it is not a complete source inventory. Conditional sections, skipped chapters, and optional variants may reference files absent from that build. Support explicit include/exclude rules and preserve project sources conservatively.

Do not silently bundle arbitrary external directories. Report external inputs and let the user choose whether to copy them. Exclude the destination archive itself and runtime state. For linked projects, vendor into staging without mutating the original.

**Done when:** an archive containing a PDF figure and appendix builds in a temporary directory without access to the Brigid checkout or its TEXMF installation.

## 4. Define project ownership and upgrades

Add a compact project manifest recording the Brigid release, source revision when available, template, standalone/linked mode, and the files installed by Brigid. Include content digests for detecting local modifications; these serve change tracking rather than an authenticity claim.

Provide a proposed `upgrade --dry-run` that lists file changes and compatibility notes. Apply updates to untouched generated files; preserve locally edited files and present a conflict/diff. Keep `main.tex`, `params.tex`, bibliography, and authored content under user control.

I would distinguish two operations: a library refresh updates managed classes/assets, while a template migration optionally changes scaffold structure. Combining those behind one opaque upgrade command is likely to surprise users.

**Done when:** an edited build configuration and custom class modification survive an attempted upgrade; clean managed files update predictably; interrupted operations can be recovered.

## 5. Improve diagnostics and CLI reliability

- Make failures actionable: name the missing executable/package, the feature that needs it, and the next useful command.
- Validate all inputs before creating a destination; stage writes and clean up failed generation safely.
- Report integration skips explicitly. A requested but unavailable integration must not look like a completed verification.
- Add optional structured diagnostic output so editors can consume checks without scraping terminal prose.
- Make `install` ownership-aware and reversible; add a matching uninstall operation that removes only Brigid-managed links.
- Add explicit engine selection for generated projects, while retaining a documented default.
- Keep shell escape disabled for configurations that do not need it, and explain feature requirements when it is needed.

These improvements have more immediate value than an interactive wizard. A wizard can come later, using the same validated command implementation.

## 6. Make outputs traceable without overpromising reproducibility

Remove changing wall-clock timestamps from generated class contents by default or honor an explicit reproducible-build timestamp. Record toolchain versions and source revision in verification reports. Distinguish deterministic source bundles from byte-identical PDFs: the latter also depends on fonts, tools, timestamps, and build environment.

Use release tags, concise release notes, and an API compatibility policy. The older plan calls the expansion “v2,” but that alone is not evidence of a published version series. Inspect actual tags/releases before selecting the next public version number.

## 7. Treat documentation as part of the interface

I would add:

- A gallery with a title page and a representative content page for long documents.
- A short quick start for standalone projects, plus a separate linked-workflow guide.
- A generated parameter/capability reference with examples and defaults.
- A troubleshooting page organized by symptoms.
- A migration guide and release notes.
- A statement of tested engines and integration routes.

Maintain small starter examples and richer showcase examples separately. New authors should not have to delete pages of demonstration material before writing. Visual previews should show the showcase; the creation command should make the chosen starting point explicit.
