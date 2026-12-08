# Research layout and native Obsidian tags

## Authoring

Use Obsidian's native Properties field `tags` in the source note:

```yaml
tags:
  - fire-safety-engineering
  - fire-simulation
  - evacuation
  - software/pyrosim
```

Do not add `website_tags` or `related_articles`. The existing `category` property continues to control Research categories independently.

`scripts/publish_sync.py` normalizes tags into the generated Hugo frontmatter, never into the Obsidian note: Unicode NFKC, case folding, removal of a leading hash, whitespace/punctuation to hyphens, and duplicate removal. Nested paths retain `/` (`#Software/PyroSim` becomes `software/pyrosim`); underscores remain valid. Empty entries are ignored. Legacy scalar strings split on commas/whitespace; YAML lists are preferred for unambiguous values. Removing the native property removes stale generated tags. Invalid types stop the batch before writing article changes. Native `draft` is also preserved for Research.

Hugo maps these values to its `tags` taxonomy. Related Research pages require at least one exact normalized tag in common. No parent tags are invented for nested paths. Sort order is matching-tag count descending, publication date descending, then permalink for deterministic ties. The current article, drafts, explicit `publish: false`, future publication dates, and local styleguide fixtures are excluded. A missing `publish` flag on a manually maintained Hugo page follows Hugo's normal published-page behavior. Maximum: four links. With no matches, no related navigation is rendered.

## Layout

The reading column remains 680px and wide media remains at most 1040px. The main container centers in the viewport with symmetrical reserved space, rather than centering in a grid column to the right of the sidebar. Balanced scrollbar gutters retain exact viewport centering in desktop browsers with non-overlay scrollbars.

At 1440px and above the left rail is 216px; at 1200-1439px it is 144px. The existing global `nav.html` component resumes its shared fixed bottom-right styling. The TOC and related links share one viewport-limited scroll region below the unchanged logo, so they cannot overlap each other.

Below 1200px the TOC becomes the existing accessible collapsible control, related links move below the article, and the same global navigation becomes a normal-flow footer to prevent collisions. At the existing mobile breakpoint, the shared mobile navigation remains in use. No Home, Profile, Portfolio, Research index, or shared-navigation template styles are changed.

## Verification

`python -B -m unittest test_research_tags -v` exercises normalization, nested tags, duplicate tags, source-note byte preservation, removal/readdition, invalid-input protection, category independence, maximum-four ranking, date ties, self exclusion, draft/unpublished/future exclusion, and no-match hiding. It builds temporary Hugo pages with `--buildDrafts --buildFuture` to ensure exclusion does not depend on production build flags.

The preview watcher must restart after Python code changes so it imports the new normalization logic. The existing preview/autosync entry point is retained.
