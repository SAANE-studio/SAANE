"""Reconciliation tests use disposable sources, never the real Obsidian vault."""
import json
import test_publish_workflow
from publish_sync import sync, metadata


class ReconciliationTests(test_publish_workflow.PublishingTests):
    def test_explicit_renamed_source_lifecycle(self):
        for section in ('research', 'projects'):
            with self.subTest(section=section):
                name = section + '.md'
                renamed = 'renamed-' + name
                slug = section + '-rename'
                self.note(name, website_section=section, slug=slug)
                sync(self.root, self.manifest)
                output = 'content/research/' + slug + '.md' if section == 'research' else 'content/projects/' + slug + '/index.md'
                target = self.root / output
                before = target.read_bytes()
                (self.vault / name).rename(self.vault / renamed)
                with self.assertRaisesRegex(ValueError, 'unmanaged'): sync(self.root, self.manifest)
                self.assertEqual(target.read_bytes(), before)
                config = json.loads(self.manifest.read_text())
                config.setdefault('notes' if section == 'research' else 'projects', {})[renamed] = {'output': output}
                self.manifest.write_text(json.dumps(config))
                sync(self.root, self.manifest)
                state = json.loads((self.root / '.saane-preview/managed.json').read_text())
                self.assertNotIn(name, state)
                self.assertEqual(state[renamed], output)
                self.note(renamed, website_section=section, slug=slug, title='Edited')
                sync(self.root, self.manifest)
                self.assertEqual(metadata(target.read_text())[0]['title'], 'Edited')
                self.note(renamed, website_section=section, slug=slug, publish=False)
                sync(self.root, self.manifest)
                self.assertFalse(metadata(target.read_text())[0]['publish'])
                self.note(renamed, website_section=section, slug=slug)
                sync(self.root, self.manifest)
                self.assertNotIn('build', metadata(target.read_text())[0])

    def test_manual_output_and_duplicate_protection(self):
        for section in ('research', 'projects'):
            with self.subTest(section=section):
                name = section + '.md'
                self.note(name, website_section=section, slug=section)
                output = 'content/research/research.md' if section == 'research' else 'content/projects/projects/index.md'
                target = self.root / output
                target.parent.mkdir(parents=True, exist_ok=True)
                original = '---\ntitle: Manual\ndate: 2026-01-01\n---\nManual content must survive'
                target.write_text(original)
                with self.assertRaisesRegex(ValueError, 'unmanaged'): sync(self.root, self.manifest)
                self.assertEqual(target.read_text(), original)
                config = json.loads(self.manifest.read_text())
                config.setdefault('notes' if section == 'research' else 'projects', {})[name] = {'output': output}
                self.manifest.write_text(json.dumps(config))
                self.note('duplicate.md', website_section=section, slug=section)
                with self.assertRaisesRegex(ValueError, 'Duplicate'): sync(self.root, self.manifest)
                self.assertEqual(target.read_text(), original)
                (self.vault / 'duplicate.md').unlink()
                sync(self.root, self.manifest)
                self.assertEqual((self.root / '.saane-preview/backups' / output).read_text(), original)

    def test_existing_owner_not_adopted(self):
        self.note('old.md', website_section='research', slug='owned')
        sync(self.root, self.manifest)
        self.note('old.md', website_section='research', slug='owned', publish=False)
        self.note('new.md', website_section='research', slug='owned')
        self.manifest.write_text(json.dumps({'vault': str(self.vault), 'notes': {'new.md': {'output': 'content/research/owned.md'}}}))
        with self.assertRaisesRegex(ValueError, 'still owned'): sync(self.root, self.manifest)
