# Technical legends and display equations

Use this syntax directly in an Obsidian Research note. The existing importer preserves the shortcode and its Markdown content. Hugo renders semantic `dl`, `dt`, and `dd` elements; no raw HTML or unsafe Markdown setting is required. The shortcode is intended for Research articles.

```markdown
{{< research-legend >}}
ASET > RSET
: Positive safety margin

ASET = RSET
: No safety margin

ASET < RSET
: Insufficient evacuation time

$t_{evac}$
: Evacuation time used in $RSET = t_{det} + t_{not} + t_{pre} + t_{evac}$.
{{< /research-legend >}}
```

Put each term on its own line, followed by a definition line beginning with a colon and a space. Separate entries with a blank line. Markdown emphasis and inline math (`$...$` or `\(...\)`) use the existing Research render hooks. For continued definitions, indent continuation lines by four spaces. Avoid display equations inside a legend: use normal display blocks outside it.

The shortcode delimiters remain visible in Obsidian source mode; this does not install an Obsidian live-preview plugin. The styled legend is rendered by Hugo. Existing paragraphs and lists are never converted automatically.

## Presentation

Legend: Inter 13px/1.7, two columns (`max-content minmax(0,1fr)`), 24px column gap, 12px row gap, 28px outer margins. Terms are weight 600 and #202020; definitions are weight 400 and #363636. Long terms are bounded to min(240px,40vw) so the definition column retains room. At 480px and below, entries stack with a 4px row gap and 12px additional spacing after each non-final definition. No panels, borders, or bullet markers.

Display equations: 1.2em (18px at the current 15px body), centered, #202020, with 32px outer margins and 24px between consecutive equation blocks. Both adjoining margins are set to 24px to obtain the correct collapsed gap. Wrapper padding and KaTeX display margins remain zero. Horizontal scrolling remains available. Inline math is unchanged.
