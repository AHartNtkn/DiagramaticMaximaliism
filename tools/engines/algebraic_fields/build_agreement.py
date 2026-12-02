"""Generate deterministic Python oracle vectors for the independent BigInt implementation."""
import argparse
import importlib.util
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parent


def vectors():
    spec = importlib.util.spec_from_file_location("agreement_core", ROOT / "synth.py")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    fields = list(json.loads((ROOT / "geometry_data.json").read_text())["fields"].values())
    fields.append({"polynomial": ["-2", "0", "1"], "interval": ["1", "2"]})
    randomizer = random.Random(9301)
    records = []
    for declaration in fields:
        f = engine.Field(declaration)
        for i in range(10):
            a = ["0"] if i == 0 else [str(randomizer.randrange(-5, 6)) for _ in range(f.degree)]
            b = [str(randomizer.randrange(-5, 6)) for _ in range(f.degree)]
            x, y = f.el(a), f.el(b)
            records.append({"field": declaration, "a": a, "b": b, "expected": {
                "sum": f.out(f.add(x, y)), "difference": f.out(f.sub(x, y)),
                "product": f.out(f.mul(x, y)), "inverse": f.out(f.inv(x)) if x else None,
                "sign_a": f.sign(x), "sign_b": f.sign(y)}})
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "data/agreement.json")
    arguments = parser.parse_args()
    result = vectors()
    arguments.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"vectors": len(result)}))


if __name__ == "__main__":
    main()
