# Image caption audit — 16 December 2026

## Root causes and generated markup

The GRID Pavilion output contains `figure.ep-image > img + figcaption` inside
`.ep-cell-align-right`. The caption had no explicit alignment, so it inherited
right alignment. Other cells inherited left alignment. The mobile cell rule
forces left-aligned prose, producing another inherited alignment change.

Portfolio's Markdown hook emitted `img.ep-markdown-image` followed by an inline
`span.ep-caption` in the paragraph. Inline spans do not establish a consistent
vertical caption gap and did not group the pair. The hook now wraps the pair in
`span.ep-image[role=figure]`, with a block caption inside it. Phrasing markup keeps
Markdown paragraphs and image-containing table cells valid without putting a
block `figure` inside a paragraph.

Research shortcodes already emit `figure.sr-figure > a > img`, followed by
`figcaption`. Research's Markdown hook emitted `span.sr-inline-image > a > img`
with title text only in an HTML tooltip. It now retains that tooltip and adds a
visible caption in the same figure container. The default site-wide image hook
is not used by Portfolio or Research and remains unchanged.

`obsidian_assets.image_references` already parsed optional Markdown titles.
`project_sync.convert_project` preserved them. `Importer.convert` discarded
`ref.title` when constructing local Research image shortcodes; it now passes the
title into the existing `caption` parameter with attribute escaping. External
Research Markdown images continue through the Research render hook.

Obsidian itself does not set the website alignment. Wikilink aliases and width
suffixes were never caption syntax. Standalone italic paragraphs are ordinary
prose and are intentionally not guessed to be captions.

## Component and CSS inventory

| Path / component | Caption behavior |
| --- | --- |
| `layouts/partials/projects/editorial-image-body.html` | `figure.ep-image > figcaption`; reused unchanged |
| `layouts/shortcodes/editorial-image.html` | Existing cell placeholder bridge; reused unchanged |
| `layouts/shortcodes/cell.html`, `editorial-grid.html` | Grid spans and text alignment remain unchanged |
| `layouts/projects/_markup/render-image.html` | Groups Markdown image and `.ep-caption`; preserves hero suppression |
| `layouts/partials/projects/image-slider-body.html` | Existing group `.ep-caption` moved before controls/thumbnails |
| `layouts/shortcodes/research-image.html` | Existing figure, caption, figure number and `.sr-figure-source` reused |
| `layouts/shortcodes/research-gallery.html` | Existing two-column grid with mobile stacking reused |
| `layouts/shortcodes/research-comparison.html` | Separate figure/caption pair per on/off image |
| `layouts/research/_markup/render-image.html` | `.sr-inline-image` now includes visible `.ep-caption` |
| `layouts/_markup/render-image.html` | Default image/title behavior outside these sections; unchanged |
| `research-media.html`, Research Mermaid hook | Separate media/fallback figcaptions; unchanged |
| `static/styles.css` | Legacy `.research-article-caption` and `.research-study-caption`; no references in current content/templates, left untouched |
| `static/projects/editorial.css` | Removed image-caption 13px/10px rule and mobile 12px override; slider controls keep their size |
| `static/research/research.css` | Existing generic left-aligned 12px figcaption/table-caption fallback retained for other components |
| `static/image-captions.css` | One shared image-only rule; loaded last by both single-page templates |

The shared selector has specificity `(0,2,1)` through `:is()`, above Research's
generic `(0,1,1)` figcaption rule and ordinary paragraph styles. Direct caption
alignment overrides inherited cell alignment regardless of the parent's
specificity. No `!important` is needed, and no new caption class is introduced:
the existing `.ep-caption` is reused for Markdown caption text in both sections.
Stylesheets use the existing content-hash cache-busting convention.

Research shortcode image links are block-level to eliminate inline line-box
space. Markdown image margins move to the containing unit, leaving exactly 8px
inside it. Gallery figures retain their own width; caption alignment is relative
to that figure, not the whole gallery. Ratios, object-fit and grid definitions
are unchanged. Carousel captions retain their group meaning.

## Validation

The final full Python suite passed (115 tests). Added importer checks cover title preservation, independent alt
text, wiki aliases/widths, external titles and protected code examples.

`scripts/test_image_captions.cjs` builds disposable Hugo fixtures and checks
computed styles and image/caption geometry at 1440, 1024, 768 and 390px. It covers
single images, right/left-aligned cells, Markdown images, fixed-ratio images,
carousel captions, Research galleries/comparisons and images inside tables. It
also checks that image widths, table captions and legends are unchanged. All 48 caption measurements passed in headless Edge; the 24 importer/asset tests passed.

Run with Hugo, Node and Playwright installed:

```text
python -m unittest discover -s scripts -p "test_*.py"
node scripts/test_image_captions.cjs
hugo --buildDrafts
```

Set `PLAYWRIGHT_CHANNEL=msedge` to use installed Edge instead of Playwright's
bundled Chromium. Both draft (30 pages) and production (25 pages) Hugo builds
passed. Existing warnings remain for missing taxonomy/term templates and omitted
raw HTML in `pyrosim.md`; they are unrelated to captions.

## Modified and added files

- `static/image-captions.css` (new), `static/projects/editorial.css`.
- `layouts/projects/single.html`, `layouts/research/single.html`.
- `layouts/projects/_markup/render-image.html`, `layouts/research/_markup/render-image.html`.
- `layouts/partials/projects/image-slider-body.html`.
- `scripts/import_obsidian.py`, `scripts/test_obsidian_assets.py`.
- `scripts/test_image_captions.cjs` (new).
- `docs/fixtures/image-captions/project.md`, `research.md`, `image.svg` (new).
- `docs/image-captions.md`, `docs/image-caption-audit-20261216.md` (new).
- `docs/project-publishing.md`, `docs/research-authoring.md`, `docs/obsidian-portfolio-properties.md` (reference links).
- Obsidian `SAANE Tools/SAANE Image Captions - Panduan.md` (new) and
  `SAANE Tools/SAANE Portfolio - Panduan.md` (caption guidance/link).

Generated content is not hand-edited. Existing Research articles whose titles
were discarded need their normal Obsidian publishing sync to regenerate them;
the new importer will retain titles on that sync.

Authoring reference: [Image captions](image-captions.md).

## Follow-up: optional alignment

Added `caption-align="left|center|right"` to editorial-image, research-image,
research-comparison and image-slider. The default remains center. A shared
`layouts/partials/image-caption-align.html` validates values, and each caption
sets its own CSS custom property. The existing shared caption rule consumes it;
no extra caption classes or !important declarations are needed. Markdown titles
remain centered. Comparison alignment applies to both captions; gallery images
can select their alignment separately.

Changed: the new validation partial, both project media partials,
research-image.html, research-comparison.html, static/image-captions.css,
scripts/test_cell_shortcode.py, scripts/test_image_captions.cjs, and the caption
references in repository docs and Obsidian SAANE Tools.

Validation: 108 browser caption measurements passed at 1440, 1024, 768 and
390px, covering all three values on all four components plus default Markdown
captions. Six shortcode tests passed, including rejection of unsupported values.
Image widths, typography, 8px spacing, table captions and legends are unchanged.
