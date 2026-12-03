"""Replay the deployed readers' exact transactions in a standalone inspection view."""
from itertools import product
from pathlib import Path
import json

from read_design import Reader, frame_from_spec


def transactions(spec, design):
    frame = frame_from_spec(spec)
    if spec["signature"] != "partial_unary_operations":
        sorts = spec["sorts"] if "sorts" in spec else [spec["states"]] * 2
        return {",".join(map(str, args)): Reader(frame, design).query(args)
                for args in product(*(range(len(sort)) for sort in sorts))}
    starts = []
    for start, row in enumerate(spec["delta"]):
        reader = Reader(frame, design)
        initial = reader.initialize(start)
        state = reader.get_state()
        steps = []
        for command, target in enumerate(row):
            reader = Reader(frame, design)
            reader.initialize(start)
            result = reader.step(command)
            result["cost"] = {k: value-initial["cost"][k] for k, value in result["cost"].items()}
            # This index is maintained by the reference subject separately. It
            # must not become an endpoint answer when identification was waived.
            result["reference_next"] = start if target is None else target
            result["after"] = reader.get_state()
            steps.append(result)
        starts.append({"cost": initial["cost"], "state": state, "steps": steps})
    return starts


def render(spec, core, decision):
    designs = [{**design, "transactions": transactions(spec, design)} for design in decision["designs"]]
    data = {"spec": spec, "profiles": decision["profiles"], "designs": designs,
            "records": core["minimum_records"]["value"], "fields": core["minimum_data_cells"]["value"],
            "uncovered": core.get("uncovered", [])}
    payload = json.dumps(data, ensure_ascii=True, allow_nan=False).replace("<", "\\u003c")
    root = Path(__file__).resolve().parent
    template = (root / "viewer.html").read_text(encoding="utf-8")
    return template.replace("/*AUX_SCRIPT*/", (root / "viewer.js").read_text(encoding="utf-8")).replace("/*AUX_DATA*/", payload)
