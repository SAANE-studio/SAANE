"""Validate generated project HTML after hugo --buildDrafts --destination public-preview."""
from pathlib import Path
from html.parser import HTMLParser
import unittest

ROOT = Path(__file__).resolve().parents[1]
class Document(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.tags=[]; self.feed(text)
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

class ProjectBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path=ROOT/"public-preview/projects/editorial-example/index.html"
        cls.html=cls.path.read_text(encoding="utf-8")
        cls.doc=Document(cls.html)
    def test_no_unrendered_content(self):
        for token in ("EPCOMPONENT", "ZgotmplZ", "{{<", "raw HTML omitted"):
            self.assertNotIn(token, self.html)
    def test_bundle_assets_exist(self):
        for tag, attrs in self.doc.tags:
            if tag == "img":
                src=attrs["src"]
                self.assertTrue(src.startswith("/SAANE/"))
                self.assertTrue((ROOT/"public-preview"/src.removeprefix("/SAANE/")).is_file(),src)
    def test_markdown_and_metadata(self):
        for token in ("<strong>", "<table>", "<ul>", "<dt>Location</dt>", "<dt>Year</dt>"):
            self.assertIn(token,self.html)
        self.assertNotIn("<dt>Construction</dt>",self.html)
    def test_cell_sequence(self):
        cells=[a["class"] for t,a in self.doc.tags if "ep-cell" in a.get("class","").split()]
        self.assertEqual(cells,["ep-cell ep-span-"+str(i) for i in (2,2,3,1,4,1,4,2)])
    def test_slider_and_ratios(self):
        slides=[a for t,a in self.doc.tags if a.get("class")=="ep-slide"]
        self.assertEqual(len(slides),3)
        self.assertIn("aspect-ratio:3 / 4",self.html)
        self.assertIn("--ep-ratio:16 / 9",self.html)
        self.assertIn('aria-live="polite"',self.html)
    def test_listing_and_draft_exclusion(self):
        preview=(ROOT/"public-preview/portofolio.html").read_text(encoding="utf-8")
        production=(ROOT/"public/portofolio.html").read_text(encoding="utf-8")
        self.assertIn("/SAANE/projects/editorial-example/",preview)
        # The author may publish the example; honor its current source property.
        from publish_sync import metadata
        front,_=metadata((ROOT/"content/projects/editorial-example/index.md").read_text(encoding="utf-8"))
        self.assertEqual("/SAANE/projects/editorial-example/" in production, not front.get("draft",False))
if __name__=="__main__": unittest.main()

