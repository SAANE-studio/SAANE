import json, os, tempfile, unittest, unicodedata
from pathlib import Path
from unittest.mock import patch
from obsidian_assets import resolve_reference, rewrite_images, ImportFailure
from import_obsidian import Importer
from project_sync import convert_project
from publish_sync import sync, fingerprint, metadata

class AssetTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.vault=self.root/'vault';self.vault.mkdir()
        self.assets=[]
    def asset(self,name,data=b'fixture'):
        p=self.vault/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
        self.assets.append(name);return p
    def settings(self,folder):
        p=self.vault/'.obsidian/app.json';p.parent.mkdir(exist_ok=True);p.write_text(json.dumps({'attachmentFolderPath':folder}))
    def resolve(self,name,note='Notes/a.md'):
        return resolve_reference(self.vault,self.assets,name,note)
    def test_relative_paths_and_subfolders(self):
        self.asset('Notes/pictures/Plan (north).PNG')
        for ref in ['./pictures/Plan (north).PNG','pictures/Plan%20%28north%29.PNG','../Notes/pictures/Plan (north).PNG']:
            with self.subTest(ref=ref):self.assertEqual(self.resolve(ref),'Notes/pictures/Plan (north).PNG')
    def test_configured_local_attachment_beats_other_basename(self):
        self.asset('Notes/Attachments/plan.png');self.asset('Elsewhere/plan.png')
        self.settings('./Attachments')
        self.assertEqual(self.resolve('plan.png'),'Notes/Attachments/plan.png')
    def test_configured_vault_folder(self):
        self.asset('Media/nested/plan.png');self.asset('Other/nested/plan.png')
        self.settings('Media')
        self.assertEqual(self.resolve('nested/plan.png'),'Media/nested/plan.png')
    def test_same_folder_root_and_unique_suffix(self):
        self.asset('Notes/local.png');self.asset('root.png');self.asset('Elsewhere/deep/unique.png')
        self.assertEqual(self.resolve('local.png'),'Notes/local.png')
        self.assertEqual(self.resolve('root.png'),'root.png')
        self.assertEqual(self.resolve('deep/unique.png'),'Elsewhere/deep/unique.png')
    def test_extension_case_and_unicode(self):
        name='Notes/'+unicodedata.normalize('NFD','Café')+'.PNG'
        self.asset(name)
        self.assertEqual(self.resolve('Café.png'),name)
        self.assertEqual(self.resolve('Café'),name)
    def test_percent_decoded_once(self):
        self.asset('Notes/plan%20name.png')
        self.assertEqual(self.resolve('plan%2520name.png'),'Notes/plan%20name.png')
    def test_ambiguity_never_guesses(self):
        self.asset('One/plan.jpg');self.asset('Two/plan.jpg')
        with self.assertRaisesRegex(ImportFailure,'Ambiguous'):self.resolve('plan.jpg')
        self.asset('Notes/shape.jpg');self.asset('Notes/shape.png')
        with self.assertRaisesRegex(ImportFailure,'Ambiguous'):self.resolve('shape')
    def test_no_suffix_number_guess(self):
        self.asset('Notes/plan.png')
        with self.assertRaises(ImportFailure):self.resolve('plan 1.png')
    def test_explicit_missing_path_does_not_fallback(self):
        self.asset('Other/plan.png')
        with self.assertRaises(ImportFailure):self.resolve('./plan.png')
    def test_unapproved_and_traversal_rejected(self):
        self.asset('Notes/approved.png')
        (self.vault/'secret.png').write_bytes(b'secret')
        for ref in ['secret.png','../../secret.png','C:/secret.png','file:///secret.png']:
            with self.subTest(ref=ref),self.assertRaises(ImportFailure):self.resolve(ref)
        with self.assertRaises(ImportFailure):resolve_reference(self.vault,['../escape.png'],'escape.png','a.md')
    def research(self,body):
        p=self.vault/'Notes/a.md';p.parent.mkdir(exist_ok=True);p.write_text(body,encoding='utf-8')
        m={'vault':str(self.vault),'assets':self.assets,'notes':{'Notes/a.md':{'slug':'a','output':'content/research/a.md','frontmatter':{'title':'A'}}}}
        imp=Importer(m,self.root/'site');imp.run('Notes/a.md')
        return imp.pending
    def project(self,body):
        return convert_project({'title':'A'},body,'Notes/a.md','a',self.vault,self.assets)
    def test_both_workflows_balanced_markdown_and_titles(self):
        self.asset('Notes/Attachments/Plan (north).png',b'north')
        self.asset('Notes/Attachments/space name.webp',b'webp')
        self.settings('./Attachments')
        body='![North](<Plan (north).png> "Drawing title")\n![Space](space%20name.webp)\n![Escaped](Plan\\ \\(north\\).png)'
        for converter in [self.research,self.project]:
            with self.subTest(converter=converter.__name__):
                pending=converter(body)
                self.assertIn(b'north',pending.values());self.assertIn(b'webp',pending.values())
                output=next(v.decode() for k,v in pending.items() if k.suffix=='.md')
                self.assertNotIn('Plan (north).png',output);self.assertIn('North',output)
                self.assertIn('Drawing title',output)
                if converter == self.research:
                    self.assertIn('caption="Drawing title"',output)
    def test_caption_is_separate_from_alt_and_wiki_alias(self):
        self.asset('Notes/plan.png')
        body='![Accessible description](plan.png "Visible & detailed caption")\n\n![[plan.png|360]]\n\n![[plan.png|Alias]]\n\n![No caption](plan.png)'
        for converter in [self.research,self.project]:
            output=next(v.decode() for k,v in converter(body).items() if k.suffix=='.md')
            self.assertEqual(output.count('Visible &'),1)
            self.assertIn('Accessible description',output)
            self.assertNotIn('caption="360"',output)
            self.assertNotIn('caption="Alias"',output)
            self.assertNotIn('caption="No caption"',output)
    def test_research_external_title_and_code_examples_are_retained(self):
        body='![Alt](https://example.com/plan.png "External caption")\n\n`![Example](missing.png "Code title")`'
        output=next(v.decode() for k,v in self.research(body).items() if k.suffix=='.md')
        self.assertIn(body,output)
    def test_all_supported_local_formats_multiple_wikilinks(self):
        body=[]
        for ext in ('png','jpg','jpeg','gif','webp','svg','avif'):
            self.asset('Notes/Attachments/figure.'+ext,ext.encode());body.append('![[figure.'+ext+'|360]]')
        self.settings('./Attachments')
        for converter in [self.research,self.project]:
            pending=converter('\n'.join(body))
            self.assertEqual(len(pending),8)
            self.assertEqual({k.suffix for k in pending if k.suffix!='.md'},{'.'+ext for ext in ('png','jpg','jpeg','gif','webp','svg','avif')})
    def test_extensionless_image_in_both_workflows(self):
        self.asset('Notes/Attachments/drawing.png');self.settings('./Attachments')
        for converter in [self.research,self.project]:self.assertEqual(len(converter('![[drawing]]')),2)
    def test_parens_adjacent_images_and_escaped_literal(self):
        seen=[]
        body=r'![One](a(b).png)![Two](<a b.jpg> "title") \![literal](missing.png)'
        output=rewrite_images(body,lambda ref,raw:seen.append((ref.label,ref.destination,ref.title)) or 'IMAGE')
        self.assertEqual(seen,[('One','a(b).png',''),('Two','a b.jpg','title')])
        self.assertIn('literal',output)
    def test_malformed_reference_not_silently_left_raw(self):
        with self.assertRaises(ImportFailure):self.project('![Broken](file.png')
    def test_config_change_detected(self):
        manifest=self.root/'manifest.json';manifest.write_text(json.dumps({'vault':str(self.vault)}))
        self.settings('./Attachments');before=fingerprint(manifest)
        self.settings('Media');self.assertNotEqual(before,fingerprint(manifest))
    def test_generated_paths_are_not_reverse_resolved(self):
        self.asset('Notes/real.png')
        with self.assertRaises(ImportFailure):self.resolve('image-deadbeef.png')

class AssetLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.base=Path(self.temp.name);self.site=self.base/'site';self.site.mkdir()
        self.vault=self.base/'vault';self.vault.mkdir()
        self.manifest=self.base/'manifest.json';self.manifest.write_text(json.dumps({'vault':str(self.vault)}))
        (self.site/'hugo.toml').write_text("baseURL='http://localhost/SAANE/'")
        self.image=self.vault/'image.png';self.image.write_bytes(b'first')
        self.note=self.vault/'a.md'
        self.note.write_text('---\ntitle: A\npublish: true\nwebsite_section: projects\nslug: a\n---\n![A](image.png)')
        self.target=self.site/'content/projects/a/index.md'
    def test_same_size_timestamp_replacement_changes_hashed_url(self):
        sync(self.site,self.manifest);before=self.target.read_bytes();fp=fingerprint(self.manifest)
        stat=self.image.stat();self.image.write_bytes(b'other');os.utime(self.image,ns=(stat.st_atime_ns,stat.st_mtime_ns))
        self.assertNotEqual(fp,fingerprint(self.manifest))
        sync(self.site,self.manifest);self.assertNotEqual(before,self.target.read_bytes())
        self.assertEqual(sync(self.site,self.manifest),0)
    def test_rename_move_delete_and_recover(self):
        sync(self.site,self.manifest)
        fp=fingerprint(self.manifest);before=self.target.read_bytes()
        folder=self.vault/'nested';folder.mkdir();self.image.rename(folder/'renamed.png')
        self.assertNotEqual(fp,fingerprint(self.manifest))
        with self.assertRaises(ImportFailure):sync(self.site,self.manifest)
        self.assertEqual(before,self.target.read_bytes())
        self.note.write_text(self.note.read_text().replace('image.png','nested/renamed.png'))
        sync(self.site,self.manifest)
        before=self.target.read_bytes();(folder/'renamed.png').unlink()
        with self.assertRaises(ImportFailure):sync(self.site,self.manifest)
        self.assertEqual(before,self.target.read_bytes())
        (folder/'renamed.png').write_bytes(b'restored');sync(self.site,self.manifest)
        self.assertNotEqual(before,self.target.read_bytes())
    def test_locked_write_rolls_back_and_retries(self):
        sync(self.site,self.manifest);before=self.target.read_bytes()
        state=(self.site/'.saane-preview/managed.json').read_bytes()
        self.image.write_bytes(b'replacement')
        original=os.replace
        def fail(source,target):
            if Path(target)==self.target:raise PermissionError('simulated destination lock')
            return original(source,target)
        with patch('publish_sync.os.replace',side_effect=fail),self.assertRaises(PermissionError):
            sync(self.site,self.manifest)
        self.assertEqual(before,self.target.read_bytes())
        self.assertEqual(state,(self.site/'.saane-preview/managed.json').read_bytes())
        sync(self.site,self.manifest);self.assertNotEqual(before,self.target.read_bytes())
    def test_source_changes_during_stage_blocks_commit(self):
        original=fingerprint
        calls=0
        def changing(path):
            nonlocal calls
            calls+=1
            if calls==3:self.image.write_bytes(b'changed during staging')
            return original(path)
        with patch('publish_sync.fingerprint',side_effect=changing),self.assertRaisesRegex(ValueError,'staging'):
            sync(self.site,self.manifest)
        self.assertFalse(self.target.exists())
        sync(self.site,self.manifest);self.assertTrue(self.target.exists())
    def test_stale_state_path_cannot_write_outside_content(self):
        state=self.site/'.saane-preview';state.mkdir()
        (state/'managed.json').write_text(json.dumps({'private.md':'../private.md'}))
        with self.assertRaisesRegex(ValueError,'escapes'):sync(self.site,self.manifest)
        self.assertFalse(self.target.exists())

if __name__=='__main__':unittest.main()
