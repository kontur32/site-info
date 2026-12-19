#!/usr/bin/env python3
"""Publish the coursework page through a temporary clone of origin/main."""

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

from generate_coursework import PAGE, SOURCE, generate

ROOT = Path(__file__).resolve().parents[1]


def git(directory, *args, capture=False):
    result = subprocess.run(['git', '-C', str(directory), *args], check=True,
                            text=True, stdout=subprocess.PIPE if capture else None)
    return result.stdout.strip() if capture else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=SOURCE)
    parser.add_argument('--publish', action='store_true', help='Commit and push changes to main')
    args = parser.parse_args()
    content, count, missing = generate(args.source)
    print(f'Forms: {count}; rows without links: {missing}', flush=True)
    if not args.publish:
        print('Preview only. Use --publish to commit and push.')
        print(content)
        return

    remote = git(ROOT, 'remote', 'get-url', '--push', 'origin', capture=True)
    name = git(ROOT, 'config', 'user.name', capture=True)
    email = git(ROOT, 'config', 'user.email', capture=True)
    with tempfile.TemporaryDirectory(prefix='coursework-publish-') as temporary:
        clone = Path(temporary) / 'repo'
        subprocess.run(['git', 'clone', '--single-branch', '--branch', 'main', remote, str(clone)], check=True)
        page = clone / PAGE
        if page.exists() and page.read_text(encoding='utf-8') == content:
            print('Page already up to date.')
            return
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(content, encoding='utf-8')
        subprocess.run([sys.executable, 'scripts/check_pages.py'], cwd=clone, check=True)
        git(clone, 'add', '--', str(PAGE))
        git(clone, '-c', f'user.name={name}', '-c', f'user.email={email}',
            'commit', '-m', 'Update coursework title form links')
        git(clone, 'push', 'origin', 'HEAD:refs/heads/main')
        print('Published to origin/main. Grav GitSync handles delivery to the site.')


if __name__ == '__main__':
    main()
