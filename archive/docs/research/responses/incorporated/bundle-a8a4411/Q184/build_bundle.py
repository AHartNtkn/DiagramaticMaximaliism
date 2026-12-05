#!/usr/bin/env python3
"""Write a full per-file manifest and a portable archive of the completed work."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT.parent / 'Q184-03-resolution.zip')
    args = parser.parse_args()
    output = args.output.resolve()
    if output == ROOT or ROOT in output.parents:
        raise SystemExit('Place the ZIP outside the directory it archives.')
    paths = sorted(p for p in ROOT.rglob('*')
                   if p.is_file() and '__pycache__' not in p.parts and p.name != 'PACKAGE-MANIFEST.json')
    entries = {p.relative_to(ROOT).as_posix(): {
        'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()
    } for p in paths}
    manifest = {'format': 'Q184-03 complete artifact manifest, version 1',
                'scope': 'All packaged files except this self-describing manifest; cache bytecode is excluded.',
                'file_count': len(entries), 'files': entries}
    target = ROOT / 'PACKAGE-MANIFEST.json'
    target.write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    paths.append(target)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for file in sorted(paths):
            info = zipfile.ZipInfo('q184v3/' + file.relative_to(ROOT).as_posix(), date_time=(2026, 12, 5, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, file.read_bytes())
    print(json.dumps({'file': str(output), 'files_in_archive': len(paths),
                      'bytes': output.stat().st_size,
                      'sha256': hashlib.sha256(output.read_bytes()).hexdigest()}, indent=2))


if __name__ == '__main__':
    main()
