#!/usr/bin/env python3
"""Independently check the seven static figures' sites and native row outputs.

This checks exact SVG site metadata/paint and original native definitions.
It does not automate legibility assessment or prove geometric clearance.
"""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

from verify_native import native_whole, require, sha

ROOT = Path(__file__).resolve().parent.parent


def main():
    metadata = json.loads((ROOT / "figure-data.json").read_text())
    results = []
    total_sites = total_outputs = 0
    for figure in metadata["figures"]:
        name = figure["name"]
        panels = figure["interpretation"]["panels"]
        svg_path = ROOT / figure["svg"]
        png_path = ROOT / figure["png"]
        require(sha(svg_path) == figure["svg_sha256"], "SVG metadata hash mismatch")
        require(sha(png_path) == figure["png_sha256"], "PNG metadata hash mismatch")
        groups = [element for element in ET.parse(svg_path).getroot().iter()
                  if element.attrib.get("class") == "incidence-site"]
        expected = [(panel["function_id"], str(i), str(j), str(bit))
                    for panel in panels for i, row in enumerate(panel["marks"])
                    for j, bit in enumerate(row)]
        actual = [(element.attrib["data-table-id"], element.attrib["data-row"],
                   element.attrib["data-column"], element.attrib["data-bit"]) for element in groups]
        require(actual == expected, "SVG site identity/bit mismatch: " + name)
        for element in groups:
            dots = [child for child in element if child.tag.rsplit("}", 1)[-1] == "circle"
                    and child.attrib.get("fill") == "#172d3a"]
            require(len(dots) == int(element.attrib["data-bit"]), "painted membership mismatch")
        output_checks = 0
        for panel_index, panel in enumerate(panels):
            require(all(sum(row) == 1 for row in panel["marks"]), "map is not single-valued")
            decoded = [panel["columns"][row.index(1)] for row in panel["marks"]]
            require(decoded == panel["values"], "incidence decode differs from metadata")
            for row, wanted in zip(panel["rows"], decoded):
                require(len(row) == 1, "unary response required")
                value = row[0]
                if name.startswith(("01", "02", "03", "07")):
                    assignment = {edge: "1" for edge in ("su", "ut", "sv", "vt", "uv")}
                    if name.startswith("02"):
                        assignment.update(su="0", vt="0", uv="0")
                    assignment.update({edge: value for edge in panel["scope"]})
                    law = "maximum" if name.startswith("03") and panel_index > 0 else "sum"
                    native = native_whole(assignment, law)
                elif name.startswith(("04", "05")):
                    letters = list("ABAB" if name.startswith("04") else "BBBB")
                    for identifier in panel["scope"]:
                        letters[int(identifier[len("position"):])] = value
                    native = "".join(letters)
                else:
                    require(name.startswith("06"), "unknown figure semantics")
                    native = "0"
                require(native == wanted, "native row output mismatch: " + name)
                output_checks += 1
        results.append({"figure": name, "svg_sha256": sha(svg_path), "png_sha256": sha(png_path),
                        "binary_sites_checked": len(groups), "native_row_outputs_checked": output_checks})
        total_sites += len(groups)
        total_outputs += output_checks
    require(len(results) == 7 and total_sites == 226 and total_outputs == 42, "expected review coverage")
    result = {"schema": "q128-04.static-native-mark-review/1", "status": "passed",
              "checker_sha256": sha(Path(__file__).resolve()), "figure_data_sha256": sha(ROOT / "figure-data.json"),
              "binary_sites_checked": total_sites, "native_row_outputs_checked": total_outputs,
              "compiler_or_reader_imported": False, "geometric_clearance_claim": False, "figures": results}
    (Path(__file__).resolve().parent / "figure-mark-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "binary_sites_checked", "native_row_outputs_checked")}, indent=2))


if __name__ == "__main__":
    main()
