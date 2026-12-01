"""Final entry point appended to the two independent verification kernels."""

Q59_COMBINATORS = (
    "matching", "fix", "family", "transpose", "saturate", "conjugate", "quiver",
    "pullback", "mark_units", "erase_units", "choose", "functions", "closure", "reindex", "overlay",
    "cells", "unordered", "tensor", "transport", "partition", "fibre", "ranked_edges", "reach",
    "distinct_masks", "inclusion", "upper", "preimage", "mirror", "bit_injection", "hamming",
    "equal_value", "diagnostic",
)


def _q59_operators(value):
    result = set()
    if type(value) is dict:
        if "op" in value:
            result.add(value["op"])
        for child in value.values():
            result.update(_q59_operators(child))
    elif type(value) is list:
        for child in value:
            result.update(_q59_operators(child))
    return result


def check_q59(raw, bundle):
    keys(bundle, ("version", "legacy", "expansions", "expansion_ledgers", "compatibility_active",
                  "scenes", "search", "quality", "comparisons", "selection"), "Q59 bundle")
    exact(bundle["version"], "Q59-1", "bundle version")
    legacy = bundle["legacy"]
    check(raw, legacy)
    normalized, tasks = legacy["normalized"], legacy["tasks"]
    x_check_expansions(normalized, legacy["scenes"], bundle["expansions"])
    x_check_expansion_ledgers(legacy["scenes"], bundle["expansion_ledgers"])
    search = bundle["search"]
    keys(search, ("disabled", "productions", "fragment"), "search certificate")
    disabled = sequence(search["disabled"], "disabled combinators")
    require(all(type(x) is str and x in Q59_COMBINATORS for x in disabled), "undeclared disabled combinator")
    exact(disabled, sorted(set(disabled)), "ablation set")
    exact(search["fragment"], "matching families and endpoints; closure depth fixed by explicit productions", "search fragment")
    active = [i for i, term in enumerate(bundle["expansions"]) if not (_q59_operators(term) & set(disabled))]
    exact(bundle["compatibility_active"], active, "active expanded compatibility terms")
    expected, attempts = x_expected_candidates(normalized, disabled)
    exact(search["productions"], attempts, "complete structural production log")
    scenes = sequence(bundle["scenes"], "new scenes")
    require(len(scenes) == len(expected), "incomplete or extra native composition roster")
    exact([scene.get("id") for scene in scenes], list(range(len(legacy["scenes"]), len(legacy["scenes"]) + len(scenes))), "new scene indices")
    exact([{k: scene.get(k) for k in ("term", "binding")} for scene in scenes], expected, "canonical native composition roster")
    quality = [legacy["quality"][i] for i in active]
    truths = evaluate_tasks(normalized, tasks, _raw_reader(normalized, legacy["structural"]))
    native_A, native_E = 0, 0
    for scene in scenes:
        reader, statistics = x_check_bound(normalized, scene)
        measured = quality_for_scene(normalized, tasks, scene, reader, statistics)
        for answer, truth in zip(measured["tasks"], truths):
            if not answer["unsupported"]:
                exact(answer["answers"], truth["answers"], "native geometric task answers")
        quality.append(measured)
        native_A += sum(entry["status"] == "A" for entry in scene["ledger"]["entries"])
        native_E += sum(entry["status"] == "E" for entry in scene["ledger"]["entries"])
    exact(bundle["quality"], quality, "Q59 exact task and spatial measurements")
    exact(bundle["comparisons"], compare_quality(quality, len(tasks)), "Q59 unweighted Pareto fronts")
    exact(bundle["selection"], x_selection(bundle), "law-inclusion and spatial selection")
    compatibility_A = sum(e["status"] == "A" for ledger in bundle["expansion_ledgers"] for e in ledger["entries"])
    compatibility_E = sum(e["status"] == "E" for ledger in bundle["expansion_ledgers"] for e in ledger["entries"])
    return {"accepted": True, "expanded_compatibility_scenes": len(legacy["scenes"]),
            "active_compatibility_scenes": len(active), "native_composed_scenes": len(scenes),
            "native_A": native_A, "native_E_with_countercodes": native_E,
            "compatibility_A": compatibility_A, "compatibility_E_with_countercodes": compatibility_E,
            "tasks": len(tasks), "native_supported_assignments": sum(t["cases"] for q in quality[len(active):]
                                                                       for t in q["tasks"] if not t["unsupported"])}


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)
    if len(arguments) != 2:
        print("usage: python3 -I checker.py INPUT.json BUNDLE.json", file=sys.stderr)
        return 2
    try:
        raw = json.loads(Path(arguments[0]).read_text(encoding="utf-8"))
        bundle = json.loads(Path(arguments[1]).read_text(encoding="utf-8"))
        result = check_q59(raw, bundle)
    except (ValueError, KeyError, IndexError, TypeError, StopIteration, OSError, OverflowError) as error:
        print(json.dumps({"accepted": False, "error": str(error)}, sort_keys=True))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
