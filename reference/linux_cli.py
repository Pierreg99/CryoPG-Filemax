"""Explicit Linux VFS CLI; no write operations."""
import argparse
import json
from linux_vfs import LinuxVFS


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', required=True)
    p.add_argument('--path', default='.')
    p.add_argument('--limit', type=int, default=100)
    commands = p.add_subparsers(dest='command', required=True)
    commands.add_parser('list')
    search = commands.add_parser('search')
    search.add_argument('query')
    search.add_argument('--scan-budget', type=int, default=10000)
    args = p.parse_args()
    try:
        with LinuxVFS(args.root) as vfs:
            result = (vfs.list(args.path, args.limit) if args.command == 'list' else
                      vfs.search(args.query, args.path, args.limit, args.scan_budget))
        print(json.dumps(result, ensure_ascii=True))
    except (OSError, ValueError, NotImplementedError) as err:
        p.exit(2, f'Filemaxa Linux: {err}\n')


if __name__ == '__main__':
    main()
