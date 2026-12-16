---
title: Caption regression fixture
---
![Markdown alt](/images/caption.svg "Markdown caption")

{{< research-image src="/images/caption.svg" alt="Single" size="small" caption="Single image caption" number="1" source="Example source" >}}

{{< research-gallery >}}
{{< research-image src="/images/caption.svg" alt="A" caption="Gallery A caption" >}}
{{< research-image src="/images/caption.svg" alt="B" caption="Gallery B caption with a longer description that can wrap on small screens" >}}
{{< /research-gallery >}}

{{< research-comparison on_src="/images/caption.svg" off_src="/images/caption.svg" on_caption="On caption" off_caption="Off caption" >}}

{{< research-legend >}}
Term
: Definition remains unchanged.
{{< /research-legend >}}

| Image | Text |
| --- | --- |
| ![Table image](/images/caption.svg "Image inside table") | Data |
