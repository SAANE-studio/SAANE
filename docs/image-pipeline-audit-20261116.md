# Image pipeline audit — 16 November 2026

## Findings from the actual code path

preview_saane.main -> publish_sync.sync -> project_sync.convert_project /
Importer.convert -> Importer.resolve -> asset copy -> generated Markdown ->
Hugo Page Resources (Projects) or static research media (Research).

1. Research and Projects had separate regex image parsers. Markdown destinations
with nested/escaped parentheses, angle brackets, optional titles or multiple
images could be truncated or treated as filenames including title text.
2. Importer.resolve compared raw path strings and then only basenames. It ignored
Obsidian attachmentFolderPath (this vault uses ./Attachments), normalized relative
paths, subfolder suffixes, Unicode, case variants and extensionless image names.
Research treated all extensionless wiki embeds as notes.
3. Discovery correctly refreshed candidate assets from the vault each sync; the
legacy assets array is not the autosync source of truth. Explicit CLI manifests
still limit assets. Publication eligibility comes from approved notes/properties.
4. Fingerprinting only path/mtime/size missed byte replacements retaining metadata,
and excluded .obsidian/app.json entirely. Startup could mark a newer save as
already synchronized by reading its fingerprint after conversion.
5. Writes were individually atomic but a partial batch failure could create a
bundle without committing managed ownership. Generated temporary files were also
inside watched content directories.
6. Real logs also contain genuinely missing references after rename/deletion.
Obsidian updates native links, but not arbitrary Hugo shortcode string attributes.
This cannot safely be solved by dropping numeric suffixes or guessing a filename.

## Changes

- scripts/obsidian_assets.py (new):
  shared balanced inline image parser; wiki image support for Projects;
  allowlist-only deterministic resolution using note-relative, configured
  attachment folder, vault-relative, then unique subpath suffix matching.
  Case/Unicode normalization and unique extensionless image matches are supported.
  Explicit relative paths never fall back to a different directory.
  Absolute paths, escaping paths/symlinks, unapproved and ambiguous matches fail.
- scripts/import_obsidian.py: resolve and Markdown image conversion use the shared
  implementation; approved note embeds retain priority, extensionless image embeds
  are supported when no approved note matches. Existing media and SVG URI handling
  are retained.
- scripts/project_sync.py: shared parsing/resolution; preserve titles, copy each
  referenced resource once by byte hash; removed the hardcoded hero.jpg fallback.
  The author-specified hero property remains a generic alias for the first image.
- scripts/publish_sync.py: hash file contents and attachment settings, validate
  manifest/state boundaries, stage the batch outside watched content, recheck the
  source snapshot before commit and roll back ordinary write failures. Existing
  first-sync backups and atomic state updates remain. No files in the vault changed.
- scripts/preview_saane.py: retain the fingerprint from before initial sync; use
  two-second polls and bounded retry backoff (2–30s) for unchanged failing batches.
  A new source fingerprint resets the retry delay.
- scripts/test_obsidian_assets.py (new): cross-workflow and lifecycle regressions.

## Executed validation

python -m unittest discover -s scripts -p "test_*.py": 50 passed, 0 failed.
Includes prior Research/Projects tests and the real disposable Hugo-server test.
Coverage: note/vault/configured/subfolder locations, spaces, parentheses, titles,
case, Unicode, single percent decoding, seven image formats, multiple images,
extensionless/ambiguous/missing/unapproved references, traversal, same-size/time
replacement, rename/move/delete/recovery, settings changes, locked writes,
staging races and stale managed-state confinement.

hugo --buildDrafts --destination public-preview: passed. Existing taxonomy/term
layout warnings persist. This builds the last committed generated content;
it does not imply the currently invalid source reference was imported.

The canonical watcher was gracefully reloaded using its existing OS lock and
--stop protocol. No second watcher/server is needed; canonical port remains 1313.

## Remaining limitations

The current source refers to post-siteplan 1.png while only post-siteplan.png
exists. Sync intentionally fails and preserves previous output. This audit does
not rename files, rewrite the source to guess intent, or resolve generated hashed
filenames back to arbitrary originals. Fix the exact source reference or restore
the intended file. References inside shortcode strings must track asset renames.

Balanced inline Markdown and wiki image references are supported; reference-style
Markdown image definitions are not newly implemented. Project slider images
remain comma-separated, so a comma inside a filename is not supported.
Research's existing SVG-data-URI and Projects' raster-data-URI support are retained.

Content hashing trades extra disk reads for reliable detection; large/cloud-only
vaults cost more than stat-only polling. Ordinary write failures are rolled back;
a power loss/process kill during commit is not a transactional filesystem.
Staging from failed batches is retained under .saane-preview for recovery.
No internet deployment; no source notes or attachment files changed.
