"""Identify an optimal whole-scan layout under finitely many instrument settings."""
from functools import lru_cache
from itertools import product


def task_answer(bits, task):
    if task == "subset":
        return bits
    if task == "count":
        return sum(bits)
    if task == "hull":
        indices = [i for i, bit in enumerate(bits) if bit]
        return (indices[0], indices[-1]) if indices else ()
    raise ValueError("Unknown task")


def reports(bits, sites, gains, threshold):
    result = []
    for x, y in sites:
        signal = sum(bit * gains.get(str((x - u) ** 2 + (y - v) ** 2), 0)
                     for bit, (u, v) in zip(bits, sites))
        result.append(int(signal >= threshold))
    return tuple(result)


def design(source):
    layouts, devices = source["layouts"], source["devices"]
    if not layouts or not devices or len({x["name"] for x in layouts}) != len(layouts):
        raise ValueError("Provide named layouts and at least one device")
    n = len(layouts[0]["sites"])
    for layout in layouts:
        sites = layout["sites"]
        if (not n or len(sites) != n or any(len(p) != 2 or any(type(a) is not int for a in p) for p in sites)
                or len(set(map(tuple, sites))) != n or type(layout["cost"]) is not int or layout["cost"] <= 0):
            raise ValueError("Each layout needs distinct integer sites for all glyphs and a positive scan price")
    if any(type(d["threshold"]) is not int or d["threshold"] <= 0 or
           any(type(v) is not int for v in d["gains"].values()) for d in devices):
        raise ValueError("Use integer gains and a positive integer threshold")
    patterns = list(product((0, 1), repeat=n))
    optima, diagnostics = [], []
    trials = {}
    for device_index, device in enumerate(devices):
        feasible, losses = [], {}
        for layout in layouts:
            name = layout["name"]
            seen = {}
            for bits in patterns:
                observation = reports(bits, layout["sites"], device["gains"], device["threshold"])
                answer = task_answer(bits, source["task"])
                if observation in seen and seen[observation][0] != answer:
                    losses.setdefault(name, [list(seen[observation][1]), list(bits)])
                seen[observation] = (answer, bits)
                if layout.get("calibrate", True):
                    for site, bit in enumerate(observation):
                        key = (name, bits, site)
                        trials.setdefault(key, []).append(bit)
            if name not in losses:
                feasible.append((layout["cost"], name))
        minimum_cost = min((cost for cost, _ in feasible), default=None)
        choices = {name for cost, name in feasible if cost == minimum_cost}
        optima.append(choices)
        diagnostics.append({"device": device_index, "best": sorted(choices), "collisions": losses})

    depth, tree = plan_trials(optima, trials)
    return {"minimum_worst_case_trials": depth, "plan": tree, "device_results": diagnostics}


def plan_trials(optima, trials):
    """Choose among optimal designs using permitted binary trials on finite device hypotheses.

    optima[i] contains all best designs for hypothesis i. Each trial key describes a
    physical action (layout, known bit pattern, addressed site). Its prediction vector
    has one binary report per hypothesis. An empty optimum means no feasible design.
    """
    # Trials with the same prediction vector make the same distinction.
    signatures = {}
    for trial, signature in trials.items():
        signatures.setdefault(tuple(signature), trial)

    @lru_cache(None)
    def plan(indices):
        if all(not optima[i] for i in indices):
            return 0, {"no_feasible_layout": True}
        common = set.intersection(*(optima[i] for i in indices))
        if common:
            return 0, {"choose": sorted(common)}
        best = None
        for signature, (name, bits, site) in signatures.items():
            parts = [tuple(i for i in indices if signature[i] == bit) for bit in (0, 1)]
            if not all(parts):
                continue
            branches = [plan(part) for part in parts]
            if any(depth is None for depth, _ in branches):
                continue
            depth = 1 + max(depth for depth, _ in branches)
            if best is None or depth < best[0]:
                best = (depth, {"layout": name, "pattern": list(bits), "site": site,
                                "on_bit": [node for _, node in branches]})
        if best is not None:
            return best
        groups = {}
        for i in indices:
            groups.setdefault(tuple(s[i] for s in signatures), []).append(i)
        unresolved = [group for group in groups.values() if any(optima[i] for i in group)
                      and not set.intersection(*(optima[i] for i in group))]
        return None, {"indistinguishable_groups_with_no_common_decision": unresolved}

    return plan(tuple(range(len(optima))))
