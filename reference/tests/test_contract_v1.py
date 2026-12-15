"""Shared, deterministic conformance suite for the two local reference adapters."""
import json
from pathlib import Path
import tempfile
import unittest
import sys
from contextlib import ExitStack
from filemaxa import Explorer
from linux_vfs import LinuxVFS

CONTRACT = json.loads((Path(__file__).resolve().parents[2] / 'contracts/reference-v1.json').read_text(encoding='utf-8'))

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.root = Path(self.stack.enter_context(tempfile.TemporaryDirectory()))
        for name in CONTRACT['fixtures']['directories']:
            (self.root / name).mkdir(parents=True)
        for name, content in CONTRACT['fixtures']['files'].items():
            (self.root / name).write_bytes(content.encode('utf-8'))
        self.adapters = [('portable', Explorer(self.root))]
        if sys.platform == 'linux':
            self.adapters.append(('linux', self.stack.enter_context(LinuxVFS(self.root))))

    def test_contract_version(self):
        self.assertEqual(CONTRACT['contract_version'], '1.0')
        self.assertEqual(CONTRACT['operations'], ['list', 'search'])

    def test_entry_shape(self):
        for name, adapter in self.adapters:
            with self.subTest(adapter=name):
                rows = adapter.list()
                self.assertEqual({r['path'] for r in rows}, {'docs', 'vacant', 'empty.bin'})
                for r in rows:
                    self.assertEqual(set(r), set(CONTRACT['entry']['required']))
                    self.assertIn(r['kind'], CONTRACT['entry']['kinds'])
                    self.assertIs(type(r['modified_ns']), int)
                    self.assertEqual(r['modified_ns'], (self.root / r['path']).stat().st_mtime_ns)
                    self.assertEqual(r['size'], 0 if r['kind'] == 'file' else None)

    def test_file_size_and_path(self):
        for name, adapter in self.adapters:
            with self.subTest(adapter=name):
                rows = {r['path']:r for r in adapter.list('docs')}
                self.assertEqual(set(rows), {'docs/ReadMe.txt', 'docs/Straße.txt'})
                for path, row in rows.items():
                    self.assertEqual(row['kind'], 'file')
                    self.assertEqual(row['size'], len(CONTRACT['fixtures']['files'][path].encode('utf-8')))

    def test_shared_search_vectors(self):
        for name, adapter in self.adapters:
            for vector in CONTRACT['fixtures']['queries']:
                with self.subTest(adapter=name, query=vector['query']):
                    result = adapter.search(vector['query'])
                    self.assertEqual(set(result), set(CONTRACT['search']['required']))
                    self.assertEqual(sorted(r['path'] for r in result['matches']), sorted(vector['expected']))
                    self.assertIs(result['complete'], True)
                    self.assertEqual(result['scanned'], 5)

    def test_empty_directory(self):
        for name, adapter in self.adapters:
            with self.subTest(adapter=name):
                self.assertEqual(adapter.list('vacant'), [])
                self.assertEqual(adapter.search('x', 'vacant'), {'matches': [], 'scanned': 0, 'complete': True})

    def test_partial_search_contract(self):
        for name, adapter in self.adapters:
            with self.subTest(adapter=name):
                r = adapter.search('.txt', limit=1)
                self.assertEqual(len(r['matches']), 1)
                self.assertIs(r['complete'], False)
                r = adapter.search('missing', scan_budget=1)
                self.assertEqual(r, {'matches': [], 'scanned': 1, 'complete': False})

    def test_bounds(self):
        for name, adapter in self.adapters:
            with self.subTest(adapter=name):
                for limit in (0, 10001):
                    with self.assertRaises(ValueError): adapter.list(limit=limit)
                    with self.assertRaises(ValueError): adapter.search('a', limit=limit)
                for budget in (0, 100001):
                    with self.assertRaises(ValueError): adapter.search('a', scan_budget=budget)
                with self.assertRaises(ValueError): adapter.search(' \t')
                self.assertEqual(len(adapter.list(limit=10000)), 3)
                self.assertTrue(adapter.search('a', scan_budget=100000)['complete'])

    def test_root_relative_paths(self):
        for name, adapter in self.adapters:
            for path in ('../', 'docs/../', str(self.root.resolve())):
                with self.subTest(adapter=name, path=path):
                    with self.assertRaises(ValueError): adapter.list(path)

    def test_symlink_navigation(self):
        if sys.platform != 'linux': self.skipTest('Linux symlink fixture')
        with tempfile.TemporaryDirectory() as outside:
            (Path(outside) / 'secret.txt').write_text('external')
            (self.root / 'link').symlink_to(outside, target_is_directory=True)
            for name, adapter in self.adapters:
                with self.subTest(adapter=name):
                    row = next(r for r in adapter.list() if r['path'] == 'link')
                    self.assertEqual((row['kind'], row['size']), ('symlink', None))
                    with self.assertRaises((ValueError, OSError)): adapter.list('link')
                    self.assertEqual(adapter.search('secret')['matches'], [])

if __name__ == '__main__': unittest.main()
