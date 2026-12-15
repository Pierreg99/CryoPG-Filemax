import tempfile
import unittest
from pathlib import Path
from filemaxa import Explorer


class ExplorerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'root'
        self.root.mkdir()
        (self.root / 'docs').mkdir()
        (self.root / 'docs' / 'ReadMe.txt').write_text('hello')
        (self.root / 'file.bin').write_bytes(b'123')
        self.explorer = Explorer(self.root)

    def test_list(self):
        self.assertEqual([x['path'] for x in self.explorer.list()], ['docs', 'file.bin'])

    def test_metadata(self):
        self.assertEqual(self.explorer.list('docs')[0]['size'], 5)

    def test_search_case_insensitive(self):
        result = self.explorer.search('readme')
        self.assertTrue(result['complete'])
        self.assertEqual(result['matches'][0]['path'], 'docs/ReadMe.txt')

    def test_search_budget(self):
        self.assertFalse(self.explorer.search('missing', scan_budget=1)['complete'])

    def test_limit(self):
        self.assertEqual(len(self.explorer.list(limit=1)), 1)

    def test_parent(self):
        with self.assertRaises(ValueError):
            self.explorer.list('../')

    def test_absolute(self):
        with self.assertRaises(ValueError):
            self.explorer.list(str(self.root))

    def test_symlink(self):
        outside = self.root.parent / 'outside'
        outside.mkdir()
        (outside / 'secret.txt').write_text('secret')
        try:
            (self.root / 'link').symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest('Symlink creation unavailable')
        with self.assertRaises(ValueError):
            self.explorer.list('link')
        self.assertEqual(self.explorer.search('secret')['matches'], [])

    def test_empty_query(self):
        with self.assertRaises(ValueError):
            self.explorer.search(' ')

    def test_invalid_budget(self):
        with self.assertRaises(ValueError):
            self.explorer.search('file', scan_budget=0)

    def test_no_mutation(self):
        before = (self.root / 'file.bin').read_bytes()
        self.explorer.list()
        self.explorer.search('file')
        self.assertEqual((self.root / 'file.bin').read_bytes(), before)

if __name__ == '__main__':
    unittest.main()
