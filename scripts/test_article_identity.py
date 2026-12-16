"""Identity and relocation regressions; all writes use disposable vaults."""
import json
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch
from test_publish_workflow import PublishingTests
from publish_sync import sync, metadata
from sync_batch import sync_batch


class IdentityTests(unittest.TestCase):
    setUp = PublishingTests.setUp
    note = PublishingTests.note

    def batch(self):
        return sync_batch(self.root,self.manifest)

    def registry(self):
        return json.loads((self.root/'.saane-preview/articles.json').read_text())['articles']

    def move(self,old,new):
        (self.vault/new).parent.mkdir(parents=True,exist_ok=True)
        (self.vault/old).rename(self.vault/new)

    def test_move_rename_both_sections_keep_uuid_output_and_status(self):
        for section in ('projects','research'):
            self.note(section+'.md',website_section=section,slug=section,draft=True)
        self.batch()
        before=self.registry()
        outputs={r['output']:(self.root/r['output']).read_bytes() for r in before.values()}
        for section in ('projects','research'):
            self.move(section+'.md','folder/renamed-'+section+'.md')
        log=[];result=sync_batch(self.root,self.manifest,report=log.append)
        self.assertFalse(result['errors'])
        after=self.registry();self.assertEqual(set(before),set(after))
        for aid,r in after.items():
            self.assertEqual(r['output'],before[aid]['output'])
            self.assertEqual((self.root/r['output']).read_bytes(),outputs[r['output']])
        self.assertTrue(any('RENAME DETECTED' in line and 'Ownership: Verified' in line for line in log))
        self.assertEqual(self.batch()['changed'],0)

    def test_legacy_missing_slug_filename_migration(self):
        self.note('Cendrawasih.md',slug=None)
        output='content/projects/cendrawasih/index.md'
        self.manifest.write_text(json.dumps({'vault':str(self.vault),'projects':{'Cendrawasih.md':{'slug':'cendrawasih','output':output}}}))
        self.batch();before=(self.root/output).read_bytes()
        (self.root/'.saane-preview/articles.json').unlink() # actual legacy registry
        p=self.vault/'Cendrawasih.md';p.write_text(__import__('re').sub(r'(?m)^article_id:.*\n','',p.read_text()))
        self.move('Cendrawasih.md','Portofolio/Cendrawasih/Cendrawasih.md')
        self.assertFalse(self.batch()['errors'])
        self.assertEqual((self.root/output).read_bytes(),before)
        self.assertEqual(next(iter(self.registry().values()))['slug'],'cendrawasih')

    def test_rename_without_slug_uses_hash(self):
        self.note('old.md',slug=None)
        self.manifest.write_text(json.dumps({'vault':str(self.vault),'projects':{'old.md':{'slug':'owned'}}}))
        self.batch();before=self.registry()
        # Remove UUID and refresh the hash to exercise the legacy fallback.
        p=self.vault/'old.md';p.write_text(__import__('re').sub(r'(?m)^article_id:.*\n','',p.read_text()))
        state=self.root/'.saane-preview/articles.json';data=json.loads(state.read_text())
        next(iter(data['articles'].values()))['source_sha256']=__import__('hashlib').sha256(p.read_bytes()).hexdigest()
        state.write_text(json.dumps(data))
        self.move('old.md','renamed.md')
        self.assertFalse(self.batch()['errors'])
        self.assertEqual(set(before),set(self.registry()))

    def test_persistent_id_with_move_rename_and_edit(self):
        aid=str(uuid.uuid4());self.note('old.md',article_id=aid)
        self.batch();self.move('old.md','other/new.md')
        path=self.vault/'other/new.md'
        path.write_text(path.read_text().replace('slug: test-project\n','').replace('Project body.','Edited body.'))
        self.assertFalse(self.batch()['errors'])
        self.assertEqual(self.registry()[aid]['source'],'other/new.md')
        self.assertIn('Edited body.',(self.root/'content/projects/test-project/index.md').read_text())

    def test_move_folder_with_relative_assets(self):
        (self.vault/'old').mkdir();self.note('old/note.md')
        (self.vault/'hero.svg').rename(self.vault/'old/hero.svg')
        p=self.vault/'old/note.md';p.write_text(p.read_text().replace('(hero.svg)','(./hero.svg)'))
        self.batch();target=self.root/'content/projects/test-project/index.md';before=target.read_bytes()
        (self.vault/'old').rename(self.vault/'new')
        self.assertFalse(self.batch()['errors']);self.assertEqual(target.read_bytes(),before)
        hero=metadata(target.read_text())[0]['hero'];self.assertTrue((target.parent/hero).exists())

    def test_move_note_leaving_relative_assets(self):
        self.note('note.md');p=self.vault/'note.md';p.write_text(p.read_text().replace('(hero.svg)','(./hero.svg)'))
        self.batch();target=self.root/'content/projects/test-project/index.md';before=target.read_bytes()
        self.move('note.md','nested/note.md')
        self.assertFalse(self.batch()['errors']);self.assertEqual(target.read_bytes(),before)
        self.assertFalse(self.batch()['errors']) # historical paths persist

    def test_duplicate_filenames_different_slugs_are_independent(self):
        for folder in ('a','b'):
            (self.vault/folder).mkdir();self.note(folder+'/same.md',slug=folder)
        self.assertFalse(self.batch()['errors'])
        self.move('a/same.md','c/same.md')
        self.assertFalse(self.batch()['errors']);self.assertEqual(len(self.registry()),2)

    def test_ambiguous_filename_preserves_missing_owner(self):
        self.note('same.md');self.batch()
        (self.root/'.saane-preview/articles.json').unlink()
        self.move('same.md','a/same.md')
        for folder in ('a','b'):
            (self.vault/folder).mkdir(exist_ok=True);self.note(folder+'/same.md',slug=None,title=folder)
        target=self.root/'content/projects/test-project/index.md';before=target.read_bytes()
        result=self.batch()
        self.assertEqual(set(result['errors']),{'a/same.md','b/same.md'})
        self.assertTrue(all('AMBIGUOUS' in e for e in result['errors'].values()))
        self.assertEqual(target.read_bytes(),before)

    def test_duplicate_uuid_blocks_every_copy_even_with_new_slug(self):
        aid=str(uuid.uuid4());self.note('one.md',article_id=aid);self.batch()
        target=self.root/'content/projects/test-project/index.md';before=target.read_bytes()
        self.note('two.md',article_id=aid,slug='different')
        result=self.batch();self.assertEqual(set(result['errors']),{'one.md','two.md'})
        self.assertEqual(target.read_bytes(),before)
        self.assertFalse((self.root/'content/projects/different/index.md').exists())

    def test_unmanaged_output_is_not_adopted_by_slug(self):
        self.note();target=self.root/'content/projects/test-project/index.md'
        target.parent.mkdir(parents=True);target.write_text('Manual article')
        self.assertTrue(self.batch()['errors']);self.assertEqual(target.read_text(),'Manual article')

    def test_output_tampering_is_conflict(self):
        self.note();self.batch();target=self.root/'content/projects/test-project/index.md'
        target.write_text(target.read_text()+'\nManual edit')
        before=target.read_bytes();result=self.batch()
        self.assertIn('OWNERSHIP CONFLICT',result['errors']['Project.md'])
        self.assertEqual(target.read_bytes(),before)

    def test_missing_source_keeps_published_output(self):
        self.note();self.batch();target=self.root/'content/projects/test-project/index.md';before=target.read_bytes()
        (self.vault/'Project.md').unlink();self.batch()
        self.assertEqual(target.read_bytes(),before);self.assertEqual(len(self.registry()),1)

    def test_failed_relocation_preserves_registry_then_retries(self):
        self.note();self.batch();before=self.registry()
        self.move('Project.md','moved/Project.md');p=self.vault/'moved/Project.md';good=p.read_text();p.write_text(good+'\n![[missing.png]]')
        self.assertTrue(self.batch()['errors']);self.assertEqual(before,self.registry())
        p.write_text(good);self.assertFalse(self.batch()['errors'])
        self.assertEqual(set(before),set(self.registry()))

    def test_identity_commit_failure_rolls_back_all(self):
        self.note();self.batch();before=self.registry()
        target=self.root/'content/projects/test-project/index.md';original=target.read_bytes()
        self.move('Project.md','new.md');p=self.vault/'new.md';p.write_text(p.read_text()+'\nEdit')
        import os
        replace=os.replace
        def fail(src,dest):
            if Path(dest).name=='articles.json':raise OSError('registry locked')
            return replace(src,dest)
        with patch('publish_sync.os.replace',side_effect=fail):
            with self.assertRaises(OSError):self.batch()
        self.assertEqual(self.registry(),before);self.assertEqual(target.read_bytes(),original)

    def test_invalid_slug_is_not_silently_repaired(self):
        self.note(slug='INVALID SLUG')
        self.assertIn('valid slug required',self.batch()['errors']['Project.md'])


    def test_uuid_insertion_preserves_bom_crlf_and_source_content(self):
        self.note();p=self.vault/'Project.md'
        original=b'\xef\xbb\xbf'+p.read_bytes().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
        p.write_bytes(original);self.batch()
        raw=p.read_bytes();aid=next(iter(self.registry()))
        self.assertIn(('article_id: '+aid+'\r\n').encode(),raw)
        self.assertEqual(raw.replace(('article_id: '+aid+'\r\n').encode(),b'',1),original)
        self.assertEqual((self.root/'.saane-preview/backups/vault/Project.md').read_bytes(),original)
        self.assertEqual(metadata(p.read_text(encoding='utf-8-sig'))[0]['article_id'],aid)

    def test_initial_uuid_migration_failure_restores_source_and_registry(self):
        self.note();path=self.vault/'Project.md';original=path.read_bytes()
        import os
        replace=os.replace
        def fail(src,dest):
            if Path(dest).name=='articles.json':raise OSError('registry locked')
            return replace(src,dest)
        with patch('publish_sync.os.replace',side_effect=fail):
            with self.assertRaises(OSError):self.batch()
        self.assertEqual(path.read_bytes(),original)
        self.assertFalse((self.root/'.saane-preview/articles.json').exists())
        self.assertFalse((self.root/'content/projects/test-project/index.md').exists())

    def test_removed_publish_property_withdraws_existing_article(self):
        self.note();self.batch();p=self.vault/'Project.md'
        p.write_text(p.read_text().replace('publish: true\n',''))
        self.assertFalse(self.batch()['errors'])
        front,_=metadata((self.root/'content/projects/test-project/index.md').read_text())
        self.assertFalse(front['publish'])

    def test_concurrent_commit_is_rejected(self):
        from sync_lock import SyncLock
        self.note()
        with SyncLock(self.root/'.saane-preview'):
            with self.assertRaisesRegex(ValueError,'already running'):
                sync(self.root,self.manifest)
        self.assertFalse(self.batch()['errors'])

    def test_uuid_duplicate_with_inactive_copy_blocks_owner(self):
        self.note();self.batch();aid=next(iter(self.registry()))
        self.note('copy.md',article_id=aid,publish=False,slug='copy')
        result=self.batch()
        self.assertIn('Duplicate article_id',result['errors']['Project.md'])
        self.assertIn('Duplicate article_id',result['errors']['copy.md'])


    def test_case_only_rename_retains_uuid(self):
        self.note('Note.md');self.batch();before=set(self.registry())
        self.move('Note.md','NOTE.md')
        self.assertFalse(self.batch()['errors'])
        self.assertEqual(set(self.registry()),before)
        self.assertEqual(next(iter(self.registry().values()))['source'],'NOTE.md')

    def test_empty_shortcode_preserves_last_valid_output(self):
        self.note();self.batch();target=self.root/'content/projects/test-project/index.md';before=target.read_bytes()
        p=self.vault/'Project.md';p.write_text(p.read_text()+'\n{{< editorial-image src="" alt="Placeholder" >}}')
        result=self.batch()
        self.assertIn('non-empty src',result['errors']['Project.md'])
        self.assertEqual(target.read_bytes(),before)

if __name__=='__main__':unittest.main()
