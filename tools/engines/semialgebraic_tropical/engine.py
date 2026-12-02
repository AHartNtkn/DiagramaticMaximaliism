#!/usr/bin/env python3
"""Synthesize through the single authoritative exact implementation."""
import argparse
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input')
    parser.add_argument('output')
    args = parser.parse_args()
    checker = Path(__file__).resolve().with_name('checker.py')
    command = [sys.executable, '-I', str(checker), str(Path(args.input).resolve()), '--synthesize']
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        sys.stderr.write(result.stderr)
        return result.returncode
    Path(args.output).write_text(result.stdout, encoding='ascii')
    return 0


if __name__ == '__main__':
    sys.exit(main())
