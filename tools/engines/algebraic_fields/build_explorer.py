"""Synchronize the single-file explorer's arithmetic with the tested JS module."""
import argparse
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="verify the embedded source without writing")
    options = parser.parse_args()
    root = Path(__file__).resolve().parent
    html = root / "explorer.html"
    current = html.read_bytes()
    tag = b"<script>\n"
    start = current.index(tag) + len(tag)
    end = current.index(b"</script>", start)
    source = (root / "field.js").read_bytes()
    if b"</script" in source.lower():
        raise SystemExit("field.js cannot be embedded verbatim")
    updated = current[:start] + source + current[end:]
    if updated != current:
        if options.check:
            raise SystemExit("embedded arithmetic differs from field.js")
        html.write_bytes(updated)
    print("explorer arithmetic matches field.js")


if __name__ == "__main__":
    main()
