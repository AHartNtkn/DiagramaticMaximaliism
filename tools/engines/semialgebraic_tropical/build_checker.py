#!/usr/bin/env python3
"""Assemble one isolated executable from disjoint, reviewed source sections."""
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    parts = ['algebra_part.py', 'tropical_part.py', 'extra_part.py', 'wrapper_part.py']
    text = '#!/usr/bin/env python3\n# Generated deterministically by build_checker.py; edit source sections.\n'
    for name in parts:
        text += '\n# Source: ' + name + '\n' + (root / name).read_text(encoding='utf-8') + '\n'
    (root / 'checker.py').write_text(text, encoding='utf-8')


if __name__ == '__main__':
    main()
