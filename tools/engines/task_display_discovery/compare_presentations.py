"""Compare two finite presentations under a shared post-loading cell contract."""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import tempfile

if __package__:
    from . import finite_check, finite_synth
    from .display_json import read, write
else:
    import finite_check
    import finite_synth
    from display_json import read, write


def fields(value, keys, where):
    if not isinstance(value, dict) or value.keys() != set(keys):
        raise ValueError(f"{where} needs exactly {', '.join(sorted(keys))}")


def unpack(presentation, budget):
    fields(presentation, ("states", "queries", "updates", "words"), "presentation")
    words = presentation["words"]
    system = {key: presentation[key] for key in ("states", "queries", "updates")}
    system["budget"] = budget
    finite_check.validate_spec(system)
    if not isinstance(words, list) or len(words) != len(system["states"]):
        raise ValueError("Give one binary source word for each state in table order.")
    if any(not isinstance(w, str) or set(w) - {"0", "1"} for w in words):
        raise ValueError("Source words must be binary strings.")
    if len({len(w) for w in words}) != 1 or len(set(words)) != len(words):
        raise ValueError("Source words must be distinct and of uniform width within a presentation.")
    return system, words


def state_isomorphism(left, right, translation):
    """Verify both round trips, every external reading and every named successor."""
    fields(translation, left["states"], "translation")
    if set(translation.values()) != set(right["states"]) or len(left["states"]) != len(right["states"]):
        raise ValueError("State translation must be a bijection onto the right-hand states.")
    indices = {name: index for index, name in enumerate(right["states"])}
    mapping = [indices[translation[name]] for name in left["states"]]
    for kind in ("queries", "updates"):
        if left[kind].keys() != right[kind].keys():
            raise ValueError(f"Presentations must implement the same external {kind}.")
        for name, row in left[kind].items():
            for i, cell in enumerate(row):
                expected = mapping[cell] if kind == "updates" else cell
                received = right[kind][name][mapping[i]]
                if type(expected) is not type(received) or expected != received:
                    raise ValueError(f"Translation fails at {kind}.{name} on state {left['states'][i]!r}.")
    return mapping


def inspection_depth(words, answers):
    """Minimum worst-case adaptive bit reads with only a promised input word."""
    @lru_cache(None)
    def depth(states):
        if all(type(answers[s]) is type(answers[states[0]]) and answers[s] == answers[states[0]]
               for s in states):
            return 0
        costs = []
        for bit in range(len(words[0])):
            zero = tuple(s for s in states if words[s][bit] == "0")
            if zero and len(zero) < len(states):
                one = tuple(s for s in states if words[s][bit] == "1")
                costs.append(1 + max(depth(zero), depth(one)))
        return min(costs)
    return depth(tuple(range(len(words))))


def source_costs(system, words, translated_words, certificate):
    """Keep mandatory source changes distinct from identifying addresses or routing."""
    profile = {
        "bits_per_source_word": len(words[0]),
        "direct_query_reads": {q: inspection_depth(words, values) for q, values in system["queries"].items()},
        "peak_source_bits_changed": {
            edit: max(sum(a != b for a, b in zip(words[i], words[j])) for i, j in enumerate(successors))
            for edit, successors in system["updates"].items()},
        "convert_to_other_presentation": {
            "minimum_worst_case_reads": inspection_depth(words, translated_words),
            "bits_to_emit": len(translated_words[0])},
    }
    if "loader" in certificate:
        profile["load_selected_design"] = {
            "minimum_worst_case_source_reads": inspection_depth(words, certificate["loader"]),
            "bits_to_emit": system["budget"]["bits"]}
    return profile


def compare(pair):
    fields(pair, ("left", "right", "translate", "budget"), "pair")
    left, left_words = unpack(pair["left"], pair["budget"])
    right, right_words = unpack(pair["right"], pair["budget"])
    mapping = state_isomorphism(left, right, pair["translate"])
    inverse = {j: i for i, j in enumerate(mapping)}
    result = {}
    for side, spec, words, translated in (
        ("left", left, left_words, [right_words[j] for j in mapping]),
        ("right", right, right_words, [left_words[inverse[j]] for j in range(len(inverse))])):
        cert = finite_synth.synthesize(spec)
        checked = finite_check.verify(spec, cert)
        result[side] = {"system": spec, "certificate": cert, "verification": checked,
                        "source_costs": source_costs(spec, words, translated, cert)}
    status = result["left"]["certificate"]["status"]
    if status != result["right"]["certificate"]["status"]:
        raise ValueError("Independent discovery disagrees at an isomorphic post-loading budget.")
    return {"post_loading_status": status, "translation": pair["translate"], **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="New directory for results and certificates")
    args = parser.parse_args()
    try:
        dest = args.out.resolve()
        if dest.exists():
            raise ValueError(f"Choose a new output directory. {dest} already exists.")
        result = compare(read(args.input))
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as staging:
            folder = Path(staging) / "output"
            folder.mkdir()
            for side in ("left", "right"):
                for key in ("system", "certificate"):
                    obj = result[side].pop(key)
                    filename = f"{side}-{key}.json"
                    write(folder / filename, obj)
                    result[side][key] = filename
            write(folder / "comparison.json", result)
            folder.rename(dest)
        print(json.dumps(result, indent=2))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.exit(2, f"presentation comparison: {exc}\n")


if __name__ == "__main__":
    main()
