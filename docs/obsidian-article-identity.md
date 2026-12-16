# Obsidian article identity and relocation

The publishing bridge now identifies an article by a persistent UUID. Each
successfully managed Obsidian note gets an `article_id` property; the same UUID
keys `.saane-preview/articles.json`. Slug is the stable secondary URL identifier,
and `source` is only the current location. `managed.json` remains a compatible
source-to-output index for existing tools.

## Audit findings

Previously `managed.json` used source paths as ownership keys. Moving GRID from
`Portofolio/GRID Pavilion.md` into its own folder therefore looked like an
unmanaged overwrite. Cendrawasih had no slug property: its slug existed only in
the old path's manifest entry. That separate missing-fallback error happened
before ownership validation.

## Matching and migration

1. Match an explicit `article_id` against the UUID registry.
2. For legacy notes without an ID, resolve their recorded source, then a unique
   section/slug, then an unchanged source hash, then a unique filename.
3. Relocation requires the former source to be absent and an already recorded
   owner. A slug alone never authorizes adopting an unmanaged Hugo file.
4. Filename fallback requires exactly one candidate in both the current vault
   and historical owners. Ambiguity blocks sync; it never picks the first match.
5. All claims are checked together. Duplicate UUIDs, duplicate section/slugs,
   an existing prior owner, an explicit changed UUID/URL, or a modified managed
   output produce errors. A new UUID cannot take over an existing owned slug.
6. After successful conversion, source location/history, hashes, registry, and
   portable IDs commit together. UUID insertion preserves the rest of the source
   bytes, including BOM and line endings. `article_id` is not rendered into Hugo
   frontmatter. Existing slugs and output paths remain unchanged.

First migration relies on the existing ownership registry, not title similarity.
No published content is deleted. Missing sources retain their last output and
ownership; explicitly set `publish: false` before intentional withdrawal.
Removing the publish property also withdraws automatically discovered articles;
legacy manifest-authorized notes retain their documented selection behavior.
Source publication and draft properties remain authoritative. An article wrongly
withdrawn by the old watcher is restored to the status specified in its note.

A note copied with its ID is a conflict. For a genuinely new article, remove its
`article_id` and give it a new unique slug. The next successful import assigns a
new ID. Do not change IDs or slugs to rename an existing note.

## Assets and safety

Assets resolve relative to the current note first, so folders containing notes
and assets can move together. If a relative reference is missing, only recorded
prior source locations are tried. Multiple historical resolutions fail closed.
Ambiguity and vault-escape errors never trigger this fallback. Assets already
emitted are retained; content-hashed project asset names remain stable.

`.saane-preview/backups/vault/` contains original notes before UUID insertion.
The existing output and registry backup mechanism is retained. Ordinary write
failures roll back replaced source notes, outputs, and both registries. A separate
OS-held `sync.lock` prevents concurrent watcher/manual commits. Source/manifest
fingerprints are checked again before committing. Back up `.saane-preview` along
with the site: UUIDs in notes alone do not authorize overwriting unregistered
Hugo output on a fresh machine. If ownership state is lost, restore the registry
or use the explicit reviewed reconciliation workflow.

Logs include `RELOCATION DETECTED`, `RENAME DETECTED`, the identity match method,
UUID, prior/current paths, slug and verified ownership. Conflicts use
`AMBIGUOUS IDENTITY`, `IDENTITY CONFLICT`, `OWNERSHIP CONFLICT`, or `Duplicate`.
A relocation success is logged only after commit; failed conversions preserve
the old ownership and can be retried after the source is fixed.

## Verification

Run `python -m unittest discover -s scripts -p "test_*.py" -q`.
`test_article_identity.py` covers folder moves, renames, moves with edits using
UUIDs, legacy missing-slug migration, duplicate filenames, duplicate UUIDs,
relative assets, missing notes, unmanaged output, external output edits,
transaction rollback, source byte preservation, and concurrent commits.
The existing batch tests also cover duplicate slugs and partial failure isolation.
