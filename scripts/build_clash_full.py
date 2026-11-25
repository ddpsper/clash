#!/usr/bin/env python3
"""Combine the reviewed upstream INI with local customizations."""
import argparse
import json
from pathlib import Path


def build(base, custom):
    lines = base.splitlines()
    groups = [x.split('=', 1)[1].split('`')[0] for x in lines
              if x.startswith('custom_proxy_group=')]
    if len(groups) != len(set(groups)):
        raise ValueError('Duplicate upstream proxy group')
    for name in custom['group_overrides'] | custom['groups_before']:
        if name not in groups:
            raise ValueError('Missing upstream group: ' + name)
    for anchor in custom['rules_before']:
        if not any(x.startswith(anchor) for x in lines):
            raise ValueError('Missing upstream rule anchor: ' + anchor)
    result = []
    inserted = set()
    first_rule = True
    for line in lines:
        if line.startswith('ruleset='):
            if first_rule:
                result.extend(custom['prepend_rules'])
                first_rule = False
            for anchor, additions in custom['rules_before'].items():
                if line.startswith(anchor) and anchor not in inserted:
                    result.extend(additions)
                    inserted.add(anchor)
            line = line.replace(custom['list_url_from'], custom['list_url_to'])
        elif line.startswith('custom_proxy_group='):
            name = line.split('=', 1)[1].split('`')[0]
            result.extend(custom['groups_before'].get(name, []))
            line = custom['group_overrides'].get(name, line)
        result.append(line)
    if first_rule:
        raise ValueError('Upstream contains no rules')
    names = [x.split('=', 1)[1].split('`')[0] for x in result
             if x.startswith('custom_proxy_group=')]
    if len(names) != len(set(names)):
        raise ValueError('Customization duplicates an upstream group')
    return '\n'.join(result) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = build((root / 'Clash-Full.ini').read_text(),
                   json.loads((root / 'custom/Clash-Full.json').read_text()))
    target = root / 'Clash-Custom.ini'
    if args.check:
        if target.read_text() != output:
            raise SystemExit('Clash-Custom.ini is stale; run scripts/build_clash_full.py')
    else:
        target.write_text(output)


if __name__ == '__main__':
    main()
