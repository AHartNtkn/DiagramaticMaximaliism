"""Build an inspectable figure for the supplied native tables."""
import json
from pathlib import Path


def slim(report: dict, case: str) -> dict:
    keys = ("subject", "resources", "input_ports", "assignments", "terms", "effects",
            "strict_saving_term_ids", "capabilities", "bundles", "decision", "baseline", "counters")
    result = {key: report[key] for key in keys}
    result["case"] = case
    result["inspections"] = []
    for observation in report["inspections"]:
        value = {key: observation[key] for key in ("path", "cost", "factors_through_effect", "selected", "witness_rank")}
        value["witnesses"] = [{key: w[key] for key in ("term_ids", "effect_id", "calls", "answers")}
                              for w in observation["witnesses"]] if observation["selected"] else []
        result["inspections"].append(value)
    return result


def figure(report):
    payload = json.dumps([slim(report, report["subject"]["name"])], ensure_ascii=True).replace("<", "\\u003c")
    return Path(__file__).with_name("explorer.html").read_text().replace("__DATA__", payload)
