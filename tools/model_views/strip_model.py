"""Discover a translation/shear model and make an offline drawing from native laws."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

METHOD = (Path(__file__).resolve().parents[2] / "archive/docs/research/responses"
          / "incorporated/bundle-5d0d3e2/Q191")
TEMPLATE = Path(__file__).with_name("strip-model.html.in")


def compile_source(source, temp, budget):
    chart, receipt, model = (temp / name for name in ("chart.json", "receipt.json", "model.json"))
    subprocess.run([sys.executable, str(METHOD / "design_recognizer.py"), str(source),
                    "--output", str(chart), "--receipt", str(receipt),
                    "--feature-budget", str(budget)], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([sys.executable, str(METHOD / "compile_geometry.py"),
                    str(source), str(chart), str(model)], check=True, stdout=subprocess.DEVNULL)
    data = json.loads(model.read_text())
    # Carry arbitrary integers to the JavaScript reader without rounding in JSON.parse.
    coeffs = data["calibration"]["p_coefficients"]
    data["calibration"]["p_coefficients"] = [str(value) for value in coeffs]
    for key in ("to_register", "from_register"):
        matrix = data["register_chart"][key]
        data["register_chart"][key] = [[str(value) for value in row] for row in matrix]
    return {key: data[key] for key in ("format", "name", "description", "degree",
                                       "calibration", "register_chart")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--feature-budget", type=int, default=6)
    args = parser.parse_args()
    try:
        if args.output.resolve() in {p.resolve() for p in args.sources}:
            parser.error("Choose an output file distinct from the native laws.")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=args.output.parent) as folder:
            temp = Path(folder)
            models = [compile_source(source, temp, args.feature_budget) for source in args.sources]
            payload = json.dumps(models, ensure_ascii=True).replace("<", r"\u003c")
            html = TEMPLATE.read_text().replace("{{MODELS}}", payload)
            path = temp / "reader.html"
            path.write_text(html)
            path.replace(args.output)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
