import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from filemaxa import Explorer
from linux_vfs import LinuxVFS

class InputSecurityTests(unittest.TestCase):
    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        root = Path(self.stack.enter_context(tempfile.TemporaryDirectory()))
        (root / 'one.txt').write_text('one')
        (root / 'two.txt').write_text('two')
        self.adapters = [Explorer(root)]
        if sys.platform == 'linux':
            self.adapters.append(self.stack.enter_context(LinuxVFS(root)))

    def test_non_integer_list_limits(self):
        for adapter in self.adapters:
            for limit in (True, False, 1.5, 1.0, '2', None, float('nan'), float('inf')):
                with self.subTest(adapter=type(adapter).__name__, limit=limit):
                    with self.assertRaises(ValueError):
                        adapter.list(limit=limit)

    def test_non_integer_search_limits(self):
        for adapter in self.adapters:
            for limit in (True, 1.5, '2', None):
                with self.subTest(adapter=type(adapter).__name__, limit=limit):
                    with self.assertRaises(ValueError):
                        adapter.search('txt', limit=limit)

    def test_non_integer_scan_budgets(self):
        for adapter in self.adapters:
            for budget in (True, 1.5, '2', None):
                with self.subTest(adapter=type(adapter).__name__, budget=budget):
                    with self.assertRaises(ValueError):
                        adapter.search('txt', scan_budget=budget)

    def test_non_string_queries(self):
        for adapter in self.adapters:
            for query in (None, 42, b'txt', [], True):
                with self.subTest(adapter=type(adapter).__name__, query=query):
                    with self.assertRaises(ValueError):
                        adapter.search(query)

    def test_valid_integer_limits(self):
        for adapter in self.adapters:
            self.assertEqual(len(adapter.list(limit=1)), 1)
            result = adapter.search('txt', limit=1, scan_budget=2)
            self.assertEqual(len(result['matches']), 1)
            self.assertFalse(result['complete'])
