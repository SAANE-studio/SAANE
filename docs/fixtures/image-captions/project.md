---
title: Caption regression fixture
hero: hero.svg
---
![Standalone alt](image.svg "Standalone caption")

{{< editorial-grid >}}
{{< cell span="2" align="right" font-size="24px" >}}
{{< editorial-image src="image.svg" alt="Right cell image" caption="Right cell caption" >}}
{{< /cell >}}
{{< cell span="1" align="left" >}}
![Markdown cell alt](image.svg "Markdown cell caption with a longer description that can wrap on small screens")
{{< /cell >}}
{{< cell span="1" align="center" >}}
{{< editorial-image src="image.svg" caption="Square image caption" ratio="1:1" fit="cover" >}}
{{< /cell >}}
{{< /editorial-grid >}}

{{< image-slider images="image.svg,hero.svg" alts="One|Two" caption="Carousel group caption" thumbnails="true" >}}
