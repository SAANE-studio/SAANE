---
title: "Courtyard Study"
subtitle: "Editorial system demonstration"
project_number: "DEMO"
hero: "hero.svg"
hero_alt: "Conceptual courtyard pavilion illustration"
hero_position: "center center"
location: "Demonstration only"
design: "SAANE — test content"
year: 2026
categories: [Architecture, Study]
featured: true
draft: false
---

{{< project-intro >}}
This fictional project demonstrates the portfolio publishing system. The local illustrations are test assets, not photographs or documentation of a built project.

Write the project description here in **ordinary Markdown**. Project information alongside this text comes directly from the properties above.
{{< /project-intro >}}

{{< editorial-grid >}}
{{< cell span="2" >}}
## A sequence of spaces

Text and media follow their written order. This two-column cell includes **emphasis**, a [section link](#material-study), and a nested list.

- Arrival
  - Covered threshold
- Courtyard
{{< /cell >}}

{{< cell span="2" >}}
| Space | Area (m²) |
|---|---:|
| Living | 48 |
| Studio | 32 |
{{< /cell >}}

{{< cell span="3" >}}
{{< editorial-image src="exterior.svg" alt="Conceptual exterior pavilion" ratio="auto" caption="01 — Exterior study; local test illustration." >}}
{{< /cell >}}

{{< cell span="1" >}}
{{< editorial-image src="courtyard.svg" alt="Courtyard volume study" ratio="3:4" fit="cover" caption="02 — Cropped composition demonstration." >}}
{{< /cell >}}

{{< cell span="4" >}}
{{< image-slider images="hero.svg,courtyard.svg,exterior.svg" alts="Pavilion overview|Courtyard study|Exterior study" ratio="16:9" thumbnails="true" title="Three conceptual views" caption="03 — Use arrows, thumbnails, or swipe to explore." >}}
{{< /cell >}}

{{< cell span="1" >}}
### Material study
This narrow text cell intentionally leaves space when the next component cannot fit.
{{< /cell >}}

{{< cell span="4" >}}
{{< editorial-image src="section.svg" alt="Schematic section through living space, court and studio" fit="contain" ratio="auto" caption="04 — Architectural drawing, uncropped; not to scale." >}}
{{< /cell >}}

{{< cell span="2" >}}
![Pavilion in standard Markdown](exterior.svg "05 — Standard Markdown also resolves Page Resources.")
{{< /cell >}}
{{< /editorial-grid >}}
