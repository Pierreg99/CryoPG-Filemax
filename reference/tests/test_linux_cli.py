import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


@unittest.skipUnless(sys.platform == 'linux', 'Linux only')
class CLITests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'hello.txt').write_text('hello')
        self.cli = Path(__file__).resolve().parents[1] / 'linux_cli.py'

    def invoke(self, *args):
        return subprocess.run([sys.executable, str(self.cli), '--root', str(self.root), *args], capture_output=True, text=True, timeout=5)

    def test_list(self):
        p = self.invoke('list')
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)[0]['size'], 5)

    def test_search(self):
        p = self.invoke('search', 'HELLO')
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout)['matches'][0]['path'], 'hello.txt')

    def test_traversal(self):
        p = self.invoke('--path', '../', 'list')
        self.assertEqual(p.returncode, 2)
        self.assertEqual(p.stdout, '')

    def test_write_not_available(self):
        p = self.invoke('delete', 'hello.txt')
        self.assertEqual(p.returncode, 2)
        self.assertTrue((self.root / 'hello.txt').exists())
