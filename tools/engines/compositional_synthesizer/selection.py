"""Law-set inclusion and parallel quality drive final composition selection."""
from fractions import Fraction
import json


def law_features(bundle):
    result = {}
    for scene in bundle["legacy"]["scenes"]:
        features = [{"law": e["law"], "scope": e["scope"]}
                    for e in scene["ledger"]["input_obligations"] if e["enforcement"] == "absorbed"]
        result[scene["id"]] = features
    for scene in bundle["scenes"]:
        binding = scene["binding"]
        scope = ({"operation": binding["symbol"]} if binding["mode"] == "operation" else
                 {"composition": binding["composition"], "source": binding["source"],
                  "target": binding["target"], "identity": binding["identity"]})
        result[scene["id"]] = [{"law": e["law"], "scope": scope} for e in scene["ledger"]["entries"] if e["status"] == "A"]
    return {key: sorted(values, key=lambda v: json.dumps(v, sort_keys=True)) for key, values in result.items()}


def select(bundle):
    features = law_features(bundle)
    encoded = {scene: {json.dumps(v, sort_keys=True) for v in values} for scene, values in features.items()}
    by_id = {q["scene"]: q for q in bundle["quality"]}
    results, selected = [], set()
    for comparison in bundle["comparisons"]:
        task = comparison["task"]
        eligible = [v for v in comparison["joint"]["vectors"] if by_id[v["scene"]]["qualifies"]
                    and not by_id[v["scene"]]["tasks"][task]["unsupported"]]
        law_dominance, joint_dominance = [], []
        for left in eligible:
            for right in eligible:
                a, b = left["scene"], right["scene"]
                if a == b or not encoded[a] >= encoded[b]:
                    continue
                more_laws = encoded[a] > encoded[b]
                if more_laws:
                    law_dominance.append([a, b])
                lc, rc = left["costs"], right["costs"]
                lb = [Fraction(*x) if type(x) is list else x for x in left["benefits"]]
                rb = [Fraction(*x) if type(x) is list else x for x in right["benefits"]]
                weak = all(x <= y for x, y in zip(lc, rc)) and all(x >= y for x, y in zip(lb, rb))
                strict = more_laws or lc != rc or lb != rb
                if weak and strict:
                    joint_dominance.append([a, b])
        law_losers = {b for a, b in law_dominance}
        joint_losers = {b for a, b in joint_dominance}
        law_frontier = [v["scene"] for v in eligible if v["scene"] not in law_losers]
        joint_frontier = [v["scene"] for v in eligible if v["scene"] not in joint_losers]
        selected.update(joint_frontier)
        results.append({"task": task, "law_frontier": law_frontier, "absorption_spatial_frontier": joint_frontier,
                        "law_dominance": law_dominance, "absorption_spatial_dominance": joint_dominance,
                        "features": [{"scene": v["scene"], "absorbed": features[v["scene"]]} for v in eligible]})
    return {"model": "set-inclusion-and-unweighted-spatial-pareto", "tasks": results,
            "selected_scene_ids": sorted(selected)}
