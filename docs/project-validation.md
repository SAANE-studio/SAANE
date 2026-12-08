# Project system validation — 15 November 2026

## Executed checks

- Hugo Extended 0.169.0 confirmed.
- Initial git status clean; no AGENTS.md found in project/ancestor paths checked.
- hugo --destination public: PASS, 16 pages, no draft bundle resources.
- hugo --buildDrafts --destination public-preview: PASS, 22 pages, 4 bundle resources.
- python -m unittest discover -s scripts -p "test_*.py": PASS, 18 importer tests.
- python scripts/check_project_build.py: PASS, 6 generated-output tests.
- git diff --check: PASS.

Browser checks at widths 1280, 800 and 390:
- Four/two/one grid columns confirmed; no horizontal document overflow.
- DOM order and sequential cell placement confirmed, including intentional gap.
- Nested Markdown headings, emphasis, list, table and section link rendered.
- Empty construction metadata omitted.
- All example image elements loaded after scrolling; local bundle paths include /SAANE/.
- Fixed 3:4 image and 16:9 slider ratios confirmed after CSS escaping correction.
- Drawing retains natural ratio with contain.
- Slider next button, End key and thumbnail navigation update the visible slide/counter.
- Portfolio preview lists the draft bundle and opens the correct project URL.
- Production portfolio excludes the draft example.
- Desktop/mobile visual inspection performed; preview tab left open.

## Remaining limitations

Touch swipe handler is implemented but not physically tested on a touch device.
No screen-reader session was performed; semantic controls and accessible names were inspected.
Example assets are schematic local SVG illustrations, not project photography.
Existing taxonomy layout warning persists; draft categories also emit the related
term-layout warning. These do not fail the build. Legacy six JSON project links
have no corresponding detail pages in the inspected content; preserved unchanged.
No real project was migrated, no original Obsidian file was edited, and nothing
was committed, pushed or deployed.

Preview: http://127.0.0.1:1314/SAANE/projects/editorial-example/
Existing Research preview on port 1313 remains untouched.

## Changed files

- Modified: .gitignore
- Modified: README.md
- Modified: layouts/page/portfolio.html
- Created: archetypes/projects/index.md
- Created: content/projects/_index.md
- Created: content/projects/editorial-example/courtyard.svg
- Created: content/projects/editorial-example/exterior.svg
- Created: content/projects/editorial-example/hero.svg
- Created: content/projects/editorial-example/index.md
- Created: content/projects/editorial-example/section.svg
- Created: docs/project-publishing.md
- Created: extras/obsidian/project-template.md
- Created: layouts/partials/projects/editorial-image-body.html
- Created: layouts/partials/projects/hero.html
- Created: layouts/partials/projects/image-slider-body.html
- Created: layouts/partials/projects/metadata.html
- Created: layouts/partials/projects/resource.html
- Created: layouts/projects/_markup/render-image.html
- Created: layouts/projects/_markup/render-table.html
- Created: layouts/projects/list.html
- Created: layouts/projects/single.html
- Created: layouts/shortcodes/cell.html
- Created: layouts/shortcodes/editorial-grid.html
- Created: layouts/shortcodes/editorial-image.html
- Created: layouts/shortcodes/image-slider.html
- Created: layouts/shortcodes/project-intro.html
- Created: scripts/check_project_build.py
- Created: static/projects/editorial.css
- Created: static/projects/slider.css
- Created: static/projects/slider.js
- Created: docs/project-validation.md
