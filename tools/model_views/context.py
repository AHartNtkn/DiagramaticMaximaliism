"""Build a self-contained reader for edits on one or more finite, typed calculations."""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


METHOD = (Path(__file__).resolve().parents[2] / "archive/docs/research/responses"
          / "incorporated/bundle-6db7bdd/Q128")


def build(sources, output):
    if output.resolve() in {source.resolve() for source in sources}:
        raise ValueError("Choose an HTML output distinct from the native sources.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as folder:
        directory = Path(folder)
        models = []
        for i, source in enumerate(sources):
            model = directory / f"model-{i}.json"
            subprocess.run([sys.executable, str(METHOD / "context_synthesis.py"), str(source),
                            str(model)], check=True, stdout=subprocess.DEVNULL)
            models.append(model)
        # The renderer also produces a size ledger alongside its HTML.
        # Keep that intermediate in this build's directory.
        reader = directory / "reader.html"
        subprocess.run([sys.executable, str(METHOD / "build_viewer.py"),
                        *map(str, models), "--output", str(reader)], check=True, stdout=subprocess.DEVNULL)
        reader.replace(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, nargs="+", help="Native circuit JSON files")
    parser.add_argument("--output", type=Path, required=True, help="Output HTML page")
    args = parser.parse_args()
    try:
        build(args.sources, args.output)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
