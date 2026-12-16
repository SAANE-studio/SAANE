# SAANE Obsidian publishing and canonical preview

Double-click preview-saane.cmd in the repository. Requires Hugo, Python 3.10+
and PyYAML. One watcher owns one Hugo child on port 1313:

http://127.0.0.1:1313/SAANE/portofolio.html

This local preview includes drafts for both Projects and Research. Port 1314
is no longer needed. Production builds still exclude draft:true.
No internet deployment occurs.

## Source properties

Research: publish:true, website_section:research, title, unique slug, category.
Optional: summary, date, cover, article_type, description, tags.

Projects: publish:true, website_section:projects, title, unique slug.
Optional: draft, project_number, subtitle, category or categories, location,
design, year, construction, featured, hero_alt. A singular category is translated
to the categories list. Missing draft defaults to false; explicit draft:true
is retained and visible only in draft preview.

For projects, the first body image is the hero. Local Markdown images,
Obsidian image embeds and supported base64 image data are copied into the bundle.
If there is no body image, the first editorial-image or hero property is used.
The template placeholder hero.jpg follows the first image when hero is blank.
Standard relative PDF/video/audio/ZIP attachment links are copied too.
Only referenced resources are copied; missing/ambiguous assets stop the entire
batch before writes. Do not manually edit generated Hugo files.

Existing explicitly allowlisted Cendrawasih remains supported without adding
properties. Explicit publish:false overrides that legacy authorization.
Changing website_section to another section also cancels that authorization.

## Reconcile an existing article or renamed source

Ownership is recorded by source path in `.saane-preview/managed.json`.
Renaming a note does not authorize overwriting a Hugo article automatically.
After verifying the intended source, add its exact vault-relative path under
`notes` (Research) or `projects` in `scripts/obsidian-publication.json`, with an
explicit `output` matching its section and slug. Research outputs use
`content/research/<slug>.md`; Projects use `content/projects/<slug>/index.md`.
Keep the slug unchanged to preserve the URL.

Sync checks duplicate published slugs before reconciliation. If another source
still owns that output and still exists, reconciliation fails. A missing old
source can transfer to the explicitly mapped source. Manual Hugo articles
without this approval remain protected. A successful sync backs up existing
content, regenerates from Obsidian, and commits the new ownership map last.
Failed validation leaves article files and ownership unchanged. Never clear the
ownership map to resolve a conflict. Unpublish/republish uses the same ownership.

## Withdrawal behavior

publish:false or removal of publication eligibility withdraws a managed page.
Generated files and first-sync backups are retained. Build flags disable page
rendering, listing and bundle resource publication even with --buildDrafts.
Republishing reconstructs frontmatter from Obsidian and clears withdrawal flags.
Do not change a managed slug without an explicit migration.

## Preview lifecycle

The OS byte-range lock on .saane-preview/watcher.lock is authoritative.
Never delete it to start another watcher. --once also respects the lock.
Double-clicking again identifies the running owner, opens the canonical URL and
keeps the launcher message visible. It never spawns another server.
If an unrelated process owns 1313, startup reports an error instead of reusing it.

Stop with Ctrl+C in "SAANE - Obsidian Sync and Preview", or:

    python scripts/preview_saane.py --stop

The latter also stops a background watcher. Wait until it exits before restarting.
Status:

    python scripts/preview_saane.py --status

Sync without starting a server, only when no watcher owns the lock:

    python scripts/preview_saane.py --once

Logs: .saane-preview/autosync.log and .saane-preview/hugo.log.
runtime.json records the owner PID, Hugo PID, terminal and URL. A leftover status
file is informational; only the OS lock proves a live owner.
The launcher pauses on completion/errors so feedback remains visible.

Assets are written before Markdown. After a successful changed batch, Autosync
touches hugo.toml's timestamp (not its contents), forcing Hugo to rediscover new
bundles/resources without restarting. --cleanDestinationDir clears obsolete
in-memory rendered URLs when publication is withdrawn. --disableFastRender
ensures complete live updates. Hugo output is in memory, not a manual edit to public.

Managed notes receive a persistent `article_id` UUID, with backups and transactional rollback; all other source content is preserved. See [article identity and relocation](obsidian-article-identity.md). The preview uses `sync_batch`: source/asset errors
preserve that source's last successful output and ownership, while unrelated
valid notes continue. Duplicate destinations block all competing sources.
Embed dependants that cannot resolve a failed source are also retained.
Global state, vault-race and filesystem commit failures still abort/roll back.
`sync()` remains available as the strict all-or-nothing interface.

`HUGO READY` means the HTTP server is available, not that synchronization passed.
The separate `SYNC OK`, `SYNC PARTIAL`, or `SYNC ERROR` status appears in the log
and `--status`. Partial batches list the successful and failed source paths.
Fix the reported source/asset and save to retry. New eligible notes are discovered
automatically; a manifest entry is not needed unless an existing output needs
reviewed ownership reconciliation or an older project needs its existing slug.

## Moved sources

Stop the watcher before changing ownership mappings. Do not reset managed.json.
Use the reviewed reconciliation tool first without `--apply`:

    python scripts/reconcile_publication.py --old "Old/Note.md" --new "New/Note.md"

It requires the old source to be absent, recorded ownership of the same output,
matching title/URL, and an exact converted-body match (normalizing CRLF/LF).
It resolves all referenced assets without writing them. A mismatch is refused
and needs manual review, never adoption merely because slugs match.
After reviewing the dry-run, repeat with `--apply`. The tool backs up manifest,
managed state and article, records SHA-256 evidence, and atomically updates the
manifest. The next sync transfers managed ownership. Source notes are untouched.

    python scripts/preview_saane.py --once

Then restart the normal preview launcher. Backups and evidence are under
`.saane-preview/reconcile-*`; do not delete them as part of routine syncing.
