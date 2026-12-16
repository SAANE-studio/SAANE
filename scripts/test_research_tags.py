"""Native Research tags and related ranking; all writes use disposable vaults."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
import yaml
from publish_sync import metadata, normalize_tags, sync

ROOT = Path(__file__).resolve().parents[1]

class RelatedParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.inside = False; self.links = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'nav' and attrs.get('class') == 'sr-related': self.inside = True
        if self.inside and tag == 'a': self.links.append(attrs['href'])
    def handle_endtag(self, tag):
        if tag == 'nav': self.inside = False

class ResearchTagsTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(normalize_tags(['#Fire-Safety', 'fire-safety', ' Fire / PyroSim ', 'Evacuation', 'Fire Safety', 'ＣＡＤ', '']), ['fire-safety', 'fire/pyrosim', 'evacuation', 'cad'])
        self.assertEqual(normalize_tags('#Fire/Smoke, EVACUATION'), ['fire/smoke', 'evacuation'])
        self.assertEqual(normalize_tags(None), [])
        for bad in [123, {'a':'b'}, [True]]:
            with self.assertRaises(ValueError): normalize_tags(bad)

    def test_sync_and_related(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory); root = base/'site'; vault = base/'vault'
            root.mkdir(); vault.mkdir()
            manifest = base/'manifest.json'
            manifest.write_text(json.dumps({'vault':str(vault)}))
            shutil.copy2(ROOT/'hugo.toml', root/'hugo.toml')
            def note(slug, tags=None, **fields):
                data = dict(title=slug, slug=slug, category='AEC Software', website_section='research', publish=True, date='2025-01-01')
                if tags is not None: data['tags'] = tags
                data.update(fields)
                target = vault/(slug+'.md')
                target.write_text('---\n'+yaml.safe_dump(data)+'---\n\nResearch body.\n', encoding='utf-8')
                return target
            current = note('current', ['#Fire/PyroSim', 'Evacuation', 'evacuation'])
            original = current.read_bytes()
            note('best-old', ['fire/pyrosim','evacuation'])
            note('best-new', ['fire/pyrosim','evacuation'], date='2026-01-01')
            note('one-new', ['evacuation'], date='2026-04-01')
            note('one-old', ['fire/pyrosim'], date='2024-01-01')
            note('fifth', ['evacuation'], date='2023-01-01')
            note('unrelated', ['architecture'])
            note('draft', ['fire/pyrosim','evacuation'], draft=True)
            note('withdrawn', ['fire/pyrosim','evacuation'])
            note('future', ['fire/pyrosim','evacuation'], date='2099-01-01')
            sync(root,manifest)
            note('withdrawn', ['fire/pyrosim','evacuation'], publish=False)
            sync(root,manifest)
            self.assertEqual(__import__('re').sub(rb'(?m)^article_id: [^\r\n]+\r?\n',b'',current.read_bytes()), original)
            front,_=metadata((root/'content/research/current.md').read_text())
            self.assertEqual(front['tags'], ['fire/pyrosim','evacuation'])
            self.assertEqual(front['category'], 'AEC Software')
            self.assertTrue(metadata((root/'content/research/draft.md').read_text())[0]['draft'])
            shutil.copytree(ROOT/'layouts',root/'layouts')
            shutil.copytree(ROOT/'data',root/'data')
            for name in ['mobile.css','research/research.css','research/fonts.css','research/toc.js','research/mermaid.js']:
                target=root/'static'/name; target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(ROOT/'static'/name,target)
            hugo=os.environ.get('HUGO_BIN') or shutil.which('hugo')
            self.assertTrue(hugo, 'Hugo is required for related-render tests')
            result=subprocess.run([hugo,'--source',str(root),'--destination',str(base/'output'),'--buildDrafts','--buildFuture'],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            parser=RelatedParser();parser.feed((base/'output/research/current/index.html').read_text(encoding='utf-8'))
            expected=['/SAANE/research/'+name+'/' for name in ['best-new','best-old','one-new','one-old']]
            self.assertEqual(parser.links,expected*2)
            parser=RelatedParser();parser.feed((base/'output/research/unrelated/index.html').read_text(encoding='utf-8'))
            self.assertEqual(parser.links,[])
            # Removing native tags removes stale output; adding tags again restores them.
            note('current');sync(root,manifest)
            self.assertNotIn('tags',metadata((root/'content/research/current.md').read_text())[0])
            note('current',['#FIRE/PyroSim']);sync(root,manifest)
            self.assertEqual(metadata((root/'content/research/current.md').read_text())[0]['tags'],['fire/pyrosim'])
            before=(root/'content/research/current.md').read_bytes()
            note('current',[123])
            with self.assertRaises(ValueError):sync(root,manifest)
            self.assertEqual((root/'content/research/current.md').read_bytes(),before)

if __name__=='__main__': unittest.main()
