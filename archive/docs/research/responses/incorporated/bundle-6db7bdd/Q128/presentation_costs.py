#!/usr/bin/env python3
"""Account for delivered drawing conventions, aliases, marks, and serialized sizes."""
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class Elements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.counts = Counter()

    def handle_starttag(self, tag, attrs):
        self.counts[tag] += 1

    def handle_startendtag(self, tag, attrs):
        self.counts[tag] += 1


def main():
    geometry = json.loads((ROOT / "workbench-geometry.json").read_text())
    figures = json.loads((ROOT / "figure-data.json").read_text())["figures"]
    parser = Elements()
    html = (ROOT / "Q128-04-workbench.html").read_text()
    parser.feed(html)
    conventions = [
        "A filled dot denotes membership of one input/output pair.",
        "An unmarked cell denies that pair.",
        "An orange frame or ring denotes the selected scope or proposed replacement.",
        "A teal dashed frame denotes the current common replacement value.",
        "A magenta underline denotes a desired whole-output category.",
        "Numbered arrowheads identify ordered argument ports.",
        "Crossing reference lines do not join.",
        "Repeated references to one input ID retain that input's identity.",
        "Escaped tuple labels serialize argument tuples, while native values remain strings.",
        "Short function aliases are local to one model and resolve to displayed full function keys.",
        "Selecting a realization commits an exact scope/value pair rather than a whole-output equivalence class.",
        "A version or law change requires revalidation or an explicitly qualified rebase.",
    ]
    result = {
        "schema": "q128-04.presentation-ledger/1",
        "status": "counted",
        "presentation_convention_definitions": conventions,
        "presentation_convention_definition_count": len(conventions),
        "function_alias_definitions": sum(len(m["function_alias_definitions"]) for m in geometry["models"]),
        "compiled_library_binary_sites": geometry["inspectable_library_binary_sites"],
        "illustrative_binary_sites": sum(f["geometry"]["binary_sites"] for f in figures),
        "printed_library_label_characters": sum(m["printed_library_label_characters"] for m in geometry["models"]),
        "printed_figure_label_characters": sum(f["geometry"]["printed_label_characters"] for f in figures),
        "static_html_element_counts": dict(sorted(parser.counts.items())),
        "standalone_html_utf8_bytes": len(html.encode()),
        "serialized_compiled_models_utf8_bytes": geometry["model_json_bytes"],
        "figure_svg_utf8_bytes": sum((ROOT / f["svg"]).stat().st_size for f in figures),
        "figure_png_bytes": sum((ROOT / f["png"]).stat().st_size for f in figures),
        "qualification": "This ledger charges physical definitions and serialized presentation resources separately from protocol action prices. Convention definitions overlap the baseline semantic teaching lists and must not be summed as independent human learning times. Runtime native and response drawings, cached atlases, complete query answers, and retained assignments are additional and are counted by their reader/model ledgers. No human-time price is inferred.",
    }
    (ROOT / "presentation-ledger.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("presentation_convention_definitions", "static_html_element_counts")}, indent=2))


if __name__ == "__main__":
    main()
