"""Read-only Filemaxa reference core. Not an OS security sandbox."""
import argparse
import json
import os
from pathlib import Path


class Explorer:
    def __init__(self, root):
        self.root = Path(root).resolve(strict=True)
        if not self.root.is_dir():
            raise NotADirectoryError(root)

    def directory(self, relative='.'):
        part = Path(relative)
        if part.is_absolute() or part.anchor or '..' in part.parts:
            raise ValueError('Only root-relative paths without parent traversal are allowed')
        current = self.root
        for name in part.parts:
            current = current / name
            if current.is_symlink():
                raise ValueError('Symlink navigation is disabled')
        resolved = current.resolve(strict=True)
        if not resolved.is_relative_to(self.root):
            raise ValueError('Outside selected root')
        if not resolved.is_dir():
            raise NotADirectoryError(relative)
        return resolved

    def list(self, relative='.', limit=100):
        self._limit(limit)
        directory = self.directory(relative)
        result = []
        with os.scandir(directory) as entries:
            for entry in entries:
                if len(result) >= limit:
                    break
                result.append(self._record(entry))
        return sorted(result, key=lambda item: (item['kind'] != 'directory', item['path'].casefold()))

    @staticmethod
    def _limit(limit):
        if type(limit) is not int or not 1 <= limit <= 10000:
            raise ValueError('limit must be between 1 and 10000')

    def _record(self, entry):
        info = entry.stat(follow_symlinks=False)
        kind = 'symlink' if entry.is_symlink() else 'directory' if entry.is_dir(follow_symlinks=False) else 'file' if entry.is_file(follow_symlinks=False) else 'other'
        return {'path': Path(entry.path).relative_to(self.root).as_posix(), 'kind': kind,
                'size': info.st_size if kind == 'file' else None, 'modified_ns': info.st_mtime_ns}

    def search(self, query, relative='.', limit=100, scan_budget=10000):
        self._limit(limit)
        if not isinstance(query, str) or not query.strip():
            raise ValueError('Empty search query')
        if type(scan_budget) is not int or not 1 <= scan_budget <= 100000:
            raise ValueError('Invalid scan budget')
        stack = [self.directory(relative)]
        matches = []
        scanned = 0
        while stack:
            with os.scandir(stack.pop()) as entries:
                for entry in entries:
                    if scanned >= scan_budget:
                        return {'matches': matches, 'scanned': scanned, 'complete': False}
                    scanned += 1
                    record = self._record(entry)
                    if query.casefold() in entry.name.casefold():
                        matches.append(record)
                        if len(matches) >= limit:
                            return {'matches': matches, 'scanned': scanned, 'complete': False}
                    if record['kind'] == 'directory':
                        stack.append(Path(entry.path))
        return {'matches': matches, 'scanned': scanned, 'complete': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True)
    parser.add_argument('--path', default='.')
    parser.add_argument('--limit', type=int, default=100)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('list')
    search = commands.add_parser('search')
    search.add_argument('query')
    search.add_argument('--scan-budget', type=int, default=10000)
    args = parser.parse_args()
    try:
        explorer = Explorer(args.root)
        output = explorer.list(args.path, args.limit) if args.command == 'list' else explorer.search(args.query, args.path, args.limit, args.scan_budget)
        print(json.dumps(output, ensure_ascii=True, indent=2))
    except (OSError, ValueError) as error:
        parser.exit(2, f'Filemaxa: {error}\n')


if __name__ == '__main__':
    main()
