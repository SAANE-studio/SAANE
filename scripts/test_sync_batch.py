"""Partial-batch safety tests; never touches the real vault."""
import json
from unittest.mock import patch
from test_publish_workflow import PublishingTests
from sync_batch import sync_batch
from publish_sync import metadata


class BatchTests(PublishingTests):
    def run_batch(self):return sync_batch(self.root,self.manifest)

    def test_reviewed_move_without_project_slug_and_reject_changed_body(self):
        from reconcile_publication import reconcile
        self.note('old.md');self.run_batch()
        (self.vault/'old.md').rename(self.vault/'new.md')
        p=self.vault/'new.md'
        p.write_text(p.read_text().replace('slug: test-project\n',''))
        result=reconcile('old.md','new.md',self.root,self.manifest,apply=True)
        self.assertTrue(result['body_equal'])
        self.assertFalse(self.run_batch()['errors'])
        state=json.loads((self.root/'.saane-preview/managed.json').read_text())
        self.assertNotIn('old.md',state);self.assertIn('new.md',state)
        p.rename(self.vault/'moved.md')
        p=self.vault/'moved.md';p.write_text(p.read_text()+'Different body')
        with self.assertRaisesRegex(ValueError,'body differs'):
            reconcile('new.md','moved.md',self.root,self.manifest,apply=True)

    def test_failed_asset_isolated_and_old_state_preserved(self):
        self.note('bad.md',website_section='research',slug='bad')
        self.note('good.md')
        self.run_batch()
        target=self.root/'content/research/bad.md';before=target.read_bytes()
        p=self.vault/'bad.md';p.write_text(p.read_text()+'\n![[missing.png]]')
        self.note('good.md',design='PENTA',year=2024)
        result=self.run_batch()
        self.assertIn('bad.md',result['errors'])
        self.assertEqual(target.read_bytes(),before)
        self.assertEqual(metadata((self.root/'content/projects/test-project/index.md').read_text())[0]['year'],2024)
        self.assertIn('bad.md',json.loads((self.root/'.saane-preview/managed.json').read_text()))

    def test_duplicate_blocks_both_owners_not_unrelated(self):
        self.note('one.md',website_section='research',slug='same')
        self.run_batch();target=self.root/'content/research/same.md';before=target.read_bytes()
        self.note('two.md',website_section='research',slug='same')
        self.note('project.md')
        result=self.run_batch()
        self.assertEqual(set(result['errors']),{'one.md','two.md'})
        self.assertEqual(target.read_bytes(),before)
        self.assertTrue((self.root/'content/projects/test-project/index.md').exists())

    def test_unmanaged_and_moved_owner_retained(self):
        self.note('old.md',website_section='research',slug='same');self.run_batch()
        target=self.root/'content/research/same.md';before=target.read_bytes()
        (self.vault/'old.md').rename(self.vault/'new.md')
        self.note('project.md')
        result=self.run_batch()
        self.assertNotIn('new.md',result['errors']);self.assertEqual(target.read_bytes(),before)
        self.assertIn('new.md',json.loads((self.root/'.saane-preview/managed.json').read_text()))

    def test_invalid_yaml_does_not_withdraw_known_article(self):
        self.note('bad.md');self.run_batch()
        target=self.root/'content/projects/test-project/index.md';before=target.read_bytes()
        (self.vault/'bad.md').write_text('---\npublish: true\ntitle: [invalid\n---\n')
        result=self.run_batch()
        self.assertIn('bad.md',result['errors']);self.assertEqual(target.read_bytes(),before)

    def test_both_sections_create_edit_unpublish_republish(self):
        for section in ('research','projects'):
            name=section+'.md';self.note(name,website_section=section,slug=section)
        self.assertFalse(self.run_batch()['errors'])
        for publish in (False,True):
            for section in ('research','projects'):
                self.note(section+'.md',website_section=section,slug=section,publish=publish,title='Edited')
            self.assertFalse(self.run_batch()['errors'])
            for section in ('research','projects'):
                path=self.root/('content/research/research.md' if section=='research' else 'content/projects/projects/index.md')
                front,_=metadata(path.read_text());self.assertEqual(front['publish'],publish)
                if publish:self.assertEqual(front['title'],'Edited')

    def test_commit_failure_rolls_back_outputs_and_state(self):
        self.note('one.md',website_section='research',slug='one');self.note('two.md')
        self.run_batch()
        targets=[self.root/'content/research/one.md',self.root/'content/projects/test-project/index.md',self.root/'.saane-preview/managed.json']
        before=[p.read_bytes() for p in targets]
        self.note('one.md',website_section='research',slug='one',title='Changed');self.note('two.md',title='Changed')
        import os
        real=os.replace;calls=0
        def failing(src,dest):
            nonlocal calls
            calls+=1
            if calls==2:raise OSError('simulated locked file')
            return real(src,dest)
        with patch('publish_sync.os.replace',side_effect=failing):
            with self.assertRaises(OSError):self.run_batch()
        self.assertEqual([p.read_bytes() for p in targets],before)
