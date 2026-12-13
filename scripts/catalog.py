#!/usr/bin/env python3
"""Generate the browsable catalog without rewriting any upstream skill instructions."""
import argparse
from collections import Counter
from common import REPO, load_catalog


def group_of(item):
    if 'path' not in item:
        return 'external'
    parts = item['path'].split('/')
    return parts[1] if len(parts) >= 2 and parts[0] == 'skills' else parts[0]


def render(repo=REPO):
    entries = load_catalog(repo)['skills']
    counts = Counter(item['distribution'] for item in entries)
    grouped = {}
    for item in entries:
        grouped.setdefault(group_of(item), []).append(item)

    groups = sorted(g for g in grouped if g != 'external')
    if 'external' in grouped:
        groups.append('external')

    lines = [
        '# Skill Catalog',
        '',
        f"**{len(entries)} unique skills** — {counts['vendored']} vendored, "
        f"{counts['external']} external (provider-managed, direct-source, or local-only).",
        '',
        'Install IDs keep same-named skills from different collections in separate directories. '
        'The upstream `name` in each skill remains unchanged.',
        '',
        '## Groups',
        '',
        '| Group | Skills | Distribution |',
        '| --- | ---: | --- |',
    ]
    for group in groups:
        items = grouped[group]
        dist = 'external' if group == 'external' else 'vendored'
        lines.append(f'| [`{group}`](#{group}) | {len(items)} | {dist} |')

    for group in groups:
        items = sorted(grouped[group], key=lambda item: item['id'])
        lines.extend([
            '',
            f'## {group}',
            '',
            '| Install ID | Skill | Collection | License | Files |',
            '| --- | --- | --- | --- | --- |',
        ])
        for item in items:
            files = f"[SKILL.md](../{item['path']}/SKILL.md)" if 'path' in item else '[Provider](providers.md)'
            lines.append(f"| `{item['id']}` | {item['name']} | {item['collection']} | {item['license']} | {files} |")
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    expected = render()
    path = REPO / 'docs/catalog.md'
    if args.check:
        if not path.exists() or path.read_text(encoding='utf-8') != expected:
            parser.error('docs/catalog.md is stale; run python3 scripts/catalog.py')
    else:
        path.write_text(expected, encoding='utf-8')


if __name__ == '__main__':
    main()
