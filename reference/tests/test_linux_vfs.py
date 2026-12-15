import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from filemaxa import Explorer
from linux_vfs import LinuxVFS


@unittest.skipUnless(sys.platform == 'linux', 'Linux only')
class LinuxVFSTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'root'
        self.root.mkdir()
        (self.root / 'docs').mkdir()
        (self.root / 'docs' / 'Straße.txt').write_bytes(b'hello')
        (self.root / 'a').write_bytes(b'a')
        self.outside = self.base / 'outside'
        self.outside.mkdir()
        (self.outside / 'secret.txt').write_bytes(b'private')
        self.vfs = LinuxVFS(self.root)
        self.addCleanup(self.vfs.close)

    def test_list_parity(self):
        self.assertEqual(self.vfs.list(), Explorer(self.root).list())

    def test_unicode_search_parity(self):
        self.assertEqual(self.vfs.search('STRASSE'), Explorer(self.root).search('STRASSE'))

    def test_scan_budget(self):
        self.assertEqual(self.vfs.search('no match', scan_budget=1), dict(matches=[], scanned=1, complete=False))

    def test_match_limit(self):
        self.assertFalse(self.vfs.search('a', limit=1)['complete'])

    def test_reject_traversal(self):
        for path in ('../outside', '/etc', 'docs/../', 'x\x00', '/'.join(['a']*129)):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.vfs.list(path)

    def test_symlink(self):
        (self.root / 'link').symlink_to(self.outside, target_is_directory=True)
        with self.assertRaises(OSError):
            self.vfs.list('link')
        self.assertEqual(self.vfs.search('secret')['matches'], [])

    def test_root_symlink(self):
        link = self.base / 'link'
        link.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(OSError):
            LinuxVFS(link)

    def test_root_path_replacement(self):
        self.root.rename(self.base / 'old')
        self.root.symlink_to(self.outside, target_is_directory=True)
        self.assertEqual(self.vfs.search('secret')['matches'], [])
        self.assertEqual(len(self.vfs.search('straße')['matches']), 1)

    def test_child_replaced_before_open(self):
        original = self.vfs._record
        def swap(fd, parts, name):
            row = original(fd, parts, name)
            if name == 'docs':
                (self.root / 'docs').rename(self.base / 'old-docs')
                (self.root / 'docs').symlink_to(self.outside, target_is_directory=True)
            return row
        with patch.object(self.vfs, '_record', side_effect=swap):
            with self.assertRaises(OSError):
                self.vfs.search('secret')

    def test_invalid_budget(self):
        for kwargs in ({'limit': 0}, {'scan_budget': 100001}):
            with self.assertRaises(ValueError):
                self.vfs.search('x', **kwargs)

    def test_closed(self):
        self.vfs.close()
        self.vfs.close()
        with self.assertRaises(ValueError):
            self.vfs.list()

    def test_no_fd_leaks(self):
        before = len(os.listdir('/proc/self/fd'))
        for _ in range(25):
            self.vfs.list('docs')
            self.vfs.search('not found')
            with self.assertRaises(OSError):
                self.vfs.list('missing')
        self.assertEqual(len(os.listdir('/proc/self/fd')), before)
