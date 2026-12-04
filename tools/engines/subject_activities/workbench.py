"""Build or independently check the design alternatives for a native finite subject."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from activities import analyze
from checks import audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build","check"))
    parser.add_argument("source", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--intervals", type=int, default=1)
    args = parser.parse_args()
    try:
        data = json.loads(args.source.read_text())
        if args.action == "build":
            if args.directory.exists():
                raise ValueError("Choose a fresh output directory")
            result = analyze(data, args.intervals)
            audit(data, result, args.intervals)
            args.directory.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=args.directory.parent) as tmp:
                stage = Path(tmp) / "activity"
                stage.mkdir()
                payload = json.dumps(result, ensure_ascii=False, indent=2)
                (stage / "activities.json").write_text(payload+"\n")
                page = Path(__file__).with_name("viewer.html").read_text()
                (stage / "diagram.html").write_text(page.replace("__ACTIVITIES__",payload.replace("<",r"\u003c")))
                stage.rename(args.directory)
        else:
            result = json.loads((args.directory / "activities.json").read_text())
            audit(data, result, args.intervals)
            page = (args.directory / "diagram.html").read_text()
            start = '<script id="data" type="application/json">'
            embedded = json.loads(page.split(start,1)[1].split("</script>",1)[0])
            audit(data, embedded, args.intervals)
        print(f'{len(result["active_capabilities"])} native activities; '
              f'{len(result["display"]["maximal_profiles"])} maximal line designs.')
    except (KeyError, IndexError, OSError, ValueError, TypeError, ZeroDivisionError) as err:
        parser.exit(1, f"{err}\n")


if __name__ == "__main__":
    main()
