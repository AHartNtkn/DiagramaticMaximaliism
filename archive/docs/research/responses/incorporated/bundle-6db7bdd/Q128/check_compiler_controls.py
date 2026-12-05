#!/usr/bin/env python3
"""Pre-fresh conformance and public reader/API checks for the sealed compiler."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from controls import controls
from context_synthesis import (
    compile_source, compare_query_plans, commit, derive_profiles, initial_state,
    make_state, query, reader_projection, rebase,
)


ROOT = Path(__file__).resolve().parent


def rejected(call):
    try:
        call()
    except (ValueError, KeyError, TypeError):
        return True
    raise AssertionError("An invalid or stale commitment was accepted")


def main():
    models = {name: compile_source(source) for name, source in controls().items()}
    (ROOT / "models").mkdir(exist_ok=True)
    for name, model in models.items():
        (ROOT / "models" / (name + ".json")).write_text(json.dumps(model, indent=2, ensure_ascii=False) + "\n")
    checks, examples = [], {}
    word = reader_projection(models["word"])
    state = initial_state(word)
    single = query(word, state, "position0", kind="substitution", value="B")
    collective = query(word, state, "position0", kind="substitution", value="B", scope_mode="chosen", scope=["position0", "position2"])
    assert [row["whole"] for row in single["realizations"]] == ["BBAB"]
    assert [row["whole"] for row in collective["realizations"]] == ["BBBB"]
    checks.append("same selection supports distinct explicit one-position and collective commitments")
    discovered = query(word, state, "position0", targets=["BBBB"], scope_mode="discover", require_change=True)
    assert [row["scope"] for row in discovered["realizations"]] == [["position0", "position2"]]
    assert discovered["minimal_successful_scopes"] == [["position0", "position2"]]
    assert not query(word, state, "position0", targets=["BBBB"], require_change=True)["realizations"]
    checks.append("collective scope is discovered from an empty singleton fibre and complete response marks")
    completed = commit(word, state, collective)
    new_state = completed["state"]
    assert new_state["version"] == 1 and set(new_state["assignment"].values()) == {"B"}
    rejected(lambda: commit(word, new_state, collective))
    checks.append("stale assignment version is rejected")
    retained = rebase(word, new_state, completed["record"], preserve="command")
    old_scope = retained["query"]["record"]["scopes"][0]
    assert old_scope == ["position0", "position2"]
    old_role = query(word, new_state, "position0", kind="substitution", value="A", scope_mode="chosen", scope=old_scope)
    new_role = query(word, new_state, "position0", kind="substitution", value="A", scope_mode="chosen", scope=["position0", "position1", "position2", "position3"])
    assert old_role["realizations"][0]["whole"] == "ABAB"
    assert new_role["realizations"][0]["whole"] == "AAAA"
    assert commit(word, new_state, old_role)["whole"] == "ABAB"
    checks.append("old repeated-position role survives BBBB and differs from selecting its new primitive role")
    atlas = derive_profiles(word, new_state)
    assert query(word, new_state, "position0", targets=["ABAB"], scope_mode="discover", atlas=atlas)["realizations"]
    rejected(lambda: query(word, state, "position0", targets=["ABAB"], atlas=atlas))
    checks.append("continued queries use new contexts and stale atlases are rejected")
    altered = deepcopy(collective)
    altered["realizations"][0]["assignment"]["position1"] = "A"
    rejected(lambda: commit(word, state, altered))
    altered = deepcopy(collective)
    altered["record"]["profiles"][0]["scope"] = ["position0"]
    rejected(lambda: commit(word, state, altered))
    checks.append("native patch and scope-derivation tampering are rejected")
    restricted = models["word-single"]
    assert not query(restricted, initial_state(restricted), "position0", targets=["BBBB"], scope_mode="discover", require_change=True)["realizations"]
    restriction = rebase(restricted, initial_state(restricted), completed["record"], preserve="command")
    assert restriction["status"] == "not_permitted" and restriction["rejected_scopes"]
    checks.append("permission change rejects a collective command without silently shrinking it")
    mask = reader_projection(models["mask"])
    ms = initial_state(mask)
    masked = query(mask, ms, "x", kind="substitution", value="1", scope_mode="discover", require_change=True)
    assert len(masked["realizations"]) == 2
    assert len({row["function_id"] for row in masked["realizations"]}) == 1
    assert len({tuple(row["assignment"].items()) for row in masked["realizations"]}) == 2
    rejected(lambda: commit(mask, ms, masked))
    checks.append("equal response maps retain distinct native scope patches and require a choice")
    impossible = query(mask, ms, "x", targets=["1"], scope_mode="discover")
    assert not impossible["realizations"]
    assert any(f["output_sort"] == "Bit" and all(row == [0,1] for row in f["marks"])
               for b in mask["polynomial_banks"] for f in b["functions"])
    checks.append("unrealizable constant bank map is never offered as a whole edit")
    selected = commit(mask, ms, masked, 0)
    law = models["mask-law"]
    law_command = rebase(law, initial_state(law), selected["record"], preserve="command")
    law_effect = rebase(law, initial_state(law), selected["record"], preserve="effect")
    assert law_command["query"]["realizations"][0]["whole"] == "1"
    assert not law_effect["query"]["realizations"]
    rejected(lambda: commit(law, initial_state(law), masked, 0))
    checks.append("law change separates command preservation from effect preservation and rejects direct old-model commit")
    multi = reader_projection(models["multisort-dag"])
    for value in ("0","1"):
        answer = query(multi, initial_state(multi), "a", kind="substitution", value=value)
        assert answer["realizations"][0]["whole"] == value
    for value in ("red","green","blue"):
        answer = query(multi, initial_state(multi), "b", kind="substitution", value=value)
        assert answer["realizations"][0]["whole"] == "0"
    rejected(lambda: query(multi, initial_state(multi), "locked", targets=["1"]))
    checks.append("multisort DAG references remain one binding, including tagged ID collisions and locked inputs")
    assert derive_profiles(models["nullary"], initial_state(models["nullary"]))["whole"] == ""
    checks.append("nullary operations, empty IDs/values, duplicate identical rows and zero editable inputs")
    comparison = compare_query_plans(models["word"], initial_state(models["word"]), "position0", targets=["BBBB"], scope_mode="discover", require_change=True)
    assert comparison["native_answers_agree"]
    checks.append("explicit overview and response protocols return the same native realizations")
    examples.update(word_single=single, word_collective=collective, word_discovery=discovered,
                    word_commit=completed, word_rebase=retained, word_old_role_A=old_role, word_new_role_A=new_role,
                    mask_query=masked, mask_no_lift=impossible, law_command=law_command, law_effect=law_effect,
                    comparison=comparison)
    (ROOT / "control-api-examples.json").write_text(json.dumps(examples, indent=2) + "\n")
    report = {"status": "all_pre_fresh_controls_passed", "control_sources": len(models), "checks": checks,
              "compiler_sha256": sha256((ROOT / "context_synthesis.py").read_bytes()).hexdigest(),
              "models": {name: {"scope_profiles": len(model["scope_profiles"]),
                                  "polynomial_maps": sum(len(bank["functions"]) for bank in model["polynomial_banks"])} for name, model in models.items()}}
    (ROOT / "compiler-control-results.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
