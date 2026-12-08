"""Focused publishing lifecycle tests with a disposable vault and Hugo server."""
import json, shutil, socket, subprocess, tempfile, time, unittest
from pathlib import Path
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
import yaml
from publish_sync import sync, metadata
from preview_saane import preview_url, WatcherLock
ROOT=Path(__file__).resolve().parents[1]

class PublishingTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name);self.root=self.base/"site";self.vault=self.base/"vault"
        self.root.mkdir();self.vault.mkdir()
        self.manifest=self.base/"manifest.json"
        self.manifest.write_text(json.dumps({"vault":str(self.vault)}))
        (self.root/"hugo.toml").write_text("baseURL = 'http://example.test/SAANE/'\n")
        (self.vault/"hero.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 50"><rect width="100" height="50"/></svg>')
    def note(self,name="Project.md",**overrides):
        front={"publish":True,"website_section":"projects","slug":"test-project","title":"New project","category":"Public"}
        front.update(overrides)
        (self.vault/name).write_text("---\n"+yaml.safe_dump(front)+"---\n\n![Hero](hero.svg)\n\nProject body.\n",encoding="utf-8")
    def test_properties_and_withdrawal(self):
        self.note()
        sync(self.root,self.manifest)
        target=self.root/"content/projects/test-project/index.md"
        front,_=metadata(target.read_text())
        self.assertFalse(front["draft"]);self.assertTrue(front["publish"])
        self.assertEqual(front["categories"],["Public"])
        self.assertTrue((target.parent/front["hero"]).exists())
        self.assertEqual(sync(self.root,self.manifest),0)
        self.note(publish=False);sync(self.root,self.manifest)
        front,_=metadata(target.read_text())
        self.assertEqual(front["build"],{"render":"never","list":"never","publishResources":False})
        self.assertFalse(front["publish"])
        self.assertTrue((self.root/".saane-preview/backups/content/projects/test-project/index.md").exists())
        self.note();sync(self.root,self.manifest)
        self.assertNotIn("build",metadata(target.read_text())[0])
    def test_research_withdraw_and_republish(self):
        self.note("Research.md",website_section="research",slug="research-test",title="Research",category="Simulation")
        sync(self.root,self.manifest)
        target=self.root/"content/research/research-test.md"
        self.assertIn("research-image",target.read_text())
        self.note("Research.md",website_section="research",slug="research-test",publish=False)
        sync(self.root,self.manifest)
        self.assertFalse(metadata(target.read_text())[0]["publish"])
        self.note("Research.md",website_section="research",slug="research-test")
        sync(self.root,self.manifest)
        self.assertNotIn("build",metadata(target.read_text())[0])
    def test_attachment_and_invalid_input_preserves_output(self):
        (self.vault/"drawing.pdf").write_bytes(b"%PDF-1.4 test")
        self.note()
        path=self.vault/"Project.md"
        path.write_text(path.read_text()+"\n[Drawing](drawing.pdf)\n")
        sync(self.root,self.manifest)
        target=self.root/"content/projects/test-project/index.md";before=target.read_bytes()
        self.assertEqual(len(list(target.parent.glob("attachment-*.pdf"))),1)
        path.write_text(path.read_text()+"\n![[missing.jpg]]\n")
        with self.assertRaises(ValueError):sync(self.root,self.manifest)
        self.assertEqual(target.read_bytes(),before)
    def test_duplicate_slug_and_boolean_validation(self):
        self.note();self.note("Other.md")
        with self.assertRaisesRegex(ValueError,"Duplicate"):sync(self.root,self.manifest)
        self.note("Other.md",slug="other",publish="false")
        with self.assertRaisesRegex(ValueError,"checkbox"):sync(self.root,self.manifest)
    def test_canonical_url(self):
        self.assertEqual(preview_url(self.root),"http://127.0.0.1:1313/SAANE/portofolio.html")
    @unittest.skipUnless(shutil.which("hugo"),"Hugo required")
    def test_live_hugo_discovers_updates_and_withdraws_without_restart(self):
        # Real templates/listing, disposable source notes. Never writes the user's vault.
        shutil.copytree(ROOT/"layouts",self.root/"layouts")
        shutil.copytree(ROOT/"data",self.root/"data")
        (self.root/"content").mkdir(exist_ok=True)
        shutil.copy2(ROOT/"content/portofolio.md",self.root/"content/portofolio.md")
        (self.root/"static").mkdir()
        self.note("Research.md",website_section="research",slug="research-test",title="Research",category="Simulation")
        sync(self.root,self.manifest)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
        with (self.base/"hugo.log").open("w") as log:
            server=subprocess.Popen(["hugo","server","--source",str(self.root),"--bind","127.0.0.1","--port",str(port),
                "--buildDrafts","--renderToMemory","--disableFastRender","--cleanDestinationDir"],stdout=log,stderr=subprocess.STDOUT)
            try:
                def read(path):
                    try:
                        with urlopen("http://127.0.0.1:"+str(port)+"/SAANE/"+path,timeout=2) as response:
                            return response.status,response.read().decode(errors="replace")
                    except HTTPError as error:return error.code,""
                    except URLError:return 0,""
                def wait_for(path,predicate):
                    deadline=time.monotonic()+25
                    while time.monotonic()<deadline:
                        result=read(path)
                        if predicate(*result):return result
                        if server.poll() is not None:break
                        time.sleep(.25)
                    self.fail("Live preview failed: "+path+"\n"+(self.base/"hugo.log").read_text()[-4000:])
                wait_for("research/research-test/",lambda status,text:status==200 and "Research" in text)
                # Add a completely new Page Bundle while the same server is running.
                self.note(draft=True);sync(self.root,self.manifest)
                wait_for("portofolio.html",lambda status,text:status==200 and "New project" in text)
                wait_for("projects/test-project/",lambda status,text:status==200 and "Project body" in text)
                hero=metadata((self.root/"content/projects/test-project/index.md").read_text())[0]["hero"]
                wait_for("projects/test-project/"+hero,lambda status,text:status==200)
                # Change both title and asset; no server restart.
                (self.vault/"hero.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80"></svg>')
                self.note(title="Updated project");sync(self.root,self.manifest)
                wait_for("portofolio.html",lambda status,text:status==200 and "Updated project" in text)
                newhero=metadata((self.root/"content/projects/test-project/index.md").read_text())[0]["hero"]
                self.assertNotEqual(hero,newhero)
                wait_for("projects/test-project/"+newhero,lambda status,text:status==200)
                self.note(publish=False);sync(self.root,self.manifest)
                wait_for("portofolio.html",lambda status,text:status==200 and "test-project" not in text)
                wait_for("projects/test-project/",lambda status,text:status==404)
                wait_for("projects/test-project/"+newhero,lambda status,text:status==404)
                self.assertIsNone(server.poll())
            finally:
                server.terminate();server.wait(timeout=10)

class LockTests(unittest.TestCase):
    def test_os_lock_and_release(self):
        with tempfile.TemporaryDirectory() as directory:
            lock=WatcherLock(Path(directory))
            script="from pathlib import Path;from preview_saane import WatcherLock;lock=WatcherLock(Path("+repr(directory)+"));lock.close()"
            import sys,os
            env=dict(os.environ,PYTHONPATH=str(ROOT/"scripts"))
            result=subprocess.run([sys.executable,"-c",script],env=env,capture_output=True)
            self.assertNotEqual(result.returncode,0)
            lock.close()
            result=subprocess.run([sys.executable,"-c",script],env=env,capture_output=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertTrue((Path(directory)/"watcher.lock").exists())

if __name__=="__main__":unittest.main()

