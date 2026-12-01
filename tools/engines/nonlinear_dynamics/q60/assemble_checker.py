"""Development-only assembly; the generated checker is itself frozen and standalone."""
from pathlib import Path


def assemble():
    root=Path(__file__).resolve().parent
    names=['checker_base.fragment','check_flow.fragment','check_geometry.fragment',
           'check_distribution.fragment','checker_cli.fragment']
    parts=[(root/name).read_text() for name in names]
    (root/'checker.py').write_text('\n\n'.join(parts))
    return names


if __name__=='__main__':print('Assembled checker from '+', '.join(assemble()))
