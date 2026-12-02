#!/usr/bin/env python3
"""End-to-end interactive diagram compiler (`dm.py build`).

Compiles audited and repaired mathematical specifications into self-contained,
offline interactive HTML/SVG workbenches backed by independent exact checkers:

  - Finite interactive candidates & automated repair (`dm.candidate/1`,
    `dm.bundle/1`, `q100.*`, `q103.finite/1`) -> interactive state/gesture
    canvas, retraction arrows, synchronized linked views, visual cue overlays
    with drag refutation paths, quantizer grid, and before/after Pareto toggle.
  - Continuous semialgebraic candidates (`dm.continuous/1`, `symbolic_auditor`)
    -> smooth 2D continuous dragging, live exact-polynomial retraction vectors,
    cue contour overlays, synchronized linked view commutation plot, and
    one-click jumps to certified CAD counterexamples.
  - Multi-step & nonlinear visual proofs (`multistep_visual_proofs`) ->
    live draggable planar geometry workbench executing all 16 affine/projective/
    metric/conic constructors, step-by-step DAG scrubber, dependency graph,
    live claim evaluation, and minimal ambient-axiom support antichains.
  - Algebraic carrier discovery (`algebraic_carrier_discovery`) ->
    interactive Pareto carrier explorer with family-native geometric renderers
    (permutation braid strands, projective incidence planes, Birkhoff lattice
    Hasse coordinates, and affine/orthogonal coordinate spaces) + live
    operation verification against the opaque source tables.
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from audit import (  # noqa: E402
    AuditSpecError,
    _eval_q100_expr,
    _eval_vec,
    _fmt_fraction,
    detect_kind,
    load_exact_json,
    lower_dm_continuous,
    lower_dm_spec,
    run_audit,
)


def _eval_bool(expr: Any, x: tuple[Fraction, ...]) -> bool:
    return bool(_eval_q100_expr(expr, {"x": x}))


def _eval_v_vec(vec: list[Any], v: tuple[Fraction, ...]) -> tuple[Fraction, ...]:
    env = {"v": v}
    out: list[Fraction] = []
    for item in vec:
        val = _eval_q100_expr(item, env)
        if not isinstance(val, Fraction):
            raise AuditSpecError(f"Expected rational view vector component, got {val!r}")
        out.append(val)
    return tuple(out)


def _rat_float(val: Any) -> float:
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, list) and len(val) == 2 and all(isinstance(x, int) for x in val):
        return float(Fraction(val[0], val[1]))
    if isinstance(val, str):
        return float(Fraction(val.strip()))
    return 0.0


def _rat_str(val: Any) -> str:
    if isinstance(val, list) and len(val) == 2 and all(isinstance(x, int) for x in val):
        return _fmt_fraction(Fraction(val[0], val[1]))
    if isinstance(val, Fraction):
        return _fmt_fraction(val)
    return str(val)


def _project_to_2d(vec: list[float]) -> list[float]:
    if not vec:
        return [0.0, 0.0]
    if len(vec) == 1:
        return [vec[0], 0.0]
    if len(vec) == 2:
        return [vec[0], vec[1]]
    # Deterministic oblique projection for d >= 3
    x = vec[0] + sum(0.45 * vec[k] * (1 if k % 2 == 0 else -0.6) for k in range(2, len(vec)))
    y = vec[1] + sum(0.45 * vec[k] * (0.8 if k % 2 == 0 else 0.7) for k in range(2, len(vec)))
    return [x, y]


# ---------------------------------------------------------------------------
# Payload Compiler 1: Finite Candidates & Automated Repair (`finite_workbench`)
# ---------------------------------------------------------------------------

def _compile_finite_candidate_from_q100(
    cand_spec: dict[str, Any],
    audit_rec: dict[str, Any],
    *,
    label_prefix: str = "",
) -> dict[str, Any]:
    st_info = audit_rec["states"]
    ambient_raw: list[list[str]] = st_info["ambient"]
    legal_indices = set(st_info["legal"])
    ambient_pts = [tuple(Fraction(v) for v in row) for row in ambient_raw]
    pt_to_idx = {pt: i for i, pt in enumerate(ambient_pts)}

    states: list[dict[str, Any]] = []
    for i, pt in enumerate(ambient_pts):
        is_legal = i in legal_indices
        geom_vec = _eval_vec(cand_spec["geometry"], pt)
        geom_strs = [_fmt_fraction(v) for v in geom_vec]
        geom_2d = _project_to_2d([float(v) for v in geom_vec])
        rep_pt = _eval_vec(cand_spec["repair"], pt)
        rep_idx = pt_to_idx.get(rep_pt)
        task_strs = [_fmt_fraction(v) for v in _eval_vec(cand_spec["task"], pt)] if is_legal else None
        obs_strs = [_fmt_fraction(v) for v in _eval_vec(cand_spec["observation"], pt)] if is_legal else None
        states.append(
            {
                "id": f"s{i}",
                "index": i,
                "label": "(" + ", ".join(ambient_raw[i]) + ")",
                "raw": ambient_raw[i],
                "legal": is_legal,
                "geom_str": geom_strs,
                "pos": geom_2d,
                "repair_target": f"s{rep_idx}" if rep_idx is not None else None,
                "task": "(" + ", ".join(task_strs) + ")" if task_strs is not None else None,
                "observation": "(" + ", ".join(obs_strs) + ")" if obs_strs is not None else None,
            }
        )

    # Gestures (transitions between legal states)
    gestures: list[dict[str, Any]] = []
    for g in cand_spec.get("gestures", []):
        edges: list[dict[str, Any]] = []
        for i in sorted(legal_indices):
            pt = ambient_pts[i]
            if _eval_bool(g["guard"], pt):
                nxt = _eval_vec(g["next"], pt)
                tgt = pt_to_idx.get(nxt)
                edges.append(
                    {
                        "from": f"s{i}",
                        "to": f"s{tgt}" if tgt is not None else None,
                        "legal_target": tgt in legal_indices if tgt is not None else False,
                    }
                )
        gestures.append({"id": g["id"], "edges": edges})

    # Cues + refutation drag paths
    cues_out: list[dict[str, Any]] = []
    spec_cues = {c["id"]: c for c in cand_spec.get("cues", [])}
    for c_aud in audit_rec.get("cues", []):
        cid = c_aud["id"]
        c_spec = spec_cues.get(cid)
        pos_states: list[str] = []
        mean_states: list[str] = []
        if c_spec is not None:
            for i in sorted(legal_indices):
                pt = ambient_pts[i]
                if _eval_bool(c_spec["test"], pt):
                    pos_states.append(f"s{i}")
                if _eval_bool(c_spec["meaning"], pt):
                    mean_states.append(f"s{i}")
        bad_states = [f"s{idx}" for idx in c_aud.get("warrant_bad", [])]
        refutations = []
        for ref in c_aud.get("refutations", [])[:3]:
            # Trace step-by-step path from ref['start'] following ref['word']
            path = [f"s{ref['start']}"]
            cur = ref["start"]
            g_by_id = {g["id"]: g for g in cand_spec.get("gestures", [])}
            for step_name in ref.get("word", []):
                gname = step_name[2:] if step_name.startswith("g:") else step_name
                gdef = g_by_id.get(gname)
                if gdef is not None and 0 <= cur < len(ambient_pts):
                    nxt = _eval_vec(gdef["next"], ambient_pts[cur])
                    nxt_i = pt_to_idx.get(nxt)
                    if nxt_i is not None:
                        cur = nxt_i
                        path.append(f"s{cur}")
            refutations.append(
                {
                    "start": f"s{ref['start']}",
                    "end": f"s{ref['end']}",
                    "word": ref.get("word", []),
                    "path": path,
                }
            )
        cues_out.append(
            {
                "id": cid,
                "positive": pos_states,
                "meaning": mean_states,
                "bad": bad_states,
                "observable": bool(c_aud.get("observable", True)),
                "sound": not bad_states and not c_aud.get("meaning_not_semantic"),
                "refutations": refutations,
            }
        )

    # Linked Views
    views_out: list[dict[str, Any]] = []
    spec_views = {v["id"]: v for v in cand_spec.get("views", [])}
    for v_aud in audit_rec.get("coupling", {}).get("views", []):
        vid = v_aud["id"]
        v_spec = spec_views.get(vid)
        per_state: dict[str, dict[str, Any]] = {}
        bad_set = {f"s{b['state']}" if isinstance(b, dict) else f"s{b}" for b in v_aud.get("bad", [])}
        if v_spec is not None:
            for i, pt in enumerate(ambient_pts):
                proj_v = _eval_vec(v_spec["project"], pt)
                rep_pt = _eval_vec(cand_spec["repair"], pt)
                pi_of_R = _eval_vec(v_spec["project"], rep_pt)
                r_of_pi = _eval_v_vec(v_spec["repair"], proj_v)
                per_state[f"s{i}"] = {
                    "pi_x": "(" + ", ".join(_fmt_fraction(v) for v in proj_v) + ")",
                    "pi_Rx": "(" + ", ".join(_fmt_fraction(v) for v in pi_of_R) + ")",
                    "r_pi_x": "(" + ", ".join(_fmt_fraction(v) for v in r_of_pi) + ")",
                    "commutes": pi_of_R == r_of_pi,
                }
        first_cex = None
        if v_aud.get("first") and isinstance(v_aud["first"], dict):
            first_cex = f"s{v_aud['first']['state']}"
        elif bad_set:
            first_cex = sorted(bad_set)[0]
        views_out.append(
            {
                "id": vid,
                "commutes": v_aud.get("status") != "fail",
                "bad_states": sorted(bad_set),
                "first_cex": first_cex,
                "per_state": per_state,
            }
        )

    # Quantizer / grid collisions
    grid_collisions: list[list[str]] = []
    for mod in audit_rec.get("modalities", []):
        if mod.get("id") == "grid" and not mod.get("adequate", True):
            for a, b in mod.get("bad_pairs", []):
                grid_collisions.append([f"s{a}", f"s{b}"])

    part = audit_rec["laws"]["partition"]
    cond = audit_rec["conditioning"]
    ep = audit_rec["epistemic"]
    defects: list[str] = []
    for c in cues_out:
        if not c["sound"]:
            defects.append(f"Unwarranted cue '{c['id']}' ({len(c['bad'])} leaking state(s))")
    for v in views_out:
        if not v["commutes"]:
            defects.append(f"Non-commuting view '{v['id']}' ({len(v['bad_states'])} failing ambient state(s))")
    if grid_collisions:
        defects.append(f"Quantizer grid collision ({len(grid_collisions)} task-distinct colliding pair(s))")
    if part.get("U"):
        defects.append(f"Unsupported law(s): {part['U']}")

    return {
        "id": cand_spec["id"],
        "label": f"{label_prefix}{cand_spec['id']}",
        "grid": _rat_str(cand_spec.get("grid", "1")),
        "grid_num": _rat_float(cand_spec.get("grid", "1")),
        "viewport": [_rat_str(v) for v in cand_spec.get("viewport", ["-3", "3"])],
        "viewport_num": [_rat_float(v) for v in cand_spec.get("viewport", ["-3", "3"])],
        "states": states,
        "gestures": gestures,
        "cues": cues_out,
        "views": views_out,
        "grid_collisions": grid_collisions,
        "metrics": {
            "ambient_count": len(ambient_raw),
            "legal_count": len(legal_indices),
            "laws": part,
            "table_free": bool(audit_rec["laws"].get("table_free", True)),
            "epistemic": {k: len(ep["partitions"][k]) for k in ("E0", "E1", "E2", "E3")},
            "grid_margin": _rat_str(cond["grid_margin"]["value"]),
            "task_radius": _rat_str(cond["task_radius"]["value"]),
            "drag_clearance": _rat_str(cond["drag_clearance"]["value"]),
            "voronoi_margin": _rat_str(cond["voronoi_margin"]["value"]),
            "viewport_ok": bool(audit_rec["quality"].get("viewport_ok", True)),
        },
        "defects": defects,
    }


def _compile_finite_bundle(raw: dict[str, Any], audit_res: dict[str, Any], title: str | None) -> dict[str, Any]:
    schema = raw.get("schema", "")
    lowered = lower_dm_spec(raw) if schema in ("dm.candidate/1", "dm.bundle/1") else raw
    cand_specs = lowered["candidates"] if lowered.get("schema") == "q100.bundle/1" else [lowered]
    spec_by_id = {c["id"]: c for c in cand_specs}

    rep = audit_res["report"]
    candidates = [
        _compile_finite_candidate_from_q100(spec_by_id[a["id"]], a)
        for a in rep.get("audits", [])
        if a["id"] in spec_by_id
    ]
    comparisons = [
        {
            "left": cmp["left"],
            "right": cmp["right"],
            "verdict": cmp["verdict"],
            "left_advantages": cmp.get("left_advantages", []),
            "right_advantages": cmp.get("right_advantages", []),
            "incomparable": cmp.get("incomparable_coordinates", []),
        }
        for cmp in rep.get("comparisons", [])
    ]
    return {
        "mode": "finite_workbench",
        "title": title or raw.get("contract") or raw.get("id") or "Interactive Finite Diagram Workbench",
        "subtitle": "Certified state space, gesture graph, retraction arrows, linked view commutation & quantizer margins",
        "route": audit_res["route"],
        "verified": bool(audit_res["verified"]),
        "candidates": candidates,
        "comparisons": comparisons,
        "obstructions": [],
    }


def _compile_interactive_repair(raw: dict[str, Any], audit_res: dict[str, Any], title: str | None) -> dict[str, Any]:
    rep = audit_res["report"]
    schema = raw.get("schema", "")
    if schema != "q103.finite/1":
        # Generic certified repair summary card for PL / affine regimes
        return {
            "mode": "repair_summary",
            "title": title or raw.get("id") or "Certified Interactive Repair Workbench",
            "subtitle": f"Exact automated repair & Pareto frontier ({schema})",
            "route": audit_res["route"],
            "verified": bool(audit_res["verified"]),
            "report": {k: v for k, v in rep.items() if "sha256" not in k},
        }

    all_states: list[str] = raw["states"]
    legal_set = set(raw["legal"])
    task_map: dict[str, str] = raw["task"]
    points_map: dict[str, list[str]] = raw.get("points") or {}
    raw_cues = {c["id"]: c for c in raw.get("cues", [])}
    grid_str = _rat_str(raw["grid"])
    vp_str = [_rat_str(v) for v in raw["viewport"]]

    def _build_cand(cid: str, label: str, cand_data: dict[str, Any], aud_data: dict[str, Any], cmp_data: dict[str, Any] | None) -> dict[str, Any]:
        geom_map = cand_data.get("geometry") or {}
        rep_map = cand_data.get("repair") or {}
        obs_map = cand_data.get("observation") or {}

        # Position every state: legal states from candidate geometry, non-legal from points or repair target offset
        legal_pos: dict[str, list[float]] = {}
        for sid in all_states:
            if sid in geom_map:
                legal_pos[sid] = _project_to_2d([_rat_float(v) for v in geom_map[sid]])

        states: list[dict[str, Any]] = []
        for idx, sid in enumerate(all_states):
            is_legal = sid in legal_set
            if sid in legal_pos:
                pos = legal_pos[sid]
                gstr = [_rat_str(v) for v in geom_map[sid]]
            elif sid in points_map:
                pos = _project_to_2d([_rat_float(v) for v in points_map[sid]])
                gstr = [_rat_str(v) for v in points_map[sid]]
            else:
                tgt = rep_map.get(sid)
                base_p = legal_pos.get(tgt, [0.0, 0.0]) if tgt else [0.0, 0.0]
                pos = [base_p[0] + 0.22 * ((idx % 3) - 1), base_p[1] + 0.22]
                gstr = [f"{pos[0]:.2f}", f"{pos[1]:.2f}"]
            states.append(
                {
                    "id": sid,
                    "index": idx,
                    "label": sid,
                    "raw": gstr,
                    "legal": is_legal,
                    "geom_str": gstr,
                    "pos": pos,
                    "repair_target": rep_map.get(sid),
                    "task": str(task_map[sid]) if sid in task_map else None,
                    "observation": str(obs_map[sid]) if sid in obs_map else None,
                }
            )

        gestures: list[dict[str, Any]] = []
        for g in cand_data.get("gestures", []):
            edges = []
            for src, dst in (g.get("transition") or {}).items():
                if dst is not None:
                    edges.append({"from": src, "to": dst, "legal_target": dst in legal_set})
            gestures.append({"id": g["id"], "edges": edges})

        failures = aud_data.get("failures", [])
        cues_out: list[dict[str, Any]] = []
        for cue_id, pos_list in (cand_data.get("cue_tests") or {}).items():
            mean_list = list((raw_cues.get(cue_id) or {}).get("meaning") or [])
            bad_list = [f["state"] for f in failures if f.get("kind") == "cue_warrant" and f.get("id") == cue_id]
            cues_out.append(
                {
                    "id": cue_id,
                    "positive": list(pos_list),
                    "meaning": mean_list,
                    "bad": bad_list,
                    "observable": not any(f.get("kind") == "cue_observable" and f.get("id") == cue_id for f in failures),
                    "sound": not bad_list and not any(
                        f.get("kind") in ("cue_task_pure", "cue_mode", "cue_required", "cue_observable") and f.get("id") == cue_id
                        for f in failures
                    ),
                    "refutations": [],
                }
            )

        views_out: list[dict[str, Any]] = []
        for vw in cand_data.get("views", []):
            vid = vw["id"]
            proj = vw.get("projection") or {}
            vrep = vw.get("repair") or {}
            per_state: dict[str, dict[str, Any]] = {}
            bad_states: list[str] = []
            for sid in all_states:
                px = proj.get(sid)
                rs = rep_map.get(sid)
                pi_Rx = proj.get(rs) if rs is not None else None
                r_pi_x = vrep.get(px) if px is not None else None
                ok = pi_Rx is not None and r_pi_x is not None and pi_Rx == r_pi_x
                if not ok:
                    bad_states.append(sid)
                per_state[sid] = {
                    "pi_x": str(px),
                    "pi_Rx": str(pi_Rx),
                    "r_pi_x": str(r_pi_x),
                    "commutes": ok,
                }
            views_out.append(
                {
                    "id": vid,
                    "commutes": len(bad_states) == 0,
                    "bad_states": bad_states,
                    "first_cex": bad_states[0] if bad_states else None,
                    "per_state": per_state,
                }
            )

        grid_collisions = [
            list(f["pair"]) for f in failures if f.get("kind") == "grid_collision" and isinstance(f.get("pair"), list)
        ]

        q = aud_data.get("quality", {})
        defects: list[str] = []
        for c in cues_out:
            if not c["sound"]:
                defects.append(f"Cue '{c['id']}' defect ({len(c['bad'])} unwarranted state(s))")
        for v in views_out:
            if not v["commutes"]:
                defects.append(f"Non-commuting view '{v['id']}' ({len(v['bad_states'])} failing state(s))")
        if grid_collisions:
            defects.append(f"Quantizer grid collision ({len(grid_collisions)} pair(s))")
        for f in failures:
            if f.get("kind") not in ("cue_warrant", "cue_task_pure", "cue_task", "view_commutation", "grid_collision"):
                defects.append(f"{f.get('kind')}: {f}")

        return {
            "id": cid,
            "label": label,
            "grid": grid_str,
            "grid_num": _rat_float(grid_str),
            "viewport": vp_str,
            "viewport_num": [_rat_float(v) for v in vp_str],
            "states": states,
            "gestures": gestures,
            "cues": cues_out,
            "views": views_out,
            "grid_collisions": grid_collisions,
            "metrics": {
                "ambient_count": len(all_states),
                "legal_count": len(legal_set),
                "laws": {
                    "A": q.get("laws_A", []),
                    "L": [x for x in q.get("laws_AL", []) if x not in set(q.get("laws_A", []))],
                    "E": [x for x in q.get("laws_ALE", []) if x not in set(q.get("laws_AL", []))],
                    "U": [],
                },
                "table_free": True,
                "epistemic": {k: len(q.get(k, [])) for k in ("E0", "E1", "E2", "E3")},
                "grid_margin": _rat_str(q.get("grid_margin", "0")),
                "task_radius": _rat_str(q.get("task_radius", "0")),
                "drag_clearance": "—",
                "voronoi_margin": _rat_str(q.get("voronoi_margin")) if q.get("voronoi_margin") is not None else "—",
                "viewport_ok": bool(q.get("viewport_ok", True)),
            },
            "defects": defects,
            "repair_relation": cmp_data.get("relation") if isinstance(cmp_data, dict) else None,
        }

    candidates: list[dict[str, Any]] = []
    comparisons: list[dict[str, Any]] = []
    if rep.get("baseline"):
        b = rep["baseline"]
        candidates.append(_build_cand("baseline", "Baseline (Before Repair)", b["candidate"], b["audit"], None))
    for i, row in enumerate(rep.get("frontier", [])[:6], start=1):
        rel = (row.get("comparison") or {}).get("relation")
        tag = f"Pareto Repair #{i}" + (f" ({rel})" if rel else "")
        cid = f"repair_{i}"
        candidates.append(_build_cand(cid, tag, row["candidate"], row["audit"], row.get("comparison")))
        if rep.get("baseline") and isinstance(row.get("comparison"), dict):
            coords = row["comparison"].get("coordinates") or {}
            gained = [k for k, v in coords.items() if v == "better"]
            lost = [k for k, v in coords.items() if v == "worse"]
            comparisons.append(
                {
                    "left": "baseline",
                    "right": cid,
                    "verdict": f"right_{rel}" if rel == "dominates" else str(rel),
                    "left_advantages": lost,
                    "right_advantages": gained,
                    "incomparable": [k for k, v in coords.items() if v == "incomparable"],
                }
            )

    return {
        "mode": "finite_workbench",
        "title": title or f"Certified Interactive Repair: {raw.get('id', 'spec')}",
        "subtitle": f"Status: {rep.get('status')} | {rep.get('counts', {}).get('frontier', 0)} Pareto-optimal repair(s) synthesized from {rep.get('counts', {}).get('generated', 0)} trials",
        "route": audit_res["route"],
        "verified": bool(audit_res["verified"]),
        "candidates": candidates,
        "comparisons": comparisons,
        "obstructions": rep.get("obstructions", []),
    }


# ---------------------------------------------------------------------------
# Payload Compiler 2: Continuous Semialgebraic (`continuous_workbench`)
# ---------------------------------------------------------------------------

def _compile_continuous_semialgebraic(raw: dict[str, Any], audit_res: dict[str, Any], title: str | None) -> dict[str, Any]:
    lowered = lower_dm_continuous(raw) if raw.get("schema") == "dm.continuous/1" else raw
    rep = audit_res["report"]["result"]
    audits_by_id = {a["id"]: a for a in rep.get("audits", [])}

    # Lowered continuous candidates live under `candidates` (or `audits`)
    raw_cands = lowered.get("candidates") or lowered.get("audits") or []
    candidates: list[dict[str, Any]] = []
    for c_spec in raw_cands:
        cid = c_spec["id"]
        c_aud = audits_by_id.get(cid, {})
        var_names = c_spec.get("variables", ["u", "w"])
        # Extract bounding box from ambient constraints (if simple inequalities) or default [-2, 2]
        def _infer_bounds(formula: dict[str, Any], nvars: int) -> list[list[float]]:
            lo = [-2.0] * nvars
            hi = [2.0] * nvars
            has_lo = [False] * nvars
            has_hi = [False] * nvars
            atoms: list[dict[str, Any]] = []
            def _walk(node: Any) -> None:
                if not isinstance(node, dict):
                    return
                op = node.get("op")
                if op == "and":
                    for a in node.get("args", []):
                        _walk(a)
                elif op in (">=", ">", "<=", "<"):
                    atoms.append(node)
            _walk(formula)
            for at in atoms:
                poly = at.get("poly", [])
                # Check univariate linear: c0 + c1*x_k >= 0 or <= 0
                lin_idx = None
                c0 = 0.0
                c1 = 0.0
                ok = True
                for term in poly:
                    coeff = _rat_float(term[0])
                    exps = term[1:]
                    deg = sum(exps)
                    if deg == 0:
                        c0 += coeff
                    elif deg == 1:
                        idx = exps.index(1)
                        if lin_idx is not None and lin_idx != idx:
                            ok = False
                            break
                        lin_idx = idx
                        c1 += coeff
                    else:
                        ok = False
                        break
                if ok and lin_idx is not None and abs(c1) > 1e-12:
                    # poly >= 0  <=>  c1*x >= -c0
                    op = at["op"]
                    sign = 1.0 if op in (">=", ">") else -1.0
                    eff_c1 = sign * c1
                    eff_rhs = -sign * c0
                    bound = eff_rhs / eff_c1
                    if eff_c1 > 0:
                        lo[lin_idx] = max(lo[lin_idx], bound) if has_lo[lin_idx] else bound
                        has_lo[lin_idx] = True
                    else:
                        hi[lin_idx] = min(hi[lin_idx], bound) if has_hi[lin_idx] else bound
                        has_hi[lin_idx] = True
            return [[lo[i], hi[i]] for i in range(nvars)]

        amb_bounds = _infer_bounds(c_spec.get("ambient", {}), len(var_names))
        leg_bounds = _infer_bounds(c_spec.get("legal", {}), len(var_names))

        # Collect certified witnesses for one-click jump buttons
        witnesses: list[dict[str, Any]] = []
        cues_out: list[dict[str, Any]] = []
        aud_cues = {c["id"]: c for c in c_aud.get("cues", [])}
        for c_def in c_spec.get("cues", []):
            ca = aud_cues.get(c_def["id"], {})
            w = ca.get("warrant") or {}
            cex = (w.get("counterexample") or {}).get("sample")
            if cex is not None and not w.get("holds", True):
                witnesses.append(
                    {
                        "label": f"Cue '{c_def['id']}' refutation witness",
                        "kind": "cue",
                        "point": [_rat_float(x) for x in cex],
                        "exact": [_rat_str(x) for x in cex],
                    }
                )
            cues_out.append(
                {
                    "id": c_def["id"],
                    "predicate": c_def["predicate"],
                    "meaning": c_def["meaning"],
                    "warranted": bool(w.get("holds", True)),
                    "universal": bool((ca.get("universal_on_legal") or {}).get("holds", False)),
                    "reachability": ca.get("reachability_status"),
                    "counterexample": [_rat_str(x) for x in cex] if cex else None,
                }
            )

        views_out: list[dict[str, Any]] = []
        aud_views = {v["id"]: v for v in c_aud.get("views", [])}
        for v_def in c_spec.get("views", []):
            va = aud_views.get(v_def["id"], {})
            wt = va.get("witness") or {}
            cex_pt = wt.get("state") or ((va.get("proof") or {}).get("counterexample") or {}).get("sample")
            if cex_pt is not None and va.get("commutes") is False:
                witnesses.append(
                    {
                        "label": f"View '{v_def['id']}' commutation failure",
                        "kind": "view",
                        "point": [_rat_float(x) for x in cex_pt],
                        "exact": [_rat_str(x) for x in cex_pt],
                    }
                )
            views_out.append(
                {
                    "id": v_def["id"],
                    "coordinates": v_def.get("coordinates") if v_def.get("coordinates") is not None else v_def.get("projection", []),
                    "repair": v_def.get("repair"),
                    "commutes": va.get("commutes") is not False,
                    "status": va.get("status"),
                    "witness": {
                        "state": [_rat_str(x) for x in cex_pt] if cex_pt else None,
                        "left": wt.get("left"),
                        "right": wt.get("right"),
                    } if va.get("commutes") is False else None,
                }
            )

        defects: list[str] = []
        for c in cues_out:
            if not c["warranted"]:
                defects.append(f"Unwarranted continuous cue '{c['id']}' (witness {c['counterexample']})")
        for v in views_out:
            if not v["commutes"]:
                defects.append(f"Non-commuting continuous view '{v['id']}' (witness {v['witness']['state'] if v['witness'] else '?'})")

        candidates.append(
            {
                "id": cid,
                "variables": var_names,
                "ambient": c_spec.get("ambient"),
                "legal": c_spec.get("legal"),
                "ambient_bounds": amb_bounds,
                "legal_bounds": leg_bounds,
                "repair": c_spec.get("repair"),
                "cues": cues_out,
                "views": views_out,
                "margins": [
                    {
                        "id": m["id"],
                        "lower_bound": _rat_str(m.get("lower_bound")),
                        "quantization_safe": bool(m.get("quantization_safe")),
                        "safe_radius_sq": _rat_str(m.get("safe_radius_squared_lower_bound")),
                    }
                    for m in c_aud.get("margins", [])
                ],
                "witnesses": witnesses,
                "defects": defects,
            }
        )

    comparisons = [
        {
            "left": cmp["left"],
            "right": cmp["right"],
            "verdict": cmp["verdict"],
            "left_advantages": cmp.get("left_advantages", []),
            "right_advantages": cmp.get("right_advantages", []),
        }
        for cmp in rep.get("comparisons", [])
    ]

    return {
        "mode": "continuous_workbench",
        "title": title or raw.get("contract") or "Continuous Semialgebraic Interactive Workbench",
        "subtitle": "Live continuous dragging, exact polynomial retraction vectors, cue contours & CAD counterexample witnesses",
        "route": audit_res["route"],
        "verified": bool(audit_res["verified"]),
        "candidates": candidates,
        "comparisons": comparisons,
    }


# ---------------------------------------------------------------------------
# Payload Compiler 3: Multi-Step Visual Proof DAG (`proof_dag_workbench`)
# ---------------------------------------------------------------------------

def _compile_multistep_proof(raw: dict[str, Any], audit_res: dict[str, Any], title: str | None) -> dict[str, Any]:
    rep = audit_res["report"]
    proof = rep.get("proof") or {}
    dag = proof.get("dag") or {"nodes": [], "outputs": {}}
    pol_sup = rep.get("policy_supports") or {}
    claim_sup = rep.get("claim_supports") or {}

    return {
        "mode": "proof_dag_workbench",
        "title": title or raw.get("label") or "Interactive Multi-Step Visual Proof Workbench",
        "subtitle": f"Premise-driven planar DAG synthesis | Status: {rep.get('status')} | Depth: {proof.get('depth', '—')}",
        "route": audit_res["route"],
        "verified": bool(audit_res["verified"]),
        "status": rep.get("status"),
        "depth": proof.get("depth"),
        "parameters": raw.get("parameters", []),
        "metric": raw.get("metric", [1, 0, 1]),
        "premises": raw.get("premises", {}),
        "policy": raw.get("policy", {}),
        "claim": raw.get("claim", {}),
        "dag": dag,
        "minimal_policy_supports": pol_sup.get("minimal", []),
        "claim_supports_count": len(claim_sup.get("table", [])),
        "search": rep.get("search", {}),
        "counterexample": rep.get("counterexample"),
    }


# ---------------------------------------------------------------------------
# Payload Compiler 4: Algebraic Carrier Discovery (`algebraic_carrier_workbench`)
# ---------------------------------------------------------------------------

def _compile_algebraic_carrier(raw: dict[str, Any], audit_res: dict[str, Any], title: str | None) -> dict[str, Any]:
    rep = audit_res["report"]
    fams = rep.get("families") or {}
    frontier_ids = rep.get("frontier") or []
    all_candidates: list[dict[str, Any]] = []
    obstructions: list[dict[str, Any]] = []
    for fam_key, fdata in fams.items():
        for idx, cand in enumerate(fdata.get("candidates") or []):
            fid = f"{fam_key}:{idx}"
            all_candidates.append(
                {
                    "id": fid,
                    "family_bucket": fam_key,
                    "on_frontier": fid in frontier_ids,
                    "family": cand.get("family"),
                    "dimension": cand.get("dimension"),
                    "domain": cand.get("domain"),
                    "coordinates": cand.get("coordinates"),
                    "operations": cand.get("operations"),
                    "relations": cand.get("relations"),
                    "cost": cand.get("cost"),
                    "absorbed_count": len(cand.get("absorbed") or []),
                    "proof_kind": (cand.get("proof") or {}).get("kind"),
                    "structural_cost": cand.get("structural_cost"),
                }
            )
        for obs in fdata.get("obstructions") or []:
            obstructions.append({"family": fam_key, **obs})

    # Put frontier candidates first
    all_candidates.sort(key=lambda c: (0 if c["on_frontier"] else 1, c["cost"] or [999, 999], c["id"]))

    # Extract compact operation/relation tables for live interactive verification
    elements = raw.get("elements", [])
    n = len(elements)
    ops_compact = [
        {"symbol": op["symbol"], "arity": op["arity"], "table": op["table"]}
        for op in raw.get("operations", [])
    ]
    rels_compact = []
    for rel in raw.get("relations", []):
        # For ternary projective relations, also precompute lines if projective summary exists
        rels_compact.append({"symbol": rel["symbol"], "arity": rel["arity"], "table": rel["table"] if len(rel["table"]) <= 4096 else []})

    proj_lines = None
    proj_summary = (fams.get("projective") or {}).get("summary") or {}
    if proj_summary.get("lines"):
        proj_lines = proj_summary["lines"]

    struct = rep.get("structure") or {}
    return {
        "mode": "algebraic_carrier_workbench",
        "title": title or f"Discovered Algebraic Carrier Explorer (|A| = {n})",
        "subtitle": f"{len(frontier_ids)} Pareto-optimal carrier(s) | {len(struct.get('factors') or [])} SI factor(s) | {len(obstructions)} certified obstruction(s)",
        "route": audit_res["route"],
        "verified": bool(audit_res["verified"]),
        "elements": elements,
        "operations": ops_compact,
        "relations": rels_compact,
        "projective_lines": proj_lines,
        "structure": {
            "n": struct.get("n", n),
            "principal_congruence_count": struct.get("principal_congruence_count"),
            "factors": [
                {
                    "quotient_size": f.get("quotient_size"),
                    "avoid_pair": f.get("avoid_pair"),
                    "monolith_pair": f.get("monolith_pair"),
                }
                for f in (struct.get("factors") or [])
            ],
            "relational_lifting": struct.get("relational_lifting", []),
        },
        "candidates": all_candidates,
        "obstructions": obstructions,
    }


# ---------------------------------------------------------------------------
# Self-Contained Offline HTML/CSS/SVG/JS Workbench Generator
# ---------------------------------------------------------------------------

_CSS = """
:root {
  --bg: #f6f4ee;
  --panel: #ffffff;
  --ink: #161922;
  --muted: #5a6170;
  --border: #dcd8cc;
  --accent: #1d4ed8;
  --accent-soft: #dbeafe;
  --ok: #047857;
  --ok-soft: #d1fae5;
  --bad: #b91c1c;
  --bad-soft: #fee2e2;
  --warn: #b45309;
  --warn-soft: #fef3c7;
  --mono: ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
  --sans: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  --serif: Georgia, "Times New Roman", serif;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: var(--sans);
  background: var(--bg);
  color: var(--ink);
  line-height: 1.45;
}
header {
  background: var(--panel);
  border-bottom: 1px solid var(--border);
  padding: 14px 22px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
header h1 {
  margin: 0;
  font-family: var(--serif);
  font-size: 1.25rem;
  font-weight: 700;
  letter-spacing: -0.01em;
}
header .sub {
  margin: 2px 0 0 0;
  color: var(--muted);
  font-size: 0.86rem;
}
.badges { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.badge {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 4px 10px; border-radius: 999px; font-size: 0.78rem; font-weight: 600;
  border: 1px solid transparent;
}
.badge.ok { background: var(--ok-soft); color: var(--ok); border-color: #a7f3d0; }
.badge.bad { background: var(--bad-soft); color: var(--bad); border-color: #fecaca; }
.badge.info { background: var(--accent-soft); color: var(--accent); border-color: #bfdbfe; }
.badge.warn { background: var(--warn-soft); color: var(--warn); border-color: #fde68a; }

.toolbar {
  padding: 10px 22px;
  background: #efece3;
  border-bottom: 1px solid var(--border);
  display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
}
.btn {
  appearance: none;
  border: 1px solid var(--border);
  background: var(--panel);
  color: var(--ink);
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 0.84rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.12s ease;
}
.btn:hover { border-color: var(--accent); color: var(--accent); }
.btn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.btn.danger { border-color: #fca5a5; color: var(--bad); background: #fff5f5; }
.btn.danger:hover { background: var(--bad); color: #fff; }
.btn.small { padding: 4px 9px; font-size: 0.78rem; }

.workspace {
  display: grid;
  grid-template-columns: minmax(420px, 1.45fr) minmax(320px, 1fr);
  gap: 16px;
  padding: 16px 22px 26px;
  max-width: 1460px;
  margin: 0 auto;
}
@media (max-width: 960px) {
  .workspace { grid-template-columns: 1fr; }
}
.card {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.card-head {
  padding: 10px 14px;
  border-bottom: 1px solid var(--border);
  display: flex; justify-content: space-between; align-items: center; gap: 8px;
  background: #fbfaf6;
}
.card-head h2 {
  margin: 0; font-size: 0.92rem; font-weight: 600;
}
.card-body { padding: 12px 14px; }
.svg-wrap {
  width: 100%;
  background: #fffefb;
  position: relative;
  user-select: none;
}
svg.stage {
  width: 100%;
  height: auto;
  display: block;
}
.stack { display: flex; flex-direction: column; gap: 14px; }
.kv {
  display: grid; grid-template-columns: auto 1fr; gap: 6px 12px;
  font-size: 0.83rem;
}
.kv .k { color: var(--muted); font-weight: 500; }
.kv .v { font-family: var(--mono); word-break: break-word; }
.defect-list { margin: 6px 0 0; padding-left: 18px; font-size: 0.83rem; color: var(--bad); }
.ok-note { color: var(--ok); font-size: 0.84rem; font-weight: 600; }
.pill-row { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
.pill {
  font-family: var(--mono); font-size: 0.76rem;
  padding: 3px 8px; border-radius: 5px;
  background: #f1efe8; border: 1px solid var(--border);
}
.slider-row {
  display: flex; align-items: center; gap: 10px; font-size: 0.84rem;
}
.slider-row input[type=range] { flex: 1; }
.mono { font-family: var(--mono); }
.muted { color: var(--muted); font-size: 0.82rem; }
.table-mini { width: 100%; border-collapse: collapse; font-size: 0.8rem; }
.table-mini th, .table-mini td {
  border-bottom: 1px solid #ece8dc; padding: 5px 6px; text-align: left;
}
.table-mini th { color: var(--muted); font-weight: 600; }
"""


_JS = r"""
(function () {
  "use strict";
  const DATA = JSON.parse(document.getElementById("dm-payload").textContent);

  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (k === "class") node.className = v;
        else if (k === "text") node.textContent = v;
        else if (k.startsWith("on") && typeof v === "function") node.addEventListener(k.slice(2), v);
        else node.setAttribute(k, String(v));
      }
    }
    if (children) {
      for (const c of children) {
        if (c == null) continue;
        node.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
      }
    }
    return node;
  }

  function svgEl(tag, attrs, children) {
    const ns = "http://www.w3.org/2000/svg";
    const node = document.createElementNS(ns, tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        if (k === "text") node.textContent = v;
        else if (k.startsWith("on") && typeof v === "function") node.addEventListener(k.slice(2), v);
        else node.setAttribute(k, String(v));
      }
    }
    if (children) {
      for (const c of children) {
        if (c == null) continue;
        node.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
      }
    }
    return node;
  }

  function parseRat(v) {
    if (typeof v === "number") return v;
    if (Array.isArray(v) && v.length === 2) return v[0] / v[1];
    if (typeof v === "string") {
      const s = v.trim();
      if (s.includes("/")) {
        const [a, b] = s.split("/").map(Number);
        return a / b;
      }
      return Number(s);
    }
    return 0;
  }

  function fmtNum(x) {
    if (!Number.isFinite(x)) return "undef";
    const r = Math.round(x * 1000) / 1000;
    return Object.is(r, -0) ? "0" : String(r);
  }

  // =========================================================================
  // MODE 1: FINITE CANDIDATE & AUTOMATED REPAIR WORKBENCH
  // =========================================================================
  function mountFiniteWorkbench(root, toolbar) {
    let candIdx = 0;
    let selectedStateId = null;
    let showGrid = true;
    let showGestures = true;
    let showRepairs = true;
    let activeCueIdx = 0;

    function getCand() { return DATA.candidates[candIdx]; }

    function ensureSelected() {
      const c = getCand();
      if (!selectedStateId || !c.states.some(s => s.id === selectedStateId)) {
        const firstLegal = c.states.find(s => s.legal) || c.states[0];
        selectedStateId = firstLegal ? firstLegal.id : null;
      }
    }

    function render() {
      ensureSelected();
      const c = getCand();
      toolbar.innerHTML = "";
      root.innerHTML = "";

      // Candidate switcher buttons
      DATA.candidates.forEach((cand, idx) => {
        const hasDef = cand.defects && cand.defects.length > 0;
        const b = el("button", {
          class: "btn" + (idx === candIdx ? " active" : ""),
          text: cand.label + (hasDef ? ` (${cand.defects.length} defect)` : " (sound)"),
          onclick: () => { candIdx = idx; activeCueIdx = 0; render(); },
        });
        toolbar.appendChild(b);
      });

      // Toggles
      const makeToggle = (label, val, setter) => el("button", {
        class: "btn small" + (val ? " active" : ""),
        text: label,
        onclick: () => { setter(!val); render(); },
      });
      toolbar.appendChild(el("span", { style: "width:10px" }));
      toolbar.appendChild(makeToggle("Quantizer Grid", showGrid, v => showGrid = v));
      toolbar.appendChild(makeToggle("Gestures", showGestures, v => showGestures = v));
      toolbar.appendChild(makeToggle("Repair Arrows", showRepairs, v => showRepairs = v));

      // Jump-to-counterexample buttons
      const firstFailView = (c.views || []).find(v => !v.commutes && v.first_cex);
      if (firstFailView) {
        toolbar.appendChild(el("button", {
          class: "btn small danger",
          text: `Jump to '${firstFailView.id}' Commutation CEX`,
          onclick: () => { selectedStateId = firstFailView.first_cex; render(); },
        }));
      }
      const badCue = (c.cues || []).find(q => !q.sound && q.bad.length > 0);
      if (badCue) {
        toolbar.appendChild(el("button", {
          class: "btn small danger",
          text: `Jump to '${badCue.id}' Cue Leak`,
          onclick: () => { selectedStateId = badCue.bad[0]; render(); },
        }));
      }

      // Compute SVG bounds
      const W = 620, H = 460, PAD = 54;
      const xs = c.states.map(s => s.pos[0]);
      const ys = c.states.map(s => s.pos[1]);
      const vp = c.viewport_num || [-3, 3];
      const xmin = Math.min(...xs, vp[0]) - 0.5;
      const xmax = Math.max(...xs, vp[1]) + 0.5;
      const ymin = Math.min(...ys, vp[0]) - 0.5;
      const ymax = Math.max(...ys, vp[1]) + 0.5;
      const span = Math.max(xmax - xmin, ymax - ymin, 1e-6);
      const cx = (xmin + xmax) / 2, cy = (ymin + ymax) / 2;
      const scale = Math.min(W - 2 * PAD, H - 2 * PAD) / span;
      const sx = x => W / 2 + (x - cx) * scale;
      const sy = y => H / 2 - (y - cy) * scale;

      const svg = svgEl("svg", { class: "stage", viewBox: `0 0 ${W} ${H}` });
      const defs = svgEl("defs", {}, [
        svgEl("marker", { id: "arr-gest", viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 6, markerHeight: 6, orient: "auto-start-reverse" }, [
          svgEl("path", { d: "M 0 1 L 10 5 L 0 9 z", fill: "#64748b" }),
        ]),
        svgEl("marker", { id: "arr-rep", viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 6, markerHeight: 6, orient: "auto-start-reverse" }, [
          svgEl("path", { d: "M 0 1 L 10 5 L 0 9 z", fill: "#047857" }),
        ]),
        svgEl("marker", { id: "arr-ref", viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" }, [
          svgEl("path", { d: "M 0 1 L 10 5 L 0 9 z", fill: "#b91c1c" }),
        ]),
      ]);
      svg.appendChild(defs);

      // Viewport box
      svg.appendChild(svgEl("rect", {
        x: sx(vp[0]), y: sy(vp[1]),
        width: (vp[1] - vp[0]) * scale,
        height: (vp[1] - vp[0]) * scale,
        fill: "#faf8f2", stroke: "#cbd5e1", "stroke-dasharray": "5 4", "stroke-width": 1.2,
      }));

      // Quantizer grid cells
      if (showGrid && c.grid_num > 0) {
        const h = c.grid_num;
        const kMin = Math.floor(vp[0] / h) - 1;
        const kMax = Math.ceil(vp[1] / h) + 1;
        for (let k = kMin; k <= kMax; k++) {
          const v = (k + 0.5) * h;
          if (v >= vp[0] - h && v <= vp[1] + h) {
            svg.appendChild(svgEl("line", { x1: sx(v), y1: sy(vp[0]), x2: sx(v), y2: sy(vp[1]), stroke: "#e2e8f0", "stroke-width": 1 }));
            svg.appendChild(svgEl("line", { x1: sx(vp[0]), y1: sy(v), x2: sx(vp[1]), y2: sy(v), stroke: "#e2e8f0", "stroke-width": 1 }));
          }
        }
      }

      // Axes
      svg.appendChild(svgEl("line", { x1: sx(vp[0]), y1: sy(0), x2: sx(vp[1]), y2: sy(0), stroke: "#94a3b8", "stroke-width": 1 }));
      svg.appendChild(svgEl("line", { x1: sx(0), y1: sy(vp[0]), x2: sx(0), y2: sy(vp[1]), stroke: "#94a3b8", "stroke-width": 1 }));

      const stateById = new Map(c.states.map(s => [s.id, s]));

      // Gesture edges
      if (showGestures) {
        for (const g of c.gestures || []) {
          for (const e of g.edges) {
            const a = stateById.get(e.from), b = stateById.get(e.to);
            if (!a || !b || a.id === b.id) continue;
            const dx = sx(b.pos[0]) - sx(a.pos[0]);
            const dy = sy(b.pos[1]) - sy(a.pos[1]);
            const dist = Math.hypot(dx, dy) || 1;
            const off = 14;
            svg.appendChild(svgEl("line", {
              x1: sx(a.pos[0]) + (dx / dist) * off,
              y1: sy(a.pos[1]) + (dy / dist) * off,
              x2: sx(b.pos[0]) - (dx / dist) * off,
              y2: sy(b.pos[1]) - (dy / dist) * off,
              stroke: a.id === selectedStateId ? "#1d4ed8" : "#cbd5e1",
              "stroke-width": a.id === selectedStateId ? 2 : 1.2,
              "marker-end": "url(#arr-gest)",
            }));
          }
        }
      }

      // Repair arrows
      if (showRepairs) {
        for (const s of c.states) {
          if (!s.repair_target || s.repair_target === s.id) continue;
          const t = stateById.get(s.repair_target);
          if (!t) continue;
          const isSel = s.id === selectedStateId;
          svg.appendChild(svgEl("line", {
            x1: sx(s.pos[0]), y1: sy(s.pos[1]),
            x2: sx(t.pos[0]), y2: sy(t.pos[1]),
            stroke: isSel ? "#047857" : "rgba(4,120,87,0.32)",
            "stroke-width": isSel ? 2.6 : 1.3,
            "stroke-dasharray": "4 3",
            "marker-end": "url(#arr-rep)",
          }));
        }
      }

      // Active cue refutation path
      const cue = (c.cues || [])[activeCueIdx] || null;
      const cuePos = new Set(cue ? cue.positive : []);
      const cueBad = new Set(cue ? cue.bad : []);
      if (cue && cue.refutations && cue.refutations.length > 0) {
        const pathIds = cue.refutations[0].path || [];
        for (let i = 0; i + 1 < pathIds.length; i++) {
          const a = stateById.get(pathIds[i]), b = stateById.get(pathIds[i + 1]);
          if (!a || !b) continue;
          svg.appendChild(svgEl("line", {
            x1: sx(a.pos[0]), y1: sy(a.pos[1]),
            x2: sx(b.pos[0]), y2: sy(b.pos[1]),
            stroke: "#b91c1c", "stroke-width": 3, "marker-end": "url(#arr-ref)",
          }));
        }
      }

      // Grid collision links
      for (const [idA, idB] of c.grid_collisions || []) {
        const a = stateById.get(idA), b = stateById.get(idB);
        if (!a || !b) continue;
        svg.appendChild(svgEl("line", {
          x1: sx(a.pos[0]), y1: sy(a.pos[1]), x2: sx(b.pos[0]), y2: sy(b.pos[1]),
          stroke: "#dc2626", "stroke-width": 2.2, "stroke-dasharray": "2 3",
        }));
      }

      // States (group overlapping positions slightly so every ambient state is clickable)
      const bucketCount = new Map();
      for (const s of c.states) {
        const key = `${Math.round(s.pos[0] * 100)},${Math.round(s.pos[1] * 100)}`;
        const idxInBucket = bucketCount.get(key) || 0;
        bucketCount.set(key, idxInBucket + 1);
        const angle = idxInBucket * 2.1;
        const rad = idxInBucket === 0 ? 0 : 14;
        const px = sx(s.pos[0]) + Math.cos(angle) * rad;
        const py = sy(s.pos[1]) + Math.sin(angle) * rad;
        const isSel = s.id === selectedStateId;
        const isBad = cueBad.has(s.id);
        const isCue = cuePos.has(s.id);

        const g = svgEl("g", { style: "cursor:pointer", onclick: () => { selectedStateId = s.id; render(); } });
        if (isCue) {
          g.appendChild(svgEl("circle", {
            cx: px, cy: py, r: 15,
            fill: isBad ? "rgba(185,28,28,0.18)" : "rgba(29,78,216,0.16)",
            stroke: isBad ? "#b91c1c" : "#1d4ed8", "stroke-width": isBad ? 2 : 1.5,
          }));
        }
        g.appendChild(svgEl("circle", {
          cx: px, cy: py, r: s.legal ? 8.5 : 6,
          fill: isBad ? "#dc2626" : (s.legal ? (s.task === "(1)" || s.task === "in" ? "#1d4ed8" : "#475569") : "#fff"),
          stroke: isSel ? "#b45309" : (s.legal ? "#0f172a" : "#94a3b8"),
          "stroke-width": isSel ? 3.2 : 1.6,
        }));
        g.appendChild(svgEl("text", {
          x: px + 11, y: py - 8,
          "font-size": 10.5, "font-family": "ui-monospace, monospace",
          fill: isSel ? "#b45309" : "#334155", "font-weight": isSel ? "700" : "500",
          text: s.id,
        }));
        svg.appendChild(g);
      }

      // Left column: Canvas + Gesture Buttons
      const leftCol = el("div", { class: "stack" });
      const canvasCard = el("div", { class: "card" }, [
        el("div", { class: "card-head" }, [
          el("h2", { text: `State & Geometry Stage — ${c.label}` }),
          el("span", { class: "muted mono", text: `grid h=${c.grid}, viewport=[${c.viewport.join(", ")}]` }),
        ]),
        el("div", { class: "svg-wrap" }, [svg]),
      ]);
      leftCol.appendChild(canvasCard);

      // Selected state interactive gesture step bar
      const sel = stateById.get(selectedStateId);
      if (sel) {
        const outEdges = [];
        for (const g of c.gestures || []) {
          for (const e of g.edges) {
            if (e.from === sel.id && e.to) outEdges.push({ gesture: g.id, to: e.to });
          }
        }
        const gestRow = el("div", { class: "pill-row" },
          outEdges.length
            ? outEdges.map(oe => el("button", {
                class: "btn small",
                text: `${oe.gesture} → ${oe.to}`,
                onclick: () => { selectedStateId = oe.to; render(); },
              }))
            : [el("span", { class: "muted", text: sel.legal ? "No outgoing gestures from this state." : "Ambient (illegal) state — click repair target to snap into C." })]
        );
        if (!sel.legal && sel.repair_target) {
          gestRow.appendChild(el("button", {
            class: "btn small active",
            text: `Apply Repair R(${sel.id}) → ${sel.repair_target}`,
            onclick: () => { selectedStateId = sel.repair_target; render(); },
          }));
        }
        leftCol.appendChild(el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [
            el("h2", { text: `Selected State: ${sel.id} ${sel.label}` }),
            el("span", { class: "badge " + (sel.legal ? "ok" : "warn"), text: sel.legal ? "Legal (∈ C)" : "Ambient (M \\ C)" }),
          ]),
          el("div", { class: "card-body" }, [
            el("div", { class: "kv" }, [
              el("div", { class: "k", text: "Geometry g(x)" }), el("div", { class: "v", text: "(" + sel.geom_str.join(", ") + ")" }),
              el("div", { class: "k", text: "Repair R(x)" }), el("div", { class: "v", text: sel.repair_target || "null" }),
              el("div", { class: "k", text: "Task T(x)" }), el("div", { class: "v", text: sel.task ?? "—" }),
              el("div", { class: "k", text: "Observation O(x)" }), el("div", { class: "v", text: sel.observation ?? "—" }),
            ]),
            gestRow,
          ]),
        ]));
      }

      // Right column: Synchronized Linked Views, Defects, Conditioning & Pareto Comparisons
      const rightCol = el("div", { class: "stack" });

      // Synchronized Linked View Pane
      if (c.views && c.views.length > 0 && sel) {
        const viewBody = el("div", { class: "card-body" });
        for (const vw of c.views) {
          const rec = vw.per_state[sel.id];
          const ok = rec ? rec.commutes : true;
          viewBody.appendChild(el("div", { style: "margin-bottom:10px;padding:8px 10px;border-radius:8px;border:1px solid " + (ok ? "#a7f3d0" : "#fecaca") + ";background:" + (ok ? "#ecfdf5" : "#fef2f2") }, [
            el("div", { style: "display:flex;justify-content:space-between;align-items:center;margin-bottom:4px" }, [
              el("strong", { text: `View '${vw.id}'` }),
              el("span", { class: "badge " + (ok ? "ok" : "bad"), text: ok ? "π(R(x)) = r(π(x))" : "COMMUTATION FAILURE" }),
            ]),
            rec ? el("div", { class: "kv" }, [
              el("div", { class: "k", text: "Projection π(x)" }), el("div", { class: "v", text: rec.pi_x }),
              el("div", { class: "k", text: "Global then project π(R(x))" }), el("div", { class: "v", text: rec.pi_Rx }),
              el("div", { class: "k", text: "Project then repair r(π(x))" }), el("div", { class: "v", text: rec.r_pi_x }),
            ]) : null,
          ]));
        }
        rightCol.appendChild(el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Synchronized Linked View Pane" })]),
          viewBody,
        ]));
      }

      // Audit Diagnosis & Conditioning Ledger
      const m = c.metrics;
      const diagBody = el("div", { class: "card-body" }, [
        c.defects.length
          ? el("div", {}, [
              el("strong", { style: "color:var(--bad)", text: `${c.defects.length} Certified Defect(s)` }),
              el("ul", { class: "defect-list" }, c.defects.map(d => el("li", { text: d }))),
            ])
          : el("div", { class: "ok-note", text: "Zero defects detected under the declared contract." }),
        el("hr", { style: "border:none;border-top:1px solid #ece8dc;margin:10px 0" }),
        el("div", { class: "kv" }, [
          el("div", { class: "k", text: "States" }), el("div", { class: "v", text: `${m.ambient_count} ambient, ${m.legal_count} legal` }),
          el("div", { class: "k", text: "Law Tiers" }), el("div", { class: "v", text: `A=${JSON.stringify(m.laws.A)} L=${JSON.stringify(m.laws.L)} E=${JSON.stringify(m.laws.E)} U=${JSON.stringify(m.laws.U)}` }),
          el("div", { class: "k", text: "Epistemic" }), el("div", { class: "v", text: `E0=${m.epistemic.E0}, E1=${m.epistemic.E1}, E2=${m.epistemic.E2}, E3=${m.epistemic.E3}` }),
          el("div", { class: "k", text: "Grid Margin" }), el("div", { class: "v", text: m.grid_margin }),
          el("div", { class: "k", text: "Task Radius" }), el("div", { class: "v", text: m.task_radius }),
          el("div", { class: "k", text: "Voronoi Margin" }), el("div", { class: "v", text: m.voronoi_margin }),
        ]),
      ]);
      rightCol.appendChild(el("div", { class: "card" }, [
        el("div", { class: "card-head" }, [el("h2", { text: "Exact Audit & Conditioning Ledger" })]),
        diagBody,
      ]));

      // Pareto Comparisons
      if (DATA.comparisons && DATA.comparisons.length > 0) {
        const cmpBody = el("div", { class: "card-body" }, DATA.comparisons.map(cmp => el("div", { style: "margin-bottom:8px" }, [
          el("div", {}, [
            el("strong", { class: "mono", text: `${cmp.left} vs ${cmp.right}: ` }),
            el("span", { class: "badge info", text: cmp.verdict }),
          ]),
          cmp.right_advantages && cmp.right_advantages.length
            ? el("div", { class: "muted", style: "margin-top:4px", text: `Gains (${cmp.right}): ${cmp.right_advantages.join(", ")}` })
            : null,
          cmp.left_advantages && cmp.left_advantages.length
            ? el("div", { class: "muted", text: `Gains (${cmp.left}): ${cmp.left_advantages.join(", ")}` })
            : null,
        ])));
        rightCol.appendChild(el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Exact Non-Scalarized Pareto Comparison" })]),
          cmpBody,
        ]));
      }

      root.appendChild(leftCol);
      root.appendChild(rightCol);
    }

    render();
  }

  // =========================================================================
  // MODE 2: CONTINUOUS SEMIALGEBRAIC WORKBENCH (LIVE 2D DRAGGING)
  // =========================================================================
  function evalSparsePoly(poly, pt) {
    let total = 0;
    for (const term of poly || []) {
      let v = parseRat(term[0]);
      for (let i = 1; i < term.length; i++) {
        const e = term[i];
        if (e > 0) v *= Math.pow(pt[i - 1] || 0, e);
      }
      total += v;
    }
    return total;
  }

  function evalFormula(f, pt) {
    if (f === true || f === false) return f;
    if (!f || typeof f !== "object") return true;
    const op = f.op;
    if (op === "true") return true;
    if (op === "false") return false;
    if (op === "and") return (f.args || []).every(a => evalFormula(a, pt));
    if (op === "or") return (f.args || []).some(a => evalFormula(a, pt));
    if (op === "not") return !evalFormula(f.arg, pt);
    const val = evalSparsePoly(f.poly, pt);
    const eps = 1e-6;
    if (op === "=") return Math.abs(val) <= 0.035; // visual band for zero-set contours
    if (op === "!=") return Math.abs(val) > eps;
    if (op === ">=") return val >= -eps;
    if (op === ">") return val > eps;
    if (op === "<=") return val <= eps;
    if (op === "<") return val < -eps;
    return true;
  }

  function evalPiecewiseMap(spec, pt) {
    if (!spec) return pt.slice();
    if (Array.isArray(spec)) {
      if (spec.length === 0) return pt.slice();
      if (typeof spec[0] === "number") {
        return spec.map(idx => pt[idx] ?? 0);
      }
      if (spec[0] && typeof spec[0] === "object" && !Array.isArray(spec[0]) && "when" in spec[0]) {
        for (const pc of spec) {
          if (evalFormula(pc.when, pt)) {
            return (pc.value || pc.coordinates || []).map(p => evalSparsePoly(p, pt));
          }
        }
        const last = spec[spec.length - 1];
        return (last.value || last.coordinates || []).map(p => evalSparsePoly(p, pt));
      }
      return spec.map(p => evalSparsePoly(p, pt));
    }
    if (spec.kind === "polynomial" && Array.isArray(spec.coordinates)) {
      return spec.coordinates.map(p => evalSparsePoly(p, pt));
    }
    if (spec.kind === "piecewise" && Array.isArray(spec.pieces)) {
      for (const pc of spec.pieces) {
        if (evalFormula(pc.guard || pc.when, pt)) {
          return (pc.value || pc.coordinates || []).map(p => evalSparsePoly(p, pt));
        }
      }
    }
    return pt.slice();
  }

  function mountContinuousWorkbench(root, toolbar) {
    let candIdx = 0;
    let curPt = [1.5, 0.5];
    let dragging = false;

    function getCand() { return DATA.candidates[candIdx]; }

    function clampAmbient(c, pt) {
      const b = c.ambient_bounds || [[-2, 2], [-1, 1]];
      return [
        Math.max(b[0][0], Math.min(b[0][1], pt[0])),
        Math.max((b[1] || [-1, 1])[0], Math.min((b[1] || [-1, 1])[1], pt[1])),
      ];
    }

    function render() {
      const c = getCand();
      curPt = clampAmbient(c, curPt);
      toolbar.innerHTML = "";
      root.innerHTML = "";

      DATA.candidates.forEach((cand, idx) => {
        toolbar.appendChild(el("button", {
          class: "btn" + (idx === candIdx ? " active" : ""),
          text: cand.id + (cand.defects.length ? ` (${cand.defects.length} defect)` : " (sound)"),
          onclick: () => { candIdx = idx; render(); },
        }));
      });

      for (const wt of c.witnesses || []) {
        toolbar.appendChild(el("button", {
          class: "btn small danger",
          text: `Jump: ${wt.label} (${wt.exact.join(", ")})`,
          onclick: () => { curPt = wt.point.slice(0, 2); render(); },
        }));
      }

      const W = 620, H = 400, PAD = 48;
      const b = c.ambient_bounds || [[-2, 2], [-1, 1]];
      const lb = c.legal_bounds || [[-1, 1], [-1, 1]];
      const xmin = b[0][0] - 0.35, xmax = b[0][1] + 0.35;
      const ymin = b[1][0] - 0.35, ymax = b[1][1] + 0.35;
      const sx = x => PAD + ((x - xmin) / (xmax - xmin)) * (W - 2 * PAD);
      const sy = y => H - PAD - ((y - ymin) / (ymax - ymin)) * (H - 2 * PAD);
      const ix = px => xmin + ((px - PAD) / (W - 2 * PAD)) * (xmax - xmin);
      const iy = py => ymin + ((H - PAD - py) / (H - 2 * PAD)) * (ymax - ymin);

      const svg = svgEl("svg", { class: "stage", viewBox: `0 0 ${W} ${H}`, style: "touch-action:none;cursor:crosshair" });
      svg.appendChild(svgEl("defs", {}, [
        svgEl("marker", { id: "c-arr", viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" }, [
          svgEl("path", { d: "M 0 1 L 10 5 L 0 9 z", fill: "#047857" }),
        ]),
      ]));

      // Ambient box
      svg.appendChild(svgEl("rect", {
        x: sx(b[0][0]), y: sy(b[1][1]),
        width: sx(b[0][1]) - sx(b[0][0]), height: sy(b[1][0]) - sy(b[1][1]),
        fill: "#f8fafc", stroke: "#94a3b8", "stroke-dasharray": "5 4", "stroke-width": 1.3,
      }));
      // Legal box
      svg.appendChild(svgEl("rect", {
        x: sx(lb[0][0]), y: sy(lb[1][1]),
        width: sx(lb[0][1]) - sx(lb[0][0]), height: sy(lb[1][0]) - sy(lb[1][1]),
        fill: "rgba(29,78,216,0.08)", stroke: "#1d4ed8", "stroke-width": 2,
      }));

      // First cue sampled overlay grid on legal region
      const cue0 = (c.cues || [])[0];
      if (cue0) {
        const nx = 36, ny = 24;
        const dx = (lb[0][1] - lb[0][0]) / nx;
        const dy = (lb[1][1] - lb[1][0]) / ny;
        for (let i = 0; i < nx; i++) {
          for (let j = 0; j < ny; j++) {
            const mx = lb[0][0] + (i + 0.5) * dx;
            const my = lb[1][0] + (j + 0.5) * dy;
            if (evalFormula(cue0.predicate, [mx, my])) {
              const ok = evalFormula(cue0.meaning, [mx, my]);
              svg.appendChild(svgEl("rect", {
                x: sx(lb[0][0] + i * dx), y: sy(lb[1][0] + (j + 1) * dy),
                width: Math.max(2, sx(lb[0][0] + (i + 1) * dx) - sx(lb[0][0] + i * dx)),
                height: Math.max(2, sy(lb[1][0] + j * dy) - sy(lb[1][0] + (j + 1) * dy)),
                fill: ok ? "rgba(4,120,87,0.16)" : "rgba(185,28,28,0.28)",
              }));
            }
          }
        }
      }

      // Axes
      svg.appendChild(svgEl("line", { x1: sx(b[0][0]), y1: sy(0), x2: sx(b[0][1]), y2: sy(0), stroke: "#cbd5e1" }));
      svg.appendChild(svgEl("line", { x1: sx(0), y1: sy(b[1][0]), x2: sx(0), y2: sy(b[1][1]), stroke: "#cbd5e1" }));

      // Certified witness markers
      for (const wt of c.witnesses || []) {
        svg.appendChild(svgEl("circle", {
          cx: sx(wt.point[0]), cy: sy(wt.point[1]), r: 6,
          fill: "none", stroke: "#b91c1c", "stroke-width": 2, "stroke-dasharray": "2 2",
        }));
      }

      // Live draggable elements (updated without rebuilding DOM during drag)
      const repLine = svgEl("line", { stroke: "#047857", "stroke-width": 2.4, "stroke-dasharray": "4 3", "marker-end": "url(#c-arr)" });
      const repDot = svgEl("circle", { r: 6.5, fill: "#047857", stroke: "#fff", "stroke-width": 1.8 });
      const curDot = svgEl("circle", { r: 9.5, fill: "#b45309", stroke: "#fff", "stroke-width": 2.4, style: "cursor:grab" });
      svg.appendChild(repLine);
      svg.appendChild(repDot);
      svg.appendChild(curDot);

      const readoutEl = el("div", { class: "kv" });
      const viewSvg = svgEl("svg", { class: "stage", viewBox: "0 0 420 110" });

      function updateLive() {
        const pt = curPt;
        const rpt = evalPiecewiseMap(c.repair, pt);
        const inLegal = evalFormula(c.legal, pt);

        curDot.setAttribute("cx", sx(pt[0]));
        curDot.setAttribute("cy", sy(pt[1]));
        repDot.setAttribute("cx", sx(rpt[0]));
        repDot.setAttribute("cy", sy(rpt[1]));
        repLine.setAttribute("x1", sx(pt[0]));
        repLine.setAttribute("y1", sy(pt[1]));
        repLine.setAttribute("x2", sx(rpt[0]));
        repLine.setAttribute("y2", sy(rpt[1]));

        readoutEl.innerHTML = "";
        const addRow = (k, v, cls) => {
          readoutEl.appendChild(el("div", { class: "k", text: k }));
          readoutEl.appendChild(el("div", { class: "v " + (cls || ""), text: v }));
        };
        addRow(`Dragged x = (${c.variables.join(", ")})`, `(${fmtNum(pt[0])}, ${fmtNum(pt[1])}) ${inLegal ? "∈ C" : "∈ M \\ C"}`);
        addRow("Continuous Repair R(x)", `(${fmtNum(rpt[0])}, ${fmtNum(rpt[1])})`);
        for (const q of c.cues || []) {
          const pOn = evalFormula(q.predicate, pt);
          const mOn = evalFormula(q.meaning, pt);
          const leak = inLegal && pOn && !mOn;
          addRow(`Cue '${q.id}'`, leak ? "LEAK (predicate true, meaning false!)" : (pOn ? "active & warranted" : "inactive"));
        }

        // Update 1D linked view pane
        viewSvg.innerHTML = "";
        const vw = (c.views || [])[0];
        if (vw) {
          const piX = evalPiecewiseMap(vw.coordinates, pt)[0];
          const piRx = evalPiecewiseMap(vw.coordinates, rpt)[0];
          const rPiX = evalPiecewiseMap(vw.repair, [piX])[0];
          const comm = Math.abs(piRx - rPiX) < 1e-5;
          const vmap = val => 40 + ((val - b[1][0]) / Math.max(b[1][1] - b[1][0], 1e-6)) * 340;
          viewSvg.appendChild(svgEl("line", { x1: 40, y1: 55, x2: 380, y2: 55, stroke: "#94a3b8", "stroke-width": 3, "stroke-linecap": "round" }));
          if (!comm) {
            viewSvg.appendChild(svgEl("line", { x1: vmap(piRx), y1: 55, x2: vmap(rPiX), y2: 55, stroke: "#b91c1c", "stroke-width": 5 }));
          }
          viewSvg.appendChild(svgEl("circle", { cx: vmap(piRx), cy: 40, r: 6.5, fill: "#047857" }));
          viewSvg.appendChild(svgEl("text", { x: vmap(piRx), y: 24, "text-anchor": "middle", "font-size": 11, fill: "#047857", "font-family": "ui-monospace,monospace", text: `π(R(x))=${fmtNum(piRx)}` }));
          viewSvg.appendChild(svgEl("circle", { cx: vmap(rPiX), cy: 70, r: 6.5, fill: comm ? "#1d4ed8" : "#b91c1c" }));
          viewSvg.appendChild(svgEl("text", { x: vmap(rPiX), y: 94, "text-anchor": "middle", "font-size": 11, fill: comm ? "#1d4ed8" : "#b91c1c", "font-family": "ui-monospace,monospace", text: `r(π(x))=${fmtNum(rPiX)}` }));
        }
      }

      function pointerToCoord(ev) {
        const rect = svg.getBoundingClientRect();
        const px = ((ev.clientX - rect.left) / rect.width) * W;
        const py = ((ev.clientY - rect.top) / rect.height) * H;
        curPt = clampAmbient(c, [ix(px), iy(py)]);
        updateLive();
      }
      svg.addEventListener("pointerdown", ev => { dragging = true; svg.setPointerCapture(ev.pointerId); pointerToCoord(ev); });
      svg.addEventListener("pointermove", ev => { if (dragging) pointerToCoord(ev); });
      svg.addEventListener("pointerup", () => { dragging = false; });

      updateLive();

      const leftCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [
            el("h2", { text: `Continuous Domain Canvas — ${c.id} (drag orange handle)` }),
            el("span", { class: "muted", text: "Blue box = Legal C | Dashed = Ambient M" }),
          ]),
          el("div", { class: "svg-wrap" }, [svg]),
        ]),
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Live Drag State & Exact Retraction Readout" })]),
          el("div", { class: "card-body" }, [readoutEl]),
        ]),
      ]);

      const rightCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [
            el("h2", { text: "Synchronized Linked View Commutation" }),
            el("span", { class: "badge " + ((c.views[0] && c.views[0].commutes) ? "ok" : "bad"), text: (c.views[0] && c.views[0].commutes) ? "Globally Commuting" : "Commutation Failure" }),
          ]),
          el("div", { class: "card-body" }, [viewSvg]),
        ]),
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Certified Symbolic Audit Ledger" })]),
          el("div", { class: "card-body" }, [
            c.defects.length
              ? el("ul", { class: "defect-list" }, c.defects.map(d => el("li", { text: d })))
              : el("div", { class: "ok-note", text: "Zero defects certified across the entire continuous domain." }),
            DATA.comparisons && DATA.comparisons.length
              ? el("div", { style: "margin-top:10px" }, DATA.comparisons.map(cmp => el("div", {}, [
                  el("strong", { class: "mono", text: `${cmp.left} vs ${cmp.right}: ` }),
                  el("span", { class: "badge info", text: cmp.verdict }),
                ])))
              : null,
          ]),
        ]),
      ]);

      root.appendChild(leftCol);
      root.appendChild(rightCol);
    }

    render();
  }

  // =========================================================================
  // MODE 3: MULTI-STEP PLANAR VISUAL PROOF DAG WORKBENCH
  // =========================================================================
  function evalParamScalar(raw, params) {
    if (typeof raw === "number") return raw;
    if (typeof raw === "string") return parseRat(raw);
    if (raw && typeof raw === "object" && "param" in raw) return params[raw.param] ?? 0;
    if (Array.isArray(raw)) {
      const op = raw[0];
      if (op === "+") return raw.slice(1).reduce((a, b) => a + evalParamScalar(b, params), 0);
      if (op === "*") return raw.slice(1).reduce((a, b) => a * evalParamScalar(b, params), 1);
      if (op === "-") return evalParamScalar(raw[1], params) - evalParamScalar(raw[2], params);
      if (op === "/") return evalParamScalar(raw[1], params) / evalParamScalar(raw[2], params);
      if (op === "neg") return -evalParamScalar(raw[1], params);
      if (op === "square") { const v = evalParamScalar(raw[1], params); return v * v; }
    }
    return 0;
  }

  function evalProofDag(params, premiseOverrides, maxStep) {
    const g00 = evalParamScalar(DATA.metric[0], params);
    const g01 = evalParamScalar(DATA.metric[1], params);
    const g11 = evalParamScalar(DATA.metric[2], params);
    const dot2 = (a, b) => g00 * a[0] * b[0] + g01 * (a[0] * b[1] + a[1] * b[0]) + g11 * a[1] * b[1];
    const quad2 = (a, b) => dot2([a[0] - b[0], a[1] - b[1]], [a[0] - b[0], a[1] - b[1]]);
    const circleConic = c => {
      const [x, y, r] = c;
      return [g00, 2 * g01, g11, -2 * (g00 * x + g01 * y), -2 * (g01 * x + g11 * y), dot2([x, y], [x, y]) - r];
    };
    const conicVal = (cn, p) => cn[0] * p[0] * p[0] + cn[1] * p[0] * p[1] + cn[2] * p[1] * p[1] + cn[3] * p[0] + cn[4] * p[1] + cn[5];
    const lineConic = (ln, cn, branch, linear) => {
      const [a, b, c] = ln;
      const den = a * a + b * b;
      if (den < 1e-12) return null;
      const base = [(-c * a) / den, (-c * b) / den];
      const v = [-b, a];
      const [xx, xy, yy, x, y] = cn;
      const aa = xx * v[0] * v[0] + xy * v[0] * v[1] + yy * v[1] * v[1];
      const bb = 2 * xx * base[0] * v[0] + xy * (base[0] * v[1] + base[1] * v[0]) + 2 * yy * base[1] * v[1] + x * v[0] + y * v[1];
      const cc = conicVal(cn, base);
      let t;
      if (linear) {
        if (Math.abs(bb) < 1e-12) return null;
        t = -cc / bb;
      } else {
        const disc = bb * bb - 4 * aa * cc;
        if (Math.abs(aa) < 1e-12 || disc < -1e-9) return null;
        const root = Math.sqrt(Math.max(0, disc));
        t = (-bb + (branch === "+" ? root : -root)) / (2 * aa);
      }
      return { sort: "Point", data: [base[0] + t * v[0], base[1] + t * v[1]] };
    };

    const premObjs = {};
    for (const [name, pdef] of Object.entries(DATA.premises || {})) {
      if (premiseOverrides[name]) {
        premObjs[name] = { sort: pdef.sort, data: premiseOverrides[name].slice() };
      } else if (pdef.sort === "Point") {
        premObjs[name] = { sort: "Point", data: pdef.coordinates.map(e => evalParamScalar(e, params)) };
      } else if (pdef.sort === "Line") {
        premObjs[name] = { sort: "Line", data: pdef.coefficients.map(e => evalParamScalar(e, params)) };
      } else if (pdef.sort === "Circle") {
        const ctr = pdef.center.map(e => evalParamScalar(e, params));
        const r2 = evalParamScalar(pdef.radius_squared, params);
        premObjs[name] = { sort: "Circle", data: [ctr[0], ctr[1], r2] };
      } else if (pdef.sort === "Conic") {
        premObjs[name] = { sort: "Conic", data: pdef.coefficients.map(e => evalParamScalar(e, params)) };
      }
    }

    const nodes = (DATA.dag && DATA.dag.nodes) || [];
    const env = {};
    const evaluated = [];
    for (let idx = 0; idx < nodes.length; idx++) {
      const nd = nodes[idx];
      let obj = null;
      let degen = false;
      if (nd.premise) {
        obj = premObjs[nd.premise] || null;
      } else {
        const args = (nd.args || []).map(id => env[id]);
        if (args.some(a => !a)) {
          degen = true;
        } else {
          const op = nd.op;
          if (op === "midpoint" || op === "affine") {
            const t = op === "midpoint" ? 0.5 : parseRat(nd.option);
            obj = { sort: "Point", data: [t * args[0].data[0] + (1 - t) * args[1].data[0], t * args[0].data[1] + (1 - t) * args[1].data[1]] };
          } else if (op === "barycenter") {
            const ws = (nd.option || []).map(parseRat);
            let x = 0, y = 0;
            ws.forEach((w, k) => { x += w * args[k].data[0]; y += w * args[k].data[1]; });
            obj = { sort: "Point", data: [x, y] };
          } else if (op === "join") {
            const [x, y] = args[0].data, [u, v] = args[1].data;
            const a = y - v, b = u - x;
            if (a * a + b * b < 1e-12) degen = true;
            else obj = { sort: "Line", data: [a, b, x * v - y * u] };
          } else if (op === "meet") {
            const [a, b, c] = args[0].data, [d, e, f] = args[1].data;
            const den = a * e - b * d;
            if (Math.abs(den) < 1e-12) degen = true;
            else obj = { sort: "Point", data: [(b * f - c * e) / den, (c * d - a * f) / den] };
          } else if (op === "parallel" || op === "perpendicular") {
            let [a, b] = args[1].data;
            if (op === "perpendicular") [a, b] = [-g00 * b + g01 * a, -g01 * b + g11 * a];
            if (a * a + b * b < 1e-12) degen = true;
            else obj = { sort: "Line", data: [a, b, -(a * args[0].data[0] + b * args[0].data[1])] };
          } else if (op === "project" || op === "reflect") {
            const [a, b, c] = args[1].data;
            const nrm = [g11 * a - g01 * b, g00 * b - g01 * a];
            const den = a * nrm[0] + b * nrm[1];
            if (Math.abs(den) < 1e-12) degen = true;
            else {
              const ratio = (a * args[0].data[0] + b * args[0].data[1] + c) / den;
              const foot = [args[0].data[0] - ratio * nrm[0], args[0].data[1] - ratio * nrm[1]];
              obj = { sort: "Point", data: op === "project" ? foot : [2 * foot[0] - args[0].data[0], 2 * foot[1] - args[0].data[1]] };
            }
          } else if (op === "circle") {
            obj = { sort: "Circle", data: [args[0].data[0], args[0].data[1], quad2(args[0].data, args[1].data)] };
          } else if (op === "line_circle" || op === "line_conic" || op === "line_circle_linear" || op === "line_conic_linear") {
            const cn = args[1].sort === "Circle" ? circleConic(args[1].data) : args[1].data;
            obj = lineConic(args[0].data, cn, nd.option, op.endsWith("_linear"));
            if (!obj) degen = true;
          } else if (op === "circle_circle") {
            const c1 = circleConic(args[0].data), c2 = circleConic(args[1].data);
            const ln = [c1[3] - c2[3], c1[4] - c2[4], c1[5] - c2[5]];
            obj = lineConic(ln, c1, nd.option, false);
            if (!obj) degen = true;
          } else if (op === "polar") {
            const [x, y] = args[0].data;
            const [a, b, c, d, e, f] = args[1].data;
            const ln = [2 * a * x + b * y + d, b * x + 2 * c * y + e, d * x + e * y + 2 * f];
            if (ln[0] * ln[0] + ln[1] * ln[1] < 1e-12) degen = true;
            else obj = { sort: "Line", data: ln };
          }
        }
      }
      env[nd.id] = obj;
      evaluated.push({ node: nd, obj, degen, visible: idx <= maxStep });
    }
    return { premObjs, env, evaluated };
  }

  function mountProofDagWorkbench(root, toolbar) {
    const params = {};
    for (const p of DATA.parameters || []) params[p] = 1.0;
    const premiseOverrides = {};
    const nodes = (DATA.dag && DATA.dag.nodes) || [];
    let step = Math.max(0, nodes.length - 1);
    let dragPremise = null;

    function render() {
      toolbar.innerHTML = "";
      root.innerHTML = "";

      // Step scrubber
      const stepLabel = el("span", { class: "mono", style: "font-size:0.84rem", text: `DAG Step ${step} / ${Math.max(0, nodes.length - 1)}` });
      const stepRange = el("input", {
        type: "range", min: 0, max: Math.max(0, nodes.length - 1), value: step, style: "width:160px",
        oninput: ev => { step = Number(ev.target.value); render(); },
      });
      toolbar.appendChild(stepLabel);
      toolbar.appendChild(stepRange);
      toolbar.appendChild(el("button", {
        class: "btn small",
        text: "Reset Premises",
        onclick: () => {
          for (const k of Object.keys(premiseOverrides)) delete premiseOverrides[k];
          for (const p of DATA.parameters || []) params[p] = 1.0;
          render();
        },
      }));

      // Parameter sliders
      for (const p of DATA.parameters || []) {
        toolbar.appendChild(el("span", { class: "mono", style: "margin-left:8px;font-size:0.82rem", text: `${p} = ${fmtNum(params[p])}` }));
        toolbar.appendChild(el("input", {
          type: "range", min: -3, max: 3, step: 0.05, value: params[p], style: "width:120px",
          oninput: ev => {
            params[p] = Number(ev.target.value);
            for (const k of Object.keys(premiseOverrides)) delete premiseOverrides[k];
            render();
          },
        }));
      }

      const { premObjs, env, evaluated } = evalProofDag(params, premiseOverrides, step);

      // Compute viewport from all finite points
      const pts = [];
      for (const item of evaluated) {
        if (item.obj && item.obj.sort === "Point") pts.push(item.obj.data);
        if (item.obj && item.obj.sort === "Circle") {
          const r = Math.sqrt(Math.max(0, item.obj.data[2]));
          pts.push([item.obj.data[0] - r, item.obj.data[1] - r], [item.obj.data[0] + r, item.obj.data[1] + r]);
        }
      }
      if (pts.length === 0) pts.push([-1, -1], [2, 2]);
      const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
      const cx = (Math.min(...xs) + Math.max(...xs)) / 2;
      const cy = (Math.min(...ys) + Math.max(...ys)) / 2;
      const span = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys), 2.4) * 1.45;
      const W = 620, H = 460;
      const scale = Math.min(W, H) / span;
      const sx = x => W / 2 + (x - cx) * scale;
      const sy = y => H / 2 - (y - cy) * scale;
      const ix = px => cx + (px - W / 2) / scale;
      const iy = py => cy - (py - H / 2) / scale;

      const svg = svgEl("svg", { class: "stage", viewBox: `0 0 ${W} ${H}`, style: "touch-action:none" });
      // Subtle grid
      svg.appendChild(svgEl("line", { x1: 0, y1: sy(0), x2: W, y2: sy(0), stroke: "#e2e8f0" }));
      svg.appendChild(svgEl("line", { x1: sx(0), y1: 0, x2: sx(0), y2: H, stroke: "#e2e8f0" }));

      const outIds = new Set(Object.values((DATA.dag && DATA.dag.outputs) || {}));
      const outNames = {};
      for (const [k, v] of Object.entries((DATA.dag && DATA.dag.outputs) || {})) outNames[v] = k;

      // Render lines & circles first, then points
      for (const item of evaluated) {
        if (!item.visible || !item.obj) continue;
        const isOut = outIds.has(item.node.id);
        if (item.obj.sort === "Line") {
          const [a, b, c] = item.obj.data;
          let p1, p2;
          if (Math.abs(b) >= Math.abs(a)) {
            const x1 = cx - span, x2 = cx + span;
            p1 = [x1, (-a * x1 - c) / b];
            p2 = [x2, (-a * x2 - c) / b];
          } else {
            const y1 = cy - span, y2 = cy + span;
            p1 = [(-b * y1 - c) / a, y1];
            p2 = [(-b * y2 - c) / a, y2];
          }
          svg.appendChild(svgEl("line", {
            x1: sx(p1[0]), y1: sy(p1[1]), x2: sx(p2[0]), y2: sy(p2[1]),
            stroke: isOut ? "#047857" : "#64748b", "stroke-width": isOut ? 2.6 : 1.7,
            "stroke-dasharray": item.node.op === "perpendicular" ? "5 4" : "",
          }));
        } else if (item.obj.sort === "Circle") {
          const [x, y, r2] = item.obj.data;
          if (r2 >= 0) {
            svg.appendChild(svgEl("circle", {
              cx: sx(x), cy: sy(y), r: Math.sqrt(r2) * scale,
              fill: "rgba(29,78,216,0.04)", stroke: "#3b82f6", "stroke-width": 1.6, "stroke-dasharray": "4 3",
            }));
          }
        }
      }

      // Render points (premises draggable!)
      for (const item of evaluated) {
        if (!item.visible || !item.obj || item.obj.sort !== "Point") continue;
        const [x, y] = item.obj.data;
        const isPrem = Boolean(item.node.premise);
        const isOut = outIds.has(item.node.id);
        const label = isPrem ? item.node.premise : (outNames[item.node.id] || item.node.id);
        const ptEl = svgEl("circle", {
          cx: sx(x), cy: sy(y), r: isPrem ? 8.5 : (isOut ? 8 : 5.5),
          fill: isPrem ? "#1d4ed8" : (isOut ? "#047857" : "#b45309"),
          stroke: "#fff", "stroke-width": 2,
          style: isPrem ? "cursor:grab" : "",
        });
        if (isPrem) {
          ptEl.addEventListener("pointerdown", ev => {
            dragPremise = item.node.premise;
            svg.setPointerCapture(ev.pointerId);
          });
        }
        svg.appendChild(ptEl);
        svg.appendChild(svgEl("text", {
          x: sx(x) + 11, y: sy(y) - 8, "font-size": 12, "font-weight": "700",
          "font-family": "ui-monospace, monospace",
          fill: isPrem ? "#1d4ed8" : (isOut ? "#047857" : "#b45309"),
          text: `${label} (${fmtNum(x)}, ${fmtNum(y)})`,
        }));
      }

      svg.addEventListener("pointermove", ev => {
        if (!dragPremise) return;
        const rect = svg.getBoundingClientRect();
        const px = ((ev.clientX - rect.left) / rect.width) * W;
        const py = ((ev.clientY - rect.top) / rect.height) * H;
        premiseOverrides[dragPremise] = [ix(px), iy(py)];
        render();
      });
      svg.addEventListener("pointerup", () => { dragPremise = null; });

      const leftCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [
            el("h2", { text: "Live Planar Proof-by-Dragging Canvas (drag blue premise points)" }),
            el("span", { class: "badge " + (DATA.status === "PROVED" ? "ok" : "warn"), text: DATA.status }),
          ]),
          el("div", { class: "svg-wrap" }, [svg]),
        ]),
      ]);

      // Right column: DAG Step Table + Minimal Supports
      const stepRows = evaluated.map((item, idx) => {
        const nd = item.node;
        const expr = nd.premise ? `premise ${nd.premise}` : `${nd.op}(${(nd.args || []).join(", ")})` + (nd.option ? ` [${nd.option}]` : "");
        const valStr = item.degen ? "DEGENERATE" : (item.obj ? `${item.obj.sort} (${item.obj.data.map(fmtNum).join(", ")})` : "—");
        return el("tr", {
          style: idx === step ? "background:#eff6ff;font-weight:600;cursor:pointer" : "cursor:pointer",
          onclick: () => { step = idx; render(); },
        }, [
          el("td", { class: "mono", text: nd.id }),
          el("td", { class: "mono", text: expr }),
          el("td", { class: "mono", style: item.degen ? "color:var(--bad)" : "", text: valStr }),
        ]);
      });

      const rightCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Synthesized Premise-Driven DAG" })]),
          el("div", { class: "card-body" }, [
            el("table", { class: "table-mini" }, [
              el("thead", {}, [el("tr", {}, [el("th", { text: "Node" }), el("th", { text: "Constructor" }), el("th", { text: "Live Value" })])]),
              el("tbody", {}, stepRows),
            ]),
          ]),
        ]),
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Exact Certificate & Minimal Ambient Supports" })]),
          el("div", { class: "card-body" }, [
            el("div", { class: "kv" }, [
              el("div", { class: "k", text: "Verdict" }), el("div", { class: "v", text: DATA.status }),
              el("div", { class: "k", text: "DAG Depth" }), el("div", { class: "v", text: String(DATA.depth ?? "—") }),
              el("div", { class: "k", text: "Allowed Constructors" }), el("div", { class: "v", text: (DATA.policy.constructors || []).join(", ") }),
              el("div", { class: "k", text: "Minimal Axiom Supports" }), el("div", { class: "v", text: JSON.stringify(DATA.minimal_policy_supports) }),
              el("div", { class: "k", text: "Search Stats" }), el("div", { class: "v", text: `generated=${DATA.search.generated ?? 0}, retained=${DATA.search.retained ?? 0}, checks=${DATA.search.checks ?? 0}` }),
            ]),
          ]),
        ]),
      ]);

      root.appendChild(leftCol);
      root.appendChild(rightCol);
    }

    render();
  }

  // =========================================================================
  // MODE 4: ALGEBRAIC CARRIER EXPLORER
  // =========================================================================
  function mountAlgebraicCarrierWorkbench(root, toolbar) {
    let candIdx = 0;
    let selA = 0;
    let selB = Math.min(1, DATA.elements.length - 1);
    let opIdx = 0;

    function getCand() { return DATA.candidates[candIdx] || null; }

    function evalSourceBinary(op, a, b) {
      const n = DATA.elements.length;
      if (op.arity === 2) return op.table[a * n + b];
      if (op.arity === 1) return op.table[a];
      if (op.arity === 0) return op.table[0];
      return a;
    }

    function render() {
      toolbar.innerHTML = "";
      root.innerHTML = "";
      const c = getCand();

      DATA.candidates.forEach((cand, idx) => {
        toolbar.appendChild(el("button", {
          class: "btn" + (idx === candIdx ? " active" : ""),
          text: `${cand.id} (${cand.family}, dim=${cand.dimension}, cost=${JSON.stringify(cand.cost)})`,
          onclick: () => { candIdx = idx; render(); },
        }));
      });

      const n = DATA.elements.length;
      const binOp = (DATA.operations || [])[opIdx] || null;
      const prodIdx = binOp ? evalSourceBinary(binOp, selA, selB) : null;

      const W = 620, H = 430;
      const svg = svgEl("svg", { class: "stage", viewBox: `0 0 ${W} ${H}` });

      if (c && c.family === "permutation") {
        // Draw interactive 3-panel braid diagram: sigma(a), sigma(b), sigma(a*b)
        const deg = c.dimension;
        const panels = [
          { title: `a = ${DATA.elements[selA]} (#${selA})`, perm: c.coordinates[selA], x0: 40, color: "#1d4ed8" },
          { title: `b = ${DATA.elements[selB]} (#${selB})`, perm: c.coordinates[selB], x0: 235, color: "#b45309" },
          ...(prodIdx != null ? [{ title: `op(a,b) = ${DATA.elements[prodIdx]} (#${prodIdx})`, perm: c.coordinates[prodIdx], x0: 430, color: "#047857" }] : []),
        ];
        for (const p of panels) {
          svg.appendChild(svgEl("text", { x: p.x0 + 70, y: 34, "text-anchor": "middle", "font-size": 12.5, "font-weight": "700", fill: p.color, text: p.title }));
          const yTop = 64, yBot = 360, dx = deg > 1 ? 120 / (deg - 1) : 0;
          for (let i = 0; i < deg; i++) {
            const tx = p.x0 + 10 + i * dx;
            const bx = p.x0 + 10 + p.perm[i] * dx;
            const d = `M ${tx} ${yTop} C ${tx} ${(yTop + yBot) / 2}, ${bx} ${(yTop + yBot) / 2}, ${bx} ${yBot}`;
            svg.appendChild(svgEl("path", { d, fill: "none", stroke: p.color, "stroke-width": 2.8, opacity: 0.85 }));
            svg.appendChild(svgEl("circle", { cx: tx, cy: yTop, r: 5.5, fill: "#fff", stroke: p.color, "stroke-width": 2 }));
            svg.appendChild(svgEl("text", { x: tx, y: yTop - 10, "text-anchor": "middle", "font-size": 11, "font-family": "ui-monospace,monospace", text: String(i) }));
            svg.appendChild(svgEl("circle", { cx: bx, cy: yBot, r: 5.5, fill: p.color }));
            svg.appendChild(svgEl("text", { x: bx, y: yBot + 18, "text-anchor": "middle", "font-size": 11, "font-family": "ui-monospace,monospace", text: String(p.perm[i]) }));
          }
          svg.appendChild(svgEl("text", { x: p.x0 + 70, y: 404, "text-anchor": "middle", "font-size": 11.5, "font-family": "ui-monospace,monospace", fill: "#334155", text: `[${p.perm.join(", ")}]` }));
        }
      } else if (c && c.family === "projective") {
        // Interactive PG(2, p) incidence plane
        const cx = W / 2, cy = H / 2, R = 158;
        const pts = [];
        for (let i = 0; i < n; i++) {
          if (n === 7 && i === 6) {
            pts.push([cx, cy]);
          } else {
            const count = n === 7 ? 6 : n;
            const ang = -Math.PI / 2 + (2 * Math.PI * i) / count;
            pts.push([cx + R * Math.cos(ang), cy + R * Math.sin(ang)]);
          }
        }
        const lines = DATA.projective_lines || [];
        const activeLine = lines.find(ln => ln.includes(selA) && ln.includes(selB)) || null;
        for (const ln of lines) {
          const isAct = ln === activeLine;
          for (let k = 0; k < ln.length; k++) {
            const p1 = pts[ln[k]], p2 = pts[ln[(k + 1) % ln.length]];
            svg.appendChild(svgEl("line", {
              x1: p1[0], y1: p1[1], x2: p2[0], y2: p2[1],
              stroke: isAct ? "#047857" : "rgba(100,116,139,0.28)",
              "stroke-width": isAct ? 3.2 : 1.3,
            }));
          }
        }
        for (let i = 0; i < n; i++) {
          const [x, y] = pts[i];
          const isA = i === selA, isB = i === selB, onAct = activeLine && activeLine.includes(i);
          const g = svgEl("g", {
            style: "cursor:pointer",
            onclick: () => { selB = selA; selA = i; render(); },
          });
          g.appendChild(svgEl("circle", {
            cx: x, cy: y, r: isA || isB ? 11 : (onAct ? 9 : 7),
            fill: isA ? "#1d4ed8" : (isB ? "#b45309" : (onAct ? "#047857" : "#475569")),
            stroke: "#fff", "stroke-width": 2,
          }));
          g.appendChild(svgEl("text", {
            x: x + 13, y: y - 9, "font-size": 11, "font-family": "ui-monospace,monospace", fill: "#1e293b",
            text: `[${c.coordinates[i].join(":")}]`,
          }));
          svg.appendChild(g);
        }
      } else if (c) {
        // Coordinate carrier (chain_lattice, matrix_affine, orthogonal): plot 2D projected coordinates
        const coords2d = c.coordinates.map(row => {
          const nums = row.map(parseRat);
          return _proj(nums);
        });
        function _proj(nums) {
          if (nums.length === 1) return [nums[0], 0];
          if (nums.length === 2) return [nums[0], nums[1]];
          let x = nums[0], y = nums[1];
          for (let k = 2; k < nums.length; k++) { x += 0.42 * nums[k] * (k % 2 === 0 ? 1 : -0.7); y += 0.42 * nums[k]; }
          return [x, y];
        }
        const xs = coords2d.map(p => p[0]), ys = coords2d.map(p => p[1]);
        const xmin = Math.min(...xs) - 0.5, xmax = Math.max(...xs) + 0.5;
        const ymin = Math.min(...ys) - 0.5, ymax = Math.max(...ys) + 0.5;
        const PAD = 56;
        const sx = x => PAD + ((x - xmin) / Math.max(xmax - xmin, 1e-6)) * (W - 2 * PAD);
        const sy = y => H - PAD - ((y - ymin) / Math.max(ymax - ymin, 1e-6)) * (H - 2 * PAD);

        // For chain_lattice, draw Hasse cover edges (coordinatewise <= differing by total 1)
        if (c.family === "chain_lattice") {
          for (let i = 0; i < n; i++) {
            for (let j = 0; j < n; j++) {
              if (i === j) continue;
              const ci = c.coordinates[i], cj = c.coordinates[j];
              let diff = 0, ok = true;
              for (let k = 0; k < ci.length; k++) {
                if (cj[k] < ci[k]) { ok = false; break; }
                diff += cj[k] - ci[k];
              }
              if (ok && diff === 1) {
                svg.appendChild(svgEl("line", {
                  x1: sx(coords2d[i][0]), y1: sy(coords2d[i][1]),
                  x2: sx(coords2d[j][0]), y2: sy(coords2d[j][1]),
                  stroke: "#cbd5e1", "stroke-width": 1.6,
                }));
              }
            }
          }
        }

        for (let i = 0; i < n; i++) {
          const [x, y] = coords2d[i];
          const isA = i === selA, isB = i === selB, isP = i === prodIdx;
          const g = svgEl("g", { style: "cursor:pointer", onclick: () => { selB = selA; selA = i; render(); } });
          g.appendChild(svgEl("circle", {
            cx: sx(x), cy: sy(y), r: isP ? 11 : (isA || isB ? 9.5 : 6.5),
            fill: isP ? "#047857" : (isA ? "#1d4ed8" : (isB ? "#b45309" : "#475569")),
            stroke: "#fff", "stroke-width": 2,
          }));
          if (n <= 24 || isA || isB || isP) {
            g.appendChild(svgEl("text", {
              x: sx(x) + 10, y: sy(y) - 7, "font-size": 10.5, "font-family": "ui-monospace,monospace",
              fill: "#1e293b",
              text: `(${c.coordinates[i].map(v => Array.isArray(v) ? `${v[0]}/${v[1]}` : String(v)).join(",")})`,
            }));
          }
          svg.appendChild(g);
        }
      } else {
        svg.appendChild(svgEl("text", { x: W / 2, y: H / 2, "text-anchor": "middle", fill: "#64748b", text: "No positive carrier emitted — inspect certified obstructions on the right." }));
      }

      // Element selectors & operation picker
      const ctrlBody = el("div", { class: "card-body" });
      const mkSel = (lbl, val, onChg) => {
        const s = el("select", { class: "btn small", onchange: ev => onChg(Number(ev.target.value)) },
          DATA.elements.map((nm, i) => {
            const opt = el("option", { value: i, text: `#${i} ${nm}` });
            if (i === val) opt.selected = true;
            return opt;
          })
        );
        return el("label", { style: "display:inline-flex;align-items:center;gap:6px;margin-right:10px;font-size:0.83rem" }, [lbl, s]);
      };
      ctrlBody.appendChild(mkSel("Element a:", selA, v => { selA = v; render(); }));
      ctrlBody.appendChild(mkSel("Element b:", selB, v => { selB = v; render(); }));
      if (DATA.operations && DATA.operations.length > 0) {
        const opSel = el("select", { class: "btn small", onchange: ev => { opIdx = Number(ev.target.value); render(); } },
          DATA.operations.map((op, i) => {
            const opt = el("option", { value: i, text: `${op.symbol} (arity ${op.arity})` });
            if (i === opIdx) opt.selected = true;
            return opt;
          })
        );
        ctrlBody.appendChild(el("label", { style: "display:inline-flex;align-items:center;gap:6px;font-size:0.83rem" }, ["Op:", opSel]));
      }
      if (prodIdx != null && c) {
        ctrlBody.appendChild(el("div", { class: "mono", style: "margin-top:8px;color:var(--ok);font-weight:600;font-size:0.84rem", text: `Result: #${prodIdx} (${DATA.elements[prodIdx]}) → coord ${JSON.stringify(c.coordinates[prodIdx])}` }));
      }

      const leftCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [
            el("h2", { text: c ? `Discovered Carrier: ${c.family} (dim ${c.dimension} < |A|=${n})` : "Carrier Discovery Stage" }),
            c ? el("span", { class: "badge ok", text: c.on_frontier ? "Pareto Frontier" : "Sub-frontier" }) : null,
          ]),
          el("div", { class: "svg-wrap" }, [svg]),
        ]),
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Interactive Operation & Element Explorer (click points or choose below)" })]),
          ctrlBody,
        ]),
      ]);

      const rightCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Structural & SI Decomposition Ledger" })]),
          el("div", { class: "card-body" }, [
            el("div", { class: "kv" }, [
              el("div", { class: "k", text: "Carrier Size" }), el("div", { class: "v", text: `|A| = ${DATA.structure.n}` }),
              el("div", { class: "k", text: "SI Factors" }), el("div", { class: "v", text: String((DATA.structure.factors || []).length) }),
              el("div", { class: "k", text: "Principal Congruences" }), el("div", { class: "v", text: String(DATA.structure.principal_congruence_count ?? "—") }),
              ...(c ? [
                el("div", { class: "k", text: "Active Family" }), el("div", { class: "v", text: `${c.family} (${c.domain ? c.domain.kind : "—"})` }),
                el("div", { class: "k", text: "Cost [ports, arith]" }), el("div", { class: "v", text: JSON.stringify(c.cost) }),
                el("div", { class: "k", text: "Absorbed Equations" }), el("div", { class: "v", text: String(c.absorbed_count) }),
              ] : []),
            ]),
          ]),
        ]),
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: `Certified Family Obstructions (${DATA.obstructions.length})` })]),
          el("div", { class: "card-body" }, [
            DATA.obstructions.length
              ? el("ul", { style: "margin:0;padding-left:18px;font-size:0.82rem" }, DATA.obstructions.map(o => el("li", { class: "mono", text: `${o.family}: ${o.kind || o.field || JSON.stringify(o)}` })))
              : el("div", { class: "muted", text: "No family obstructions emitted." }),
          ]),
        ]),
      ]);

      root.appendChild(leftCol);
      root.appendChild(rightCol);
    }

    render();
  }

  // =========================================================================
  // FALLBACK SUMMARY MODE
  // =========================================================================
  function mountRepairSummary(root, toolbar) {
    toolbar.innerHTML = "";
    root.innerHTML = "";
    root.appendChild(el("div", { class: "card", style: "grid-column: 1 / -1" }, [
      el("div", { class: "card-head" }, [el("h2", { text: "Certified Mathematical Report" })]),
      el("div", { class: "card-body" }, [
        el("pre", { class: "mono", style: "font-size:0.8rem;overflow:auto;max-height:540px", text: JSON.stringify(DATA.report, null, 2) }),
      ]),
    ]));
  }

  // Dispatch
  const toolbar = document.getElementById("dm-toolbar");
  const root = document.getElementById("dm-root");
  if (DATA.mode === "finite_workbench") mountFiniteWorkbench(root, toolbar);
  else if (DATA.mode === "continuous_workbench") mountContinuousWorkbench(root, toolbar);
  else if (DATA.mode === "proof_dag_workbench") mountProofDagWorkbench(root, toolbar);
  else if (DATA.mode === "algebraic_carrier_workbench") mountAlgebraicCarrierWorkbench(root, toolbar);
  else mountRepairSummary(root, toolbar);
})();
"""


def render_workbench_html(payload: dict[str, Any]) -> str:
    """Render a self-contained offline interactive HTML/SVG workbench from a compiled payload."""
    title_esc = html.escape(str(payload.get("title", "Diagrammatic Maximalism Workbench")))
    sub_esc = html.escape(str(payload.get("subtitle", "")))
    route_esc = html.escape(str(payload.get("route", "")))
    verified = bool(payload.get("verified", False))
    ver_badge = (
        '<span class="badge ok">Checked by Independent Exact Verifier</span>'
        if verified
        else '<span class="badge bad">Unchecked / Inconclusive</span>'
    )
    # Prevent </script> injection inside JSON payload
    payload_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title_esc}</title>
<style>{_CSS}</style>
</head>
<body>
<header>
  <div>
    <h1>{title_esc}</h1>
    <p class="sub">{sub_esc}</p>
  </div>
  <div class="badges">
    <span class="badge info">{route_esc}</span>
    {ver_badge}
  </div>
</header>
<div id="dm-toolbar" class="toolbar"></div>
<main id="dm-root" class="workspace"></main>
<script id="dm-payload" type="application/json">{payload_json}</script>
<script>{_JS}</script>
</body>
</html>
"""


def build_workbench(
    input_path: Path,
    *,
    out_html: Path | None = None,
    title: str | None = None,
) -> dict[str, Any]:
    """Audit a specification with exact arithmetic and compile an interactive HTML/SVG workbench."""
    input_path = Path(input_path)
    raw = load_exact_json(input_path)
    kind = detect_kind(raw)
    audit_res = run_audit(input_path)
    route = audit_res["route"]

    if route == "fixed_candidate_auditor":
        payload = _compile_finite_bundle(raw, audit_res, title)
    elif route == "interactive_repair":
        payload = _compile_interactive_repair(raw, audit_res, title)
    elif route == "symbolic_auditor":
        payload = _compile_continuous_semialgebraic(raw, audit_res, title)
    elif route == "multistep_visual_proofs":
        payload = _compile_multistep_proof(raw, audit_res, title)
    elif route == "algebraic_carrier_discovery":
        payload = _compile_algebraic_carrier(raw, audit_res, title)
    else:
        raise AuditSpecError(
            f"Interactive HTML compilation is not yet implemented for route {route!r} (spec kind {kind!r})."
        )

    html_text = render_workbench_html(payload)
    if out_html is None:
        out_html = input_path.with_suffix(".workbench.html")
    out_html = Path(out_html)
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_text, encoding="utf-8")

    return {
        "input": str(input_path),
        "out_html": str(out_html),
        "route": route,
        "mode": payload["mode"],
        "title": payload["title"],
        "verified": bool(audit_res["verified"]),
        "bytes": len(html_text.encode("utf-8")),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compile an audited mathematical specification into a self-contained interactive HTML/SVG workbench."
    )
    parser.add_argument("input", type=Path, help="Specification JSON file.")
    parser.add_argument("-o", "--out", type=Path, default=None, help="Output HTML file path.")
    parser.add_argument("--title", type=str, default=None, help="Optional custom workbench title.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON build summary.")
    args = parser.parse_args(argv)
    try:
        res = build_workbench(args.input, out_html=args.out, title=args.title)
    except (AuditSpecError, RuntimeError, OSError, json.JSONDecodeError) as exc:
        sys.stderr.write(f"build error: {exc}\n")
        return 2
    if args.as_json:
        print(json.dumps(res, indent=2))
    else:
        status = "CHECKED" if res["verified"] else "UNCHECKED"
        print(f"[{status}] Built {res['mode']} ({res['route']}) -> {res['out_html']} ({res['bytes']:,} bytes)")
    return 0 if res["verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
