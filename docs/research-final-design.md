# SAANE Research: Modernist Architectural Editorial

Research article styling belongs to `static/research/research.css`. Shared site CSS and mobile CSS are unchanged by this revision. Article content, render hooks, heading levels, and the publishing workflow are unchanged.

## Fonts

- Jost upright variable 100-900: `static/research/fonts/JostVariable.ttf`, downloaded 2026-12-06 from https://raw.githubusercontent.com/google/fonts/main/ofl/jost/Jost%5Bwght%5D.ttf. Existing `LICENSE-jost.txt` contains the OFL license. This provides a genuine 500 weight instead of substituting the previous 400/600 static assets.
- Inter upright/italic variable fonts remain locally hosted, with provenance in `research-editorial-fonts.md`.
- Legacy font assets are retained. Research fonts are loaded through `fonts.css`; non-Research pages keep their existing font loading.
- Code remains monospace; math remains KaTeX.

## Tokens

Paper #FFFFFF; heading #202020; body #363636; secondary #737373; rule #D8D8D2; panel #F7F7F5.

Reading width 680px, wide media 1040px, desktop rail 216px, rail gap 56px, page inset 32px. At 1024-1279px the rail is 144px, gap 32px, inset 24px. Below 1024px the rail is replaced by the existing accessible collapsible TOC. Phone padding is 24px.

H1/H2/H3: Jost 44/30/24px, 500, line-height 1.15/1.25/1.3. H4/H5/H6: Inter 19/16/14px, 600, line-height 1.4/1.4/1.5. Body 15px/1.8; summary 15px/1.7; table 13px/1.6; caption 12px/1.5; footnote 12px/1.6; metadata Jost 12px/1.5. Below 768px headings become 32/26/22/18/16/14px.

Heading top/bottom gaps: H1 0/16; H2 64/20; H3 48/16; H4 32/12; H5 24/10; H6 20/8px. Paragraph 20px, figure 28px, table 24px, equation 16px. Equation wrapper padding and KaTeX display margins are zero to avoid compounded spacing.

## TOC

Fixed desktop rail, aligned to the page inset. Anonymous Hugo root list wrappers contribute no extra indentation; actual nested lists keep 12px indentation. Both TOCs retain authored anchors and semantic nesting. A small passive scroll handler updates `aria-current="location"` without intercepting anchor navigation. Mobile TOC retains native details/summary keyboard interaction.

## Deliberate deviation

Letter spacing remains 0 throughout, including headings and metadata, rather than the proposed negative/positive tracking values, to retain the workspace typography constraint. No automatic uppercase or decorative H2 borders are used.

## Verification

Chrome runtime checks covered PyroSim and Pathfinder at 1920, 1440, 1280, 1024, 768, and 390px, with identical 1000px viewport heights and device scale factor 1 for before/after captures. Reading width is 680px at every tested width except 390px, where the 24px insets and scrollbar leave 327px. No document horizontal overflow occurred. Wide media reaches 1040px at 1440/1920px and contracts to available space.

Chrome's platform-font inspection confirms JostRoman-Medium for H1 and Inter Variable Text/SemiBold for body/strong. H1-H6 computed sizes match the desktop and mobile scale. Body is 15px/27px, table 13px/20.8px, caption 12px/18px, and footnote 12px/19.2px. Missing heading levels were tested with temporary browser-memory fixtures, not authored content.

Logo and first TOC link share x=32px at desktop widths and x=24px at 1024px in both articles. Real nested links indent 12px. Keyboard navigation, native mobile details/summary, anchors, and active location state passed. Anonymous Hugo wrappers are visually flattened at every depth while semantic HTML and authored heading levels remain untouched.

HRR and HRRPUA render in KaTeX at 16.5px with 16px margins, zero wrapper padding, and zero generated display margins. All 38 PyroSim and 12 Pathfinder images decode successfully after lazy images are brought into the test. Tables scroll within their wrappers on mobile. Six existing video iframes retain 16:9 sizing (680x382.5 desktop; 327x183.94 phone); remote video playback is not certified. Mermaid rendered using a browser-only fixture.

Research changes do not edit shared styles.css, mobile.css, Home/Profile/Portfolio templates, render hooks, article Markdown, or publishing scripts. Existing legacy font files remain. No generated public/public-preview file was edited directly.

Build passed with pre-existing missing taxonomy/term template and raw-HTML omission warnings. PyroSim's first YouTube iframe has a malformed ID containing Markdown link syntax; it remains an authored-content/publishing issue outside this styling change. Some table source labels remain concatenated due existing raw HTML handling.

Secondary #737373 has 4.74:1 contrast on white, but 4.42:1 on panel #F7F7F5. The latter combination is below 4.5:1 for small text; the approved color tokens were retained rather than silently changing the palette.

Verification artifacts are in the local temporary `saane-editorial-review` directory: before/after screenshots, final-runtime.json, media.json, and final-checks.json. Font dependency remains local at runtime; the Jost source is the official Google Fonts repository linked above.
