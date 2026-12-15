"""Linux descriptor-relative, read-only adapter. Not a complete OS sandbox.
No symlink traversal; mount and hard-link boundaries are not guaranteed.
"""
import os
import stat
import sys
from contextlib import contextmanager


class LinuxVFS:
    def __init__(self, root):
        if sys.platform != 'linux' or not hasattr(os, 'O_NOFOLLOW'):
            raise NotImplementedError('Linux adapter only')
        self._root = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC)

    def close(self):
        if self._root is not None:
            os.close(self._root)
            self._root = None

    def __enter__(self):
        if self._root is None:
            raise ValueError('Adapter closed')
        return self

    def __exit__(self, *exc):
        self.close()

    @staticmethod
    def _parts(path):
        if not isinstance(path, str) or path.startswith('/') or '\x00' in path:
            raise ValueError('Root-relative POSIX path required')
        parts = [p for p in path.split('/') if p not in ('', '.')]
        if '..' in parts or len(parts) > 128:
            raise ValueError('Traversal or depth limit')
        return parts

    @contextmanager
    def _directory(self, parts):
        if self._root is None:
            raise ValueError('Adapter closed')
        fd = os.dup(self._root)
        try:
            for name in parts:
                child = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=fd)
                os.close(fd)
                fd = child
            yield fd
        finally:
            os.close(fd)

    @staticmethod
    def _record(fd, parts, name):
        m = os.stat(name, dir_fd=fd, follow_symlinks=False)
        kind = ('symlink' if stat.S_ISLNK(m.st_mode) else 'directory' if stat.S_ISDIR(m.st_mode)
                else 'file' if stat.S_ISREG(m.st_mode) else 'other')
        return {'path': '/'.join([*parts, name]), 'kind': kind,
                'size': m.st_size if kind == 'file' else None, 'modified_ns': m.st_mtime_ns}

    @staticmethod
    def _check(limit, budget):
        if (type(limit) is not int or type(budget) is not int
                or not 1 <= limit <= 10000 or not 1 <= budget <= 100000):
            raise ValueError('Invalid limit or scan budget')

    def list(self, relative='.', limit=100):
        self._check(limit, 1)
        parts = self._parts(relative)
        rows = []
        with self._directory(parts) as fd, os.scandir(fd) as entries:
            for entry in entries:
                rows.append(self._record(fd, parts, entry.name))
                if len(rows) == limit:
                    break
        return sorted(rows, key=lambda x: (x['kind'] != 'directory', x['path'].casefold()))

    def search(self, query, relative='.', limit=100, scan_budget=10000):
        self._check(limit, scan_budget)
        if not isinstance(query, str) or not query.strip():
            raise ValueError('Empty search query')
        pending = [self._parts(relative)]
        matches, scanned = [], 0
        while pending:
            parts = pending.pop()
            with self._directory(parts) as fd, os.scandir(fd) as entries:
                for entry in entries:
                    if scanned >= scan_budget:
                        return dict(matches=matches, scanned=scanned, complete=False)
                    scanned += 1
                    row = self._record(fd, parts, entry.name)
                    if query.casefold() in entry.name.casefold():
                        matches.append(row)
                        if len(matches) >= limit:
                            return dict(matches=matches, scanned=scanned, complete=False)
                    if row['kind'] == 'directory':
                        if len(parts) >= 128:
                            return dict(matches=matches, scanned=scanned, complete=False)
                        pending.append([*parts, entry.name])
        return dict(matches=matches, scanned=scanned, complete=True)
