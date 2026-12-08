# Research editorial fonts

Research articles self-host Inter variable upright and italic WOFF2 files.
Source: https://rsms.me/inter/ (official distribution), retrieved 2026-12-06.
Files: https://rsms.me/inter/font-files/InterVariable.woff2 and
https://rsms.me/inter/font-files/InterVariable-Italic.woff2.
License: SIL Open Font License 1.1, included as
`static/research/fonts/LICENSE-inter.txt` from https://github.com/rsms/inter.
No external font service is needed by Research article pages.

The font-face declarations live only in `static/research/research.css`.
Existing Jost remains for branding, navigation and metadata. KaTeX and
monospace families are not replaced. Research Mermaid uses Inter after loading
the font. Home, Profile, Portfolio and the Research index keep their existing fonts.

Research article responsive/type rules are owned by research.css, not mobile.css.
The single-article template uses its own sr-layout/sr-rail/sr-main instead of the
legacy fixed-rail shell. At 1024px a compact rail leaves room for the reading
column; below 1024px native details exposes the mobile/tablet contents.
All heading sizes remain fixed across widths. Reading width is capped at 760px;
wide images/gallery at 1040px, both constrained by their available container.
