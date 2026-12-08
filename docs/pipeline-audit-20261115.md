# SAANE pipeline audit — 15 November 2026, 21:35 WIB

The reported watcher PID 57552 is live, not obsolete. Its Hugo child PID 24820
owns 127.0.0.1:1313 and runs with an explicit --source pointing at this repository,
--buildDrafts, --renderToMemory, --disableFastRender and --cleanDestinationDir.
Its conhost child is PID 29676. Recorded parent PID 52616 is the launch process.
The second launcher CMD PID 11148 only shows duplicate-owner feedback; it is not
a second watcher. No listener/server on 1314 was found.

Root cause: the source contained an empty cell without its closing shortcode,
then a grid close. Hugo reported the opening grid at generated index.md:27.
Subsequent source edits introduced extensionless image-slider references
1stfloorplan, 2ndfloorplan, 3rdfloorplan, tribuneseat. Import resolution failed
before committing the new batch, so Hugo continued showing the last generated
file's error. Source mtime 21:31:52 was newer than generated mtime 21:31:36.
This was a failed update, not a stale process or a stuck OS lock.

Corrective action in the source note only: close the existing empty cell and
normalize its grid close; append .jpg to the four image references after verifying
exact unique matching filenames in Project/Attachments. No prose was deleted.
Shortcode templates and the Research importer were not modified in this audit.
Backups of source and generated files are in .saane-preview/pipeline-audit-20261115.

Actual source edit test:
- 21:35:07: added unique temporary text marker to the Obsidian source.
- 21:35:10: existing watcher reported SYNC OK, 5 files updated.
- Hugo rebuild #48 succeeded in 390ms on the same PID.
- Browser displayed the exact marker, project content and four-slide gallery.
- 21:35:43: removed only the temporary marker; watcher performed the next update.
- A fresh read-only conversion of the final source equals the generated index.md
  byte-for-byte; all generated referenced assets equal conversion output.
- Raw source and generated hashes naturally differ because frontmatter, wikilinks
  and asset paths are translated. This is not evidence of stale synchronization.

Final hashes:

D:\OneDrive - Penta\Obsidian\Project\Cendrawasih Sport Center.md
mtime: 2026-11-15T21:35:43.179578
SHA256: b36b428cc74e21ef0455979fb9d2d3a649b1505a33e8fd6be3c2d192c5ef471a

D:\SHANZ\SNN\MISC\Github\HUGO\saane-hugo\content\projects\cendrawasih-sport-center\index.md
mtime: 2026-11-15T21:35:46.185425
SHA256: 48579352852602021d60cb329295585f4b6c964b6f7a1bed76fcdc6c4a5f9e3b

Canonical preview: http://127.0.0.1:1313/SAANE/portofolio.html
Start: preview-saane.cmd. Stop: Ctrl+C in owner terminal, or
python scripts/preview_saane.py --stop for this background owner.
Never delete watcher.lock. Duplicate launch feedback is expected and correct.
SYNC OK reports conversion, while Hugo errors are recorded in .saane-preview/hugo.log.
Missing/ambiguous resources still intentionally stop a batch and retain previous output.
Existing taxonomy warnings remain nonfatal. No deployment was performed.
