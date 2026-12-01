"""Independent verifier for law-set and spatial selection; stdlib globals only."""


def x_selection(bundle):
    signatures = {}
    for old_scene in bundle["legacy"]["scenes"]:
        signatures[old_scene["id"]] = [dict(law=item["law"], scope=item["scope"])
                                      for item in old_scene["ledger"]["input_obligations"]
                                      if item["enforcement"] == "absorbed"]
    for new_scene in bundle["scenes"]:
        binding = new_scene["binding"]
        if binding["mode"] == "operation":
            scope = {"operation": binding["symbol"]}
        else:
            scope = {name: binding[name] for name in ("composition", "source", "target", "identity")}
        signatures[new_scene["id"]] = [dict(law=item["law"], scope=scope)
                                      for item in new_scene["ledger"]["entries"] if item["status"] == "A"]
    for scene_id in signatures:
        signatures[scene_id].sort(key=lambda item: json.dumps(item, sort_keys=True))
    signature_sets = {key: frozenset(json.dumps(item, sort_keys=True) for item in values)
                      for key, values in signatures.items()}
    quality = {q["scene"]: q for q in bundle["quality"]}
    result, selected = [], set()
    for comp in bundle["comparisons"]:
        task_index = comp["task"]
        candidates = [v for v in comp["joint"]["vectors"]
                      if quality[v["scene"]]["qualifies"] and
                      quality[v["scene"]]["tasks"][task_index]["unsupported"] is False]
        law_rel, both_rel = [], []
        for a, b in itertools.product(candidates, repeat=2):
            first, second = a["scene"], b["scene"]
            if first == second:
                continue
            before, after = signature_sets[first], signature_sets[second]
            if after < before:
                law_rel.append([first, second])
            if not after <= before:
                continue
            def numeric(v):
                return tuple(Fraction(*x) if type(x) is list else Fraction(x) for x in v)
            ca, cb = numeric(a["costs"]), numeric(b["costs"])
            ga, gb = numeric(a["benefits"]), numeric(b["benefits"])
            if not any(x > y for x, y in zip(ca, cb)) and not any(x < y for x, y in zip(ga, gb)):
                if before != after or ca != cb or ga != gb:
                    both_rel.append([first, second])
        law_front = [v["scene"] for v in candidates if all(v["scene"] != b for a, b in law_rel)]
        both_front = [v["scene"] for v in candidates if all(v["scene"] != b for a, b in both_rel)]
        selected.update(both_front)
        result.append({"task": task_index, "law_frontier": law_front,
                       "absorption_spatial_frontier": both_front, "law_dominance": law_rel,
                       "absorption_spatial_dominance": both_rel,
                       "features": [{"scene": v["scene"], "absorbed": signatures[v["scene"]]} for v in candidates]})
    return {"model": "set-inclusion-and-unweighted-spatial-pareto", "tasks": result,
            "selected_scene_ids": sorted(selected)}
