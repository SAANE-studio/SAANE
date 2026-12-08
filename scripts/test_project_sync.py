import base64,tempfile,unittest
from pathlib import Path
from project_sync import convert_project
class ProjectTests(unittest.TestCase):
    def test_data_hero(self):
        with tempfile.TemporaryDirectory() as d:
            uri="data:image/jpg;base64,%20"+base64.b64encode(bytes([255,216,255])+b"test").decode()
            result=convert_project({"title":"Test","hero":"hero.jpg","draft":False},'![]('+uri+')\n{{< editorial-image src="hero.jpg" >}}',"Test.md","test",Path(d),[])
            page=result[Path("content/projects/test/index.md")].decode()
            self.assertNotIn("data:image",page)
            self.assertNotIn("hero.jpg",page)
            self.assertIn("draft: false",page)
            self.assertEqual(len(result),2)
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                convert_project({"title":"Test"},"![[missing.jpg]]","Test.md","test",Path(d),[])
    def test_private_comment(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/"real.jpg").write_bytes(b"image")
            result=convert_project({"title":"Test"},"%% ![[private.jpg]] %%\n![[real.jpg]]","Test.md","test",Path(d),["real.jpg"])
            self.assertNotIn("private.jpg",result[Path("content/projects/test/index.md")].decode())
if __name__=="__main__":unittest.main()
