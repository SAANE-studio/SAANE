# SAANE project publishing guide

Image caption syntax for Portfolio and Research: [Image captions](image-captions.md).

## Architecture and audit

Audited 15 November 2026: Hugo Extended 0.169.0; existing standalone templates,
global/mobile CSS, vanilla navigation scripts, Research importer and 18 importer
tests, six legacy JSON portfolio entries, and GitHub Pages workflow. Git status
was clean before this work. No package manager or new dependency is required.

Projects use a separate Page Bundle system. Research continues using its existing
Obsidian importer. Home, Profile, Research content, navigation and the original
vault are unchanged. The existing portfolio listing now reads project frontmatter
automatically, followed by its six preserved legacy entries.

Obsidian edits Markdown and local images → Hugo reads the same files → templates
and shortcodes create HTML → scoped CSS arranges the page → vanilla JavaScript
enhances sliders. There is no intermediate sync or copied project metadata.

## Folder structure

    content/projects/
      _index.md
      editorial-example/
        index.md
        hero.svg
        courtyard.svg
        exterior.svg
        section.svg
    archetypes/projects/index.md
    extras/obsidian/project-template.md
    layouts/projects/{single,list}.html
    layouts/projects/_markup/{render-image,render-table}.html
    layouts/partials/projects/
      resource.html
      metadata.html
      hero.html
      editorial-image-body.html
      image-slider-body.html
    layouts/shortcodes/
      project-intro.html
      editorial-grid.html
      cell.html
      editorial-image.html
      image-slider.html
    static/projects/{editorial.css,slider.css,slider.js}

## Create a project in Obsidian

1. Open the repository's content/projects folder as an Obsidian vault.
   Do not move or change your existing Research vault.
2. Set Files and links → Default location for new attachments → Same folder as
   current file. Disable "Use [[Wikilinks]]"; use relative Markdown links.
3. Create a folder such as courtyard-house and copy the project template into it
   as index.md. Alternatively, from the repository run:
   hugo new content projects/courtyard-house/index.md
4. Fill in properties and put hero.jpg and other selected public images beside
   index.md. Keep draft: true while preparing the project.
5. Write introduction paragraphs and add cells in reading order.
6. Save, then check the Hugo live preview. Obsidian's preview will not render
   Hugo shortcodes. Use Source mode or Live Preview to edit their text.
7. Set draft: false only when ready for a normal Hugo build. This alone does not
   deploy: the existing GitHub workflow deploys on a push to main or manual run.

All files in a published bundle may be copied into the website. Keep private
notes, source drawings and confidential files outside content/projects.
Use this folder only for publication material. Obsidian configuration folders
are ignored by Git. No settings are activated automatically.

## Properties

title and hero identify the project and its dominant image; hero_alt describes it.
hero_position defaults to center center and accepts CSS object-position values.
subtitle and project_number are optional. location, design, year and construction
generate the information table; empty values produce no row. categories, year,
subtitle, project_number, hero and featured are available to the portfolio
listing; featured is exposed as a data attribute, without reordering legacy work.
Use unique project folders. All image paths are exact, relative bundle filenames.
Missing referenced images stop the build with a useful error.

## Shortcodes (use angle delimiters consistently)

Use {{< ... >}}, not mixed {{% ... %}} delimiters. Container bodies render
Markdown; cells preserve nested media using internal placeholders so global raw
HTML remains disabled. Place each component on its own line with blank lines
between Markdown and components. Do not nest cells or grids within cells.

### project-intro

No parameters. Use once directly after frontmatter. It combines multiple Markdown
paragraphs with automatic metadata; no Introduction heading is generated.

    {{< project-intro >}}
    Project description with **bold**, links and multiple paragraphs.
    {{< /project-intro >}}

### editorial-grid and cell

editorial-grid has no parameters. Its direct children are cells.
cell accepts span="1", "2", "3", or "4" (default 4). Invalid spans fail the build.
Cells can contain Markdown paragraphs, headings, lists, tables, standard Markdown
images, and the nested image/slider components below.

    {{< editorial-grid >}}
    {{< cell span="2" >}}
    ## Design
    A paragraph.
    {{< /cell >}}
    {{< cell span="2" >}}
    | Space | Area |
    |---|---:|
    | Studio | 32 |
    {{< /cell >}}
    {{< /editorial-grid >}}

Desktop above 1024px uses four equal columns. Tablet 640–1024px uses two:
span 1 stays one; spans 2–4 fill both. Mobile below 640px uses one.
grid-auto-flow: row never fills earlier gaps. No starting columns, dense packing,
manual rows, duplicate mobile content or absolute positioning of cells.

### editorial-image / architectural drawing

src is required. alt is independent of optional caption. ratio accepts auto
(default), 16:9, 4:3, 3:4 or 1:1. fit accepts contain (default) or cover.
Width comes from the parent cell. For drawings, use auto + contain.
Images retain their colors; fixed ratios with cover intentionally crop.

    {{< cell span="3" >}}
    {{< editorial-image src="section.jpg" alt="Section through the courtyard" ratio="auto" fit="contain" caption="Section A–A" >}}
    {{< /cell >}}

Standard ![Description](image.jpg "Optional caption") also resolves Page Resources.

### image-slider

images is a required comma-separated list of bundle filenames (no commas inside
filenames). ratio has the same options as editorial-image, default 4:3.
fit defaults to contain. thumbnails="true" enables thumbnails (default off).
title supplies the accessible carousel label. caption is optional.
alts is a pipe-separated list of descriptions in image order; provide one for
each image (do not include literal pipes in descriptions).

    {{< cell span="4" >}}
    {{< image-slider images="01.jpg,02.jpg,03.jpg" alts="Exterior|Courtyard|Interior" ratio="4:3" fit="contain" thumbnails="true" title="Project views" caption="Three views" >}}
    {{< /cell >}}

Buttons and thumbnails are keyboard reachable. Left/Right, Home/End navigate
while focus is inside the carousel. Touch swipes use pointer events and leave
vertical page scrolling available. No autoplay. Reduced-motion preference is
respected. Without JavaScript all images remain visible in source order.
Fixed ratio produces a stable frame; auto uses the tallest image's natural size.
Use similarly proportioned images for the most consistent slider composition.

## Local preview and publication

From the repository:

    preview-saane.cmd

Open http://127.0.0.1:1313/SAANE/projects/editorial-example/
or http://127.0.0.1:1313/SAANE/portofolio.html.
The /SAANE/ prefix comes from the existing baseURL.

For production validation:

    hugo
    python -m unittest discover -s scripts -p "test_*.py"

The current GitHub Pages workflow builds Hugo on push to main. Review draft
status and publication rights before committing/pushing. No deployment was
performed for this implementation. The existing noindex policy is retained.

## Known boundaries

The example is fictional, draft-only, and uses local SVG test illustrations,
not claimed architectural photographs. Replace these with your project assets.
This project authoring route uses standard Markdown, not Research's Obsidian-only
syntax converter. Native wikilinks/note embeds are not resolved here.
Legacy JSON portfolio links remain as supplied; their missing detail pages are
outside this system migration. Existing taxonomy layout warnings remain.

## External vault project bridge — updated 15 November 2026

The bridge now also imports projects from the existing external Obsidian vault.
For a new note, set these properties:

    publish: true
    website_section: projects
    slug: my-project
    draft: false

Add title and the existing project properties. Place the intended hero as the
first image in the body. Local Markdown images, Obsidian image embeds and base64
JPG/PNG/GIF/WebP images are supported. Referenced images are copied into the
generated Page Bundle. The first body image overrides hero; old template
shortcodes using that hero filename use the extracted image too.
If no body image exists, the first editorial-image or hero property is used.
Note embeds and unresolved wikilinks are rejected; use standard Markdown links.

Run preview-saane.cmd and save the note. Preview:
http://127.0.0.1:1313/SAANE/portofolio.html
draft:true requires a draft-enabled server. publish:false withdraws a managed
page as a draft. Missing/ambiguous assets retain the previous successful output.
Edit the source note, not generated bundles; slug changes require migration.
No internet deployment is automatic.

Cendrawasih is explicitly approved in the local manifest so its existing note
works without changing the original file. New notes require the properties above.

Canonical startup/stop and publication semantics: see [Obsidian autosync](obsidian-autosync.md). Port 1314 is retired; the managed preview on 1313 includes drafts and excludes publish:false pages.

## Optional cell typography and alignment

All new attributes are optional and independent. Existing cells keep their
appearance and Markdown/media rendering. The existing span default of 4 is retained.

| Attribute | Accepted values | When omitted |
|---|---|---|
| span | 1, 2, 3, 4 | Existing default: 4 |
| align | left, center, right, justify | Existing inherited text alignment |
| valign | top, center, bottom | Existing top alignment |
| font-size | Positive decimal plus px, rem or em, e.g. 14px, 1rem, 1.2em | Existing text size |
| font-family | sans-serif, Arial, Helvetica, Jost, Poppins (case-insensitive) | Existing Arial/Helvetica/sans-serif stack |

Jost and Poppins use the site's existing local font files. Arial and Helvetica
use system fonts with fallbacks. Arbitrary font lists, CSS functions, percentages,
unitless/zero/negative sizes, and CSS fragments are rejected with Hugo build errors.
An explicitly empty optional attribute is invalid; omit it to keep defaults.

Examples (put the desired opening line before content and close with cell):

    {{< cell span="2" >}}
    Default appearance.
    {{< /cell >}}

    {{< cell span="2" valign="center" >}}
    Vertically centered.
    {{< /cell >}}

    {{< cell span="2" align="right" >}}
    Right-aligned text.
    {{< /cell >}}

    {{< cell span="2" font-size="18px" >}}
    Larger body text.
    {{< /cell >}}

    {{< cell span="2" font-family="sans-serif" >}}
    Site sans-serif text.
    {{< /cell >}}

    {{< cell span="2" valign="center" align="right" font-size="18px" font-family="sans-serif" >}}
    Combined settings with **Markdown**.
    {{< /cell >}}

Vertical alignment positions the whole cell within its grid row, whose height is
determined by its tallest cell. It works alongside images and sliders without
changing their markup. In a one-column mobile grid there is generally no spare
row height, so alignment has no visible offset; reading order remains unchanged.

font-size changes the cell's inherited body size. Existing explicit heading,
table and caption sizes remain intact to preserve hierarchy. font-family is
inherited within the cell. align affects text, not image dimensions or slider
controls; tables retain their column alignment. These settings never affect
neighboring cells or other pages.
