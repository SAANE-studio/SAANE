# Image captions: Obsidian to Hugo

This is the caption reference for Portfolio (`projects`) and Research. Edit the
Obsidian source note; do not edit generated articles in `content/`.

## Recommended syntax in both sections

```markdown
![Accessible description](image.png "Visible image caption")
![Accessible description](<Attachments/image with spaces.png> "Visible image caption")
```

The bracket text is alt text. The quoted title becomes the visible website
caption. Obsidian may display that title as a tooltip; the website displays it
below the image. Each image needs its own title. Omitting the title creates no
caption or empty caption spacing. Use a single-quoted title when the caption
contains double quotes: `![Plan](plan.png 'The "north" entrance')`.

The Research importer retains the title as `research-image caption`. Portfolio
retains it for the image render hook. Captions are attached to individual images
inside a figure or an accessible figure container, including inside grid cells.

## Existing component syntax

Portfolio, with optional dimensions and cropping behavior preserved:

```markdown
{{< editorial-image src="Attachments/plan.png" alt="Ground floor plan" ratio="auto" fit="contain" caption="Ground floor plan" >}}
```

For multiple columns, keep each image and caption in the same cell:

```markdown
{{< editorial-grid >}}
{{< cell span="2" align="right" >}}
{{< editorial-image src="Attachments/plan.png" alt="Plan" caption="Ground floor" >}}
{{< /cell >}}
{{< cell span="2" >}}
![Section through courtyard](Attachments/section.png "Section A–A")
{{< /cell >}}
{{< /editorial-grid >}}
```

Cell alignment applies to its prose; image captions use their own alignment. The first
Portfolio body image still supplies the hero and is suppressed in body Markdown,
as before. Use `editorial-image` to show an explicitly captioned body copy.

Research's existing shortcode accepts published image URLs (not unresolved
Obsidian attachment paths). Prefer the Markdown syntax above for local vault
attachments so the importer resolves and copies them automatically.

```markdown
{{< research-image src="/images/example.png" alt="Diagram" size="large" caption="Visible caption" >}}

{{< research-gallery >}}
{{< research-image src="/images/a.png" alt="First diagram" caption="First caption" >}}
{{< research-image src="/images/b.png" alt="Second diagram" caption="Second caption" >}}
{{< /research-gallery >}}
```

Existing `number`, `source`, and `source_url` fields remain supported.
`research-comparison` retains `on_caption` and `off_caption`, one per image.
`image-slider caption="…"` remains a shared carousel caption, now immediately
below the image area and before controls. It does not define individual slide
captions; use separate images when each needs its own description.

## Backward compatibility

- `![[image.png]]`, `![[image.png|360]]`, and existing aliases remain accepted.
  A wiki alias or numeric size is **not** a visible caption. Existing size
  handling is unchanged (Research maps numeric widths to its existing size
  categories; Portfolio retains its full-cell sizing).
- A separate italic paragraph below an image remains ordinary prose. It is not
  automatically consumed as a caption, because it can be commentary, a source,
  or other article content. Move intended caption text into the quoted title or
  the component's `caption` parameter.
- Existing component captions remain supported. No article migration is required.
- Table captions, media captions, Mermaid fallbacks and legends retain their own
  styles. Alt text is never automatically copied to a visible caption.

## Website appearance

Centered by default relative to the individual image; italic; `0.85rem`; weight `400`;
line height `1.5`; color `#666666`; image-to-caption gap `8px`. These settings are
the same on desktop and mobile. Image widths, aspect ratios, cropping options,
grid spans and gallery breakpoints remain controlled by existing components.

## Optional caption alignment

Add `caption-align="left"`, `caption-align="center"`, or `caption-align="right"`
to `editorial-image`, `research-image`, `research-comparison`, or `image-slider`.
Omitting it keeps the default `center`. Other values stop the Hugo build with a
clear error. This setting applies on desktop and mobile and changes only the
caption alignment, independently of cell/prose alignment.

```markdown
{{< editorial-image src="Attachments/plan.png" alt="Plan" caption="Ground floor" caption-align="left" >}}
{{< editorial-image src="Attachments/section.png" alt="Section" caption="Section A–A" caption-align="center" >}}
{{< research-image src="/images/example.png" alt="Diagram" caption="Diagram caption" caption-align="right" >}}
```

In a gallery, set it separately on each image. For `research-comparison` it
applies to both captions; use `research-gallery` with separate `research-image`
components if each needs a different alignment. For `image-slider` it applies
to the shared carousel caption. Standard Markdown image titles remain centered;
use a shortcode when you need a different alignment. Wikilink syntax is unchanged.

Implementation and validation: [Caption audit](image-caption-audit-20261216.md).
