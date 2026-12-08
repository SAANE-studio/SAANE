# SAANE

Hugo source for the SAANE portfolio and Learnings pages.

## Local preview

Install Hugo Extended and Python 3.10+ with PyYAML. For the canonical Obsidian + Hugo preview, run:

    preview-saane.cmd

For Obsidian autosync, configure the local, ignored `scripts/obsidian-publication.json` and run `preview-saane.cmd`. See `docs/obsidian-autosync.md`.

Edit source files in `content`, `data`, `layouts`, and `static`. Do not edit generated files in `public`.

## Project portfolios

See [Project publishing guide](docs/project-publishing.md) for Obsidian authoring,
Page Bundles, the editorial grid, images and sliders. Preview drafts with
preview-saane.cmd (canonical port 1313).

## Publication status

The existing GitHub Pages workflow builds and deploys on push to main or manual
workflow dispatch. The baseURL is https://saane-studio.github.io/SAANE/.
Local edits and local preview do not deploy. Draft content is excluded from the
normal build. Review content before pushing; noindex is currently retained.

The external Obsidian vault, local sync configuration, preview backups and
generated output are excluded from Git.
