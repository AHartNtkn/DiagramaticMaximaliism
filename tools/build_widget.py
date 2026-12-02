#!/usr/bin/env python3
"""End-to-end interactive diagram compiler (`dm.py build`).

Compiles audited and repaired mathematical specifications across all 9 core
interactive, visual-proof, and carrier-discovery routes into self-contained,
offline interactive HTML/SVG workbenches backed by independent exact checkers:

  1. Finite fixed-candidate auditing (`fixed_candidate_auditor`) -> interactive
     state/gesture canvas, retraction arrows, synchronized linked views, visual
     cue overlays with drag refutation paths, quantizer grid, and Pareto ledger.
  2. Automated finite/PL/affine interactive repair (`interactive_repair`) ->
     before/after Pareto repair switcher with defect diagnosis and synchronized
     view commutation panes (including direct `--repair` lowering from finite
     `dm.candidate/1` and `dm.bundle/1` specs).
  3. Continuous semialgebraic auditing (`symbolic_auditor`) -> smooth 2D live
     dragging, exact-polynomial retraction vectors, cue contours, synchronized
     linked-view commutation, and one-click CAD counterexample jumps.
  4. Nonlinear continuous interactive repair (`nonlinear_repair`) -> live 2D
     curved-manifold dragging on quadratic curves/bodies/bands/3D slices,
     certified singular jump locus Sigma, shaded rational Federer-reach safe
     collar, curved degree-2 cues, folded-view commutation & policy plans.
  5. Multi-step planar visual proofs (`multistep_visual_proofs`) -> live
     draggable planar geometry workbench executing all 16 affine/projective/
     metric/conic constructors, step-by-step DAG scrubber & minimal supports.
  6. Guarded multi-DAG & 3D dimension-lifting proofs (`guarded_3d_proofs`) ->
     interactive branch switcher with live guard evaluation, parameter sliders,
     rotatable 3D-to-2D orthographic SVG projection, and branch-local vs.
     global minimal ambient-axiom support antichains.
  7. Algebraic carrier discovery (`algebraic_carrier_discovery`) -> family-
     native Pareto carrier explorer (permutation braids, projective incidence
     planes, Birkhoff Hasse diagrams, affine/orthogonal coordinates).
  8. Compositional multi-sort coupled carriers (`compositional_carriers`) ->
     side-by-side multi-sort geometric carriers, live cross-sort coupling
     arrows, factor-local vs. jointly coupled Pareto switcher & obstructions.
  9. Task-conditioned carrier synthesis (`task_carrier_synthesis`) -> task &
     modality profile switcher morphing optimal geometric carriers, syntactic
     congruence classes, adaptive Bellman costs C_P / C_seq, modality flips,
     and side-by-side linked two-view correspondences.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from audit import (  # noqa: E402
    AuditSpecError,
    CERTIFICATE_ROUTES,
    _eval_q100_expr,
    _eval_vec,
    _fmt_fraction,
    detect_kind,
    load_exact_json,
    lower_dm_continuous,
    lower_dm_spec,
    run_audit,
)


def _sanitize_ui_text(text: str) -> str:
    """Strip internal dispatch/schema ticket tokens from human-facing UI copy."""
    cleaned = re.sub(r"\bq103\.([a-z]+)/\d+\b", r"\1 repair", text, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b[Qq]\d+(?:[-_][A-Za-z0-9./]+)?\b", "certified", cleaned)
    return cleaned.strip()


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
    if isinstance(val, int) and not isinstance(val, bool):
        return str(val)
    if isinstance(val, str):
        s = val.strip()
        try:
            return _fmt_fraction(Fraction(s))
        except ValueError:
            return s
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


def _tuple_label(vec: tuple[Fraction, ...]) -> str:
    return "(" + ",".join(_fmt_fraction(v) for v in vec) + ")"


def _lower_dm_to_q103_finite(
    raw: dict[str, Any],
    audit_res: dict[str, Any],
) -> dict[str, Any]:
    """Lower a finite candidate/bundle spec into an exact finite interactive-repair spec."""
    schema = raw.get("schema", "")
    lowered = lower_dm_spec(raw) if schema in ("dm.candidate/1", "dm.bundle/1") else raw
    cand_specs = lowered["candidates"] if lowered.get("schema") == "q100.bundle/1" else [lowered]
    spec_by_id = {c["id"]: c for c in cand_specs}

    audits = audit_res["report"].get("audits", [])
    if not audits:
        raise AuditSpecError("No audited finite candidates available to lower for repair.")

    # Select the first candidate exhibiting a certified defect (or the first candidate overall).
    chosen_aud = audits[0]
    for rec in audits:
        has_cue_defect = any(c.get("warrant_bad") or c.get("meaning_not_semantic") for c in rec.get("cues", []))
        has_view_defect = any(v.get("status") == "fail" for v in rec.get("coupling", {}).get("views", []))
        has_grid_defect = any(not m.get("adequate", True) for m in rec.get("modalities", []))
        has_law_defect = bool((rec.get("laws", {}).get("partition") or {}).get("U"))
        if has_cue_defect or has_view_defect or has_grid_defect or has_law_defect:
            chosen_aud = rec
            break

    cand = spec_by_id.get(chosen_aud["id"])
    if cand is None:
        raise AuditSpecError(f"Could not locate candidate {chosen_aud['id']!r} for repair lowering.")

    st_info = chosen_aud["states"]
    ambient_pts = [tuple(Fraction(v) for v in row) for row in st_info["ambient"]]
    legal_indices = list(st_info["legal"])
    legal_set = set(legal_indices)
    pt_to_idx = {pt: i for i, pt in enumerate(ambient_pts)}

    states = [f"s{i}" for i in range(len(ambient_pts))]
    legal = [f"s{i}" for i in legal_indices]
    task = {f"s{i}": _tuple_label(_eval_vec(cand["task"], ambient_pts[i])) for i in legal_indices}
    observation = {f"s{i}": _tuple_label(_eval_vec(cand["observation"], ambient_pts[i])) for i in legal_indices}

    geom_all = {f"s{i}": [_fmt_fraction(v) for v in _eval_vec(cand["geometry"], ambient_pts[i])] for i in range(len(ambient_pts))}
    geometry = {f"s{i}": geom_all[f"s{i}"] for i in legal_indices}
    legal_geom_tuples = [tuple(geometry[sid]) for sid in legal]
    points = geom_all if len(set(legal_geom_tuples)) == len(legal_geom_tuples) else None

    baseline_repair: dict[str, str | None] = {}
    for i, pt in enumerate(ambient_pts):
        rep_pt = _eval_vec(cand["repair"], pt)
        tgt = pt_to_idx.get(rep_pt)
        baseline_repair[f"s{i}"] = f"s{tgt}" if tgt is not None else None

    laws_out: list[dict[str, Any]] = []
    for lw in cand.get("laws", []):
        truth = [f"s{i}" for i, pt in enumerate(ambient_pts) if _eval_bool(lw["test"], pt)]
        laws_out.append({"id": lw["id"], "truth": truth, "required": False})

    # Partition legal states by observation blocks to choose exact vs. strengthen cue mode
    obs_blocks: dict[str, set[str]] = {}
    for sid in legal:
        obs_blocks.setdefault(observation[sid], set()).add(sid)

    cues_out: list[dict[str, Any]] = []
    for cue in cand.get("cues", []):
        meaning = [f"s{i}" for i in legal_indices if _eval_bool(cue["meaning"], ambient_pts[i])]
        test = [f"s{i}" for i in legal_indices if _eval_bool(cue["test"], ambient_pts[i])]
        meaning_set = set(meaning)
        is_obs_union = all((blk <= meaning_set) or blk.isdisjoint(meaning_set) for blk in obs_blocks.values())
        cues_out.append(
            {
                "id": cue["id"],
                "meaning": meaning,
                "test": test,
                "mode": "exact" if is_obs_union else "strengthen",
                "task_pure": False,
            }
        )

    views_out: list[dict[str, Any]] = []
    baseline_view_repairs: dict[str, dict[str, str | None]] = {}
    for vw in cand.get("views", []):
        vid = vw["id"]
        proj_map: dict[str, str] = {}
        vrep_map: dict[str, str | None] = {}
        for i, pt in enumerate(ambient_pts):
            pv = _eval_vec(vw["project"], pt)
            plbl = _tuple_label(pv)
            proj_map[f"s{i}"] = plbl
            if plbl not in vrep_map:
                rv = _eval_v_vec(vw["repair"], pv)
                vrep_map[plbl] = _tuple_label(rv)
        views_out.append({"id": vid, "projection": proj_map, "required": True, "enrich": True})
        baseline_view_repairs[vid] = vrep_map

    gestures_out: list[dict[str, Any]] = []
    for g in cand.get("gestures", []):
        trans: dict[str, str | None] = {}
        for i in legal_indices:
            pt = ambient_pts[i]
            if _eval_bool(g["guard"], pt):
                nxt = _eval_vec(g["next"], pt)
                tgt = pt_to_idx.get(nxt)
                trans[f"s{i}"] = f"s{tgt}" if tgt is not None else None
            else:
                trans[f"s{i}"] = None
        gestures_out.append({"id": g["id"], "transition": trans})

    valid_base_retraction = all(
        baseline_repair.get(sid) in legal for sid in states
    ) and all(baseline_repair.get(sid) == sid for sid in legal)
    non_legal_count = len(states) - len(legal)
    can_enumerate_all = (len(legal) ** non_legal_count) <= 64 if non_legal_count > 0 else True
    repair_mode = "fixed" if (valid_base_retraction and not can_enumerate_all) else ("all" if can_enumerate_all else "fixed")

    q103_spec: dict[str, Any] = {
        "schema": "q103.finite/1",
        "id": cand["id"],
        "states": states,
        "legal": legal,
        "task": task,
        "observation": observation,
        "grid": _fmt_fraction(Fraction(cand.get("grid", "1"))),
        "viewport": [_fmt_fraction(Fraction(v)) for v in cand.get("viewport", ["-3", "3"])],
        "geometry": geometry,
        "laws": laws_out,
        "views": views_out,
        "cues": cues_out,
        "gestures": gestures_out,
        "baseline": {
            "repair": baseline_repair,
            "view_repairs": baseline_view_repairs,
        },
        "design": {
            "repairs": repair_mode,
            "observations": "fixed",
            "gestures": "fixed",
            "geometry": "affine",
            "charts": "grid_extrema",
        },
    }
    if points is not None:
        q103_spec["points"] = points
    return q103_spec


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
            "subtitle": f"Exact automated repair & Pareto frontier ({_sanitize_ui_text(schema)})",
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
# Payload Compiler 5: Compositional Multi-Sort Carriers (`compositional_workbench`)
# ---------------------------------------------------------------------------

def _compile_compositional_carriers(raw: dict[str, Any], audit_res: dict[str, Any], title: str | None) -> dict[str, Any]:
    rep = audit_res["report"]
    raw_sorts = raw.get("sorts", [])
    sort_elems: dict[str, list[str]] = {
        s["id"]: [str(e) for e in s.get("elements", [])] for s in raw_sorts
    }
    sort_order = [s["id"] for s in raw_sorts]

    struct_sorts = (rep.get("structure") or {}).get("sorts") or []
    struct_by_sort = {s["id"]: s for s in struct_sorts}
    fac_by_key = {(f["sort"], f["quotient"]): f for f in (rep.get("factors") or [])}

    ops_out: list[dict[str, Any]] = []
    for op in raw.get("operations", []):
        inputs = list(op.get("inputs", []))
        output = op.get("output")
        sort_set = set(inputs) | ({output} if output is not None else set())
        tbl = op.get("table", [])
        ops_out.append(
            {
                "id": op["id"],
                "inputs": inputs,
                "output": output,
                "cross": len(sort_set) > 1,
                "table": tbl if len(tbl) <= 4096 else [],
            }
        )

    rels_out: list[dict[str, Any]] = []
    for rel in raw.get("relations", []):
        inputs = list(rel.get("inputs", []))
        tbl = rel.get("table", [])
        rels_out.append(
            {
                "id": rel["id"],
                "inputs": inputs,
                "cross": len(set(inputs)) > 1,
                "table": tbl if len(tbl) <= 4096 else [],
            }
        )

    raw_cands = rep.get("candidates") or []
    frontier_indices = list(rep.get("frontier") or [])
    if not frontier_indices and raw_cands:
        frontier_indices = list(range(min(len(raw_cands), 8)))

    def _compile_sort_view(sc: dict[str, Any]) -> dict[str, Any]:
        sid = sc["id"]
        elems = sort_elems.get(sid, [])
        n = len(elems)
        s_struct = struct_by_sort.get(sid) or {}
        decomps = s_struct.get("decompositions") or []
        congs = s_struct.get("congruences") or []
        decomp = decomps[sc["decomposition"]] if sc["decomposition"] < len(decomps) else {"quotients": [], "direct": True}
        quotients = decomp.get("quotients", [])
        car_indices = sc.get("carriers", [])

        factor_metas: list[dict[str, Any]] = []
        factor_cands: list[tuple[list[int], dict[str, Any]]] = []
        for q_idx, car_idx in zip(quotients, car_indices):
            part = congs[q_idx]["partition"] if q_idx < len(congs) else list(range(n))
            f_entry = fac_by_key.get((sid, q_idx)) or {}
            fc_list = f_entry.get("candidates") or []
            fc = fc_list[car_idx] if car_idx < len(fc_list) else {"family": "trivial", "dimension": 0, "coordinates": [[]]}
            factor_cands.append((part, fc))
            factor_metas.append(
                {
                    "quotient": q_idx,
                    "family": fc.get("family", "trivial"),
                    "dimension": fc.get("dimension", 0),
                    "domain_kind": (fc.get("domain") or {}).get("kind", "—"),
                }
            )

        families = [fm["family"] for fm in factor_metas]
        total_dim = sum(int(fm["dimension"]) for fm in factor_metas)
        primary_family = families[0] if len(families) == 1 else "+".join(families)

        elements_geom: list[dict[str, Any]] = []
        int_vecs: list[list[int]] = []
        is_order_lattice = len(factor_cands) == 1 and factor_cands[0][1].get("family") in ("boolean", "birkhoff", "chain_lattice")
        is_perm = len(factor_cands) == 1 and factor_cands[0][1].get("family") == "permutation"

        for e_idx in range(n):
            raw_parts: list[Any] = []
            flat_floats: list[float] = []
            str_parts: list[str] = []
            perm_val: list[int] | None = None
            for part, fc in factor_cands:
                blk = part[e_idx] if e_idx < len(part) else 0
                coords_tbl = fc.get("coordinates") or [[]]
                cval = coords_tbl[blk] if blk < len(coords_tbl) else []
                raw_parts.append(cval)
                if fc.get("family") == "permutation" and isinstance(cval, list):
                    perm_val = [int(v) for v in cval]
                    str_parts.append("[" + ",".join(str(v) for v in perm_val) + "]")
                    flat_floats.extend([float(v) for v in perm_val])
                elif isinstance(cval, list):
                    c_strs = [_rat_str(v) for v in cval]
                    str_parts.append("(" + ",".join(c_strs) + ")")
                    flat_floats.extend([_rat_float(v) for v in cval])
                else:
                    str_parts.append(_rat_str(cval))
                    flat_floats.append(_rat_float(cval))

            if is_order_lattice and raw_parts and isinstance(raw_parts[0], list):
                int_vecs.append([int(v) for v in raw_parts[0]])

            pos2d = _project_to_2d(flat_floats) if not is_perm else [float(e_idx), 0.0]
            elements_geom.append(
                {
                    "index": e_idx,
                    "label": elems[e_idx],
                    "coord_str": " × ".join(str_parts) if len(str_parts) > 1 else (str_parts[0] if str_parts else "()"),
                    "pos": pos2d,
                    "perm": perm_val,
                }
            )

        hasse_edges: list[list[int]] = []
        if is_order_lattice and len(int_vecs) == n:
            for i in range(n):
                vi = int_vecs[i]
                for j in range(n):
                    if i == j:
                        continue
                    vj = int_vecs[j]
                    if len(vi) == len(vj) and all(vj[k] >= vi[k] for k in range(len(vi))):
                        if sum(vj[k] - vi[k] for k in range(len(vi))) == 1:
                            hasse_edges.append([i, j])

        return {
            "id": sid,
            "size": n,
            "direct": bool(decomp.get("direct", True)),
            "families": families,
            "primary_family": primary_family,
            "total_dim": total_dim,
            "factors": factor_metas,
            "elements": elements_geom,
            "hasse_edges": hasse_edges,
        }

    def _fmt_plan_component(comp: dict[str, Any]) -> dict[str, Any]:
        out: dict[str, Any] = {"kind": comp.get("kind", "unknown")}
        if "ports" in comp:
            out["ports"] = comp["ports"]
        if "vertices" in comp:
            out["vertices"] = [[_rat_str(x) for x in v] for v in comp["vertices"]]
        if "group" in comp:
            out["group"] = comp["group"]
        if "target" in comp:
            out["target"] = comp["target"]
        return out

    # Deduplicate frontier candidates by structural signature while preserving coupled vs factor-local diversity
    selected_cands: list[dict[str, Any]] = []
    seen_sigs: set[Any] = set()
    for idx in frontier_indices:
        if idx >= len(raw_cands):
            continue
        cand = raw_cands[idx]
        sorts_compiled = [_compile_sort_view(sc) for sc in cand.get("sorts", [])]
        cross_compiled = []
        for cr in cand.get("cross", []):
            plan = cr.get("plan")
            comps = [_fmt_plan_component(cp) for cp in (plan.get("components") or [])] if isinstance(plan, dict) else []
            cross_compiled.append({"id": cr["id"], "coupled": plan is not None, "components": comps})

        sig = (
            tuple((sv["id"], sv["primary_family"], sv["total_dim"]) for sv in sorts_compiled),
            tuple((cr["id"], tuple(cp["kind"] for cp in cr["components"])) for cr in cross_compiled),
            tuple(cand.get("cost", [])),
        )
        if sig in seen_sigs:
            continue
        seen_sigs.add(sig)
        coupled_cnt = sum(1 for cr in cross_compiled if cr["coupled"])
        fam_tag = " × ".join(f"{sv['primary_family']}({sv['total_dim']}D)" for sv in sorts_compiled)
        role_tag = "Joint Coupled" if coupled_cnt > 0 else "Factor-Local"
        selected_cands.append(
            {
                "index": idx,
                "label": f"{role_tag} #{idx} [{fam_tag}]",
                "coupled_count": coupled_cnt,
                "cost": cand.get("cost", []),
                "grammar": cand.get("grammar", []),
                "sorts": sorts_compiled,
                "cross": cross_compiled,
                "native_relations": cand.get("native_relations", []),
                "relation_lifting": cand.get("relation_lifting", []),
            }
        )
        if len(selected_cands) >= 12:
            break

    # Put jointly coupled candidates first so the default view showcases cross-sort coupling immediately
    selected_cands.sort(key=lambda c: (-c["coupled_count"], c["cost"], c["index"]))

    # Deduplicate coupling obstructions concisely
    coupling_obs_out: list[dict[str, Any]] = []
    seen_obs: set[str] = set()
    for item in rep.get("coupling_obstructions") or []:
        op_id = item.get("id", "")
        for obs in item.get("obstructions") or []:
            key_str = json.dumps({"op": op_id, "kind": obs.get("kind"), "scope": obs.get("scope")}, sort_keys=True)
            if key_str in seen_obs:
                continue
            seen_obs.add(key_str)
            coupling_obs_out.append(
                {
                    "op_id": op_id,
                    "kind": obs.get("kind", "obstruction"),
                    "scope": obs.get("scope", ""),
                    "cycle": obs.get("cycle"),
                    "output_factor": obs.get("output_factor"),
                }
            )

    struct_summary = [
        {
            "id": s["id"],
            "size": len(sort_elems.get(s["id"], [])),
            "congruence_count": len(s.get("congruences") or []),
            "si_count": sum(1 for cg in (s.get("congruences") or []) if cg.get("si")),
            "decomposition_count": len(s.get("decompositions") or []),
            "direct_decompositions": sum(1 for d in (s.get("decompositions") or []) if d.get("direct")),
            "relational_lifting": [d.get("relations", []) for d in (s.get("decompositions") or []) if d.get("relations")],
        }
        for s in struct_sorts
    ]

    sort_sizes_str = " × ".join(f"|S{i}|={len(sort_elems[sid])}" for i, sid in enumerate(sort_order))
    return {
        "mode": "compositional_workbench",
        "title": _sanitize_ui_text(title or f"Compositional Multi-Sort Carrier Explorer ({sort_sizes_str})"),
        "subtitle": f"{len(frontier_indices)} Pareto frontier candidate(s) ({len(selected_cands)} distinct signatures) | {len(sort_order)} sort(s) | {len(coupling_obs_out)} coupling obstruction class(es)",
        "route": audit_res["route"],
        "verified": bool(audit_res["verified"]),
        "cost_axes": rep.get("cost_axes", []),
        "frontier_count": len(frontier_indices),
        "total_candidate_count": len(raw_cands),
        "sort_order": sort_order,
        "operations": ops_out,
        "relations": rels_out,
        "structure": struct_summary,
        "candidates": selected_cands,
        "coupling_obstructions": coupling_obs_out,
        "obstructions": rep.get("obstructions") or [],
    }


# ---------------------------------------------------------------------------
# Payload Compiler 6: Guarded Multi-DAG & 3D Proofs (`guarded_3d_workbench`)
# ---------------------------------------------------------------------------

_3D_OPS = frozenset(
    {
        "lift",
        "paraboloid",
        "power_plane",
        "project_base",
        "project_xz",
        "project_line_base",
        "restrict_plane",
        "join3",
        "midpoint3",
        "join_plane",
        "meet_plane_plane",
        "meet_line_plane",
        "meet_line_line3",
        "perpendicular3",
        "project3",
    }
)
_3D_SORTS = frozenset({"Point3", "Line3", "Plane"})


def _fmt_guard_cells(guard: dict[str, Any], guard_names: list[str]) -> str:
    cells = guard.get("cells") or []
    if not guard_names:
        return "Unconditional (true)"
    if not cells:
        return "Empty (false)"
    clauses: list[str] = []
    for row in cells:
        lits = [name if bit else f"¬{name}" for name, bit in zip(guard_names, row)]
        clauses.append(" ∧ ".join(lits) if lits else "true")
    return " ∨ ".join(clauses)


def _compile_guarded_3d_proofs(raw: dict[str, Any], audit_res: dict[str, Any], title: str | None) -> dict[str, Any]:
    rep = audit_res["report"]
    inp = rep.get("input") or raw
    premises = dict(inp.get("premises") or {})
    for k, v in (inp.get("ambient_constants") or {}).items():
        premises[k] = v

    guard_vocab = inp.get("guard_vocabulary") or {}
    guard_names = list(guard_vocab.keys())
    cover_raw = rep.get("cover") or []
    supports = rep.get("supports") or {}
    branch_supports_raw = supports.get("branches") or []

    has_3d = int(inp.get("base_dimension", 2)) >= 3 or any(
        (p.get("sort") in _3D_SORTS) for p in premises.values() if isinstance(p, dict)
    )
    uses_paraboloid = False
    branches_out: list[dict[str, Any]] = []
    for idx, br in enumerate(cover_raw):
        dag = br.get("dag") or {"nodes": [], "outputs": {}}
        for nd in dag.get("nodes", []):
            op = nd.get("op")
            if op in _3D_OPS:
                has_3d = True
            if op == "paraboloid":
                uses_paraboloid = True
        bsup = branch_supports_raw[idx] if idx < len(branch_supports_raw) else {}
        branches_out.append(
            {
                "index": idx,
                "guard": br.get("guard") or {"cells": [[]]},
                "guard_text": _fmt_guard_cells(br.get("guard") or {}, guard_names),
                "dag": dag,
                "minimal_supports": bsup.get("minimal", []),
                "minimal_consistent": bsup.get("minimal_consistent", []),
                "support_rows": len(bsup.get("table") or []),
            }
        )

    glob_sup = supports.get("global") or {}
    status = str(rep.get("status", "UNKNOWN"))
    dim_tag = "3D Dimension-Lifting" if has_3d else "Guarded Planar Multi-DAG"
    return {
        "mode": "guarded_3d_workbench",
        "title": _sanitize_ui_text(title or f"{dim_tag} Visual Proof Workbench"),
        "subtitle": f"Status: {status} | {len(branches_out)} branch(es) | {len(guard_names)} guard atom(s) | {'3D rotatable projection' if has_3d else '2D guarded cover'}",
        "route": audit_res["route"],
        "verified": bool(audit_res["verified"]),
        "status": status,
        "has_3d": has_3d,
        "uses_paraboloid": uses_paraboloid,
        "base_dimension": int(inp.get("base_dimension", 2)),
        "parameters": list(inp.get("parameters") or []),
        "metric": inp.get("metric", [1, 0, 1]),
        "premises": premises,
        "guard_names": guard_names,
        "guard_vocabulary": guard_vocab,
        "policy": inp.get("policy") or {},
        "claim": inp.get("claim") or {},
        "branches": branches_out,
        "global_supports": {
            "minimal": glob_sup.get("minimal", []),
            "minimal_consistent": glob_sup.get("minimal_consistent", []),
            "support_rows": len(glob_sup.get("table") or []),
        },
        "search": rep.get("search") or {},
        "obstruction": rep.get("obstruction") or rep.get("counterexample"),
    }


# ---------------------------------------------------------------------------
# Payload Compiler 7: Task-Conditioned Carrier Synthesis (`task_carrier_workbench`)
# ---------------------------------------------------------------------------

def _compile_task_carrier_synthesis(raw: dict[str, Any], audit_res: dict[str, Any], title: str | None) -> dict[str, Any]:
    rep = audit_res["report"]
    subj = raw.get("subject") or {}
    elements = [str(e) for e in subj.get("elements", [])]
    n = len(elements)

    fam_domains_raw = (rep.get("enumeration") or {}).get("family_domains") or {}
    family_domains: dict[str, list[dict[str, Any]]] = {}
    for fname, pts in fam_domains_raw.items():
        dom_pts = []
        for p in pts:
            strs = [_rat_str(c) for c in p]
            floats = [_rat_float(c) for c in p]
            dom_pts.append({"exact": strs, "pos": _project_to_2d(floats)})
        family_domains[fname] = dom_pts

    candidates_out: list[dict[str, Any]] = []
    for c in rep.get("candidates") or []:
        fname = c["family"]
        dom = family_domains.get(fname) or []
        cmap = c.get("map") or []
        elem_pts = []
        for e_idx in range(n):
            d_idx = cmap[e_idx] if e_idx < len(cmap) else 0
            dp = dom[d_idx] if d_idx < len(dom) else {"exact": [str(e_idx), "0"], "pos": [float(e_idx), 0.0]}
            elem_pts.append(
                {
                    "index": e_idx,
                    "label": elements[e_idx],
                    "domain_index": d_idx,
                    "exact": dp["exact"],
                    "pos": dp["pos"],
                }
            )
        candidates_out.append(
            {
                "id": c["id"],
                "family": fname,
                "dimension": c.get("dimension", 0),
                "kernel": c.get("kernel", []),
                "preserved_operations": c.get("preserved_operations", []),
                "preserved_relations": c.get("preserved_relations", []),
                "absorbed_laws": c.get("absorbed_laws", []),
                "absorbed_law_tier": c.get("absorbed_law_tier", 0),
                "cue_warrant": bool(c.get("cue_warrant", True)),
                "points": elem_pts,
            }
        )

    links_out = [
        {
            "id": lk["id"],
            "left": lk["left"],
            "right": lk["right"],
            "kernel": lk.get("kernel", []),
            "forward": lk.get("forward", []),
            "backward": lk.get("backward", []),
            "dimension": lk.get("dimension", 0),
            "absorbed_laws": lk.get("absorbed_laws", []),
            "cue_warrant": bool(lk.get("cue_warrant", True)),
        }
        for lk in (rep.get("links") or [])
    ]

    evals_out = [
        {
            "id": ev["id"],
            "kind": ev.get("kind", "single"),
            "task": ev["task"],
            "profile": ev["profile"],
            "task_soundness": bool(ev.get("task_soundness", False)),
            "operational_soundness": bool(ev.get("operational_soundness", False)),
            "cue_warrant": bool(ev.get("cue_warrant", False)),
            "kernel_adequacy": bool(ev.get("kernel_adequacy", False)),
            "primitive_adequacy": bool(ev.get("primitive_adequacy", False)),
            "C_P": _rat_str(ev["C_P"]) if ev.get("C_P") is not None else "∞",
            "C_seq": _rat_str(ev["C_seq"]) if ev.get("C_seq") is not None else "∞",
            "dimension": ev.get("dimension", 0),
            "absorbed_laws": ev.get("absorbed_laws", []),
            "action_count": len(((ev.get("certificate_P") or {}).get("actions") or [])),
        }
        for ev in (rep.get("evaluations") or [])
    ]

    tasks_out = [
        {
            "name": t["name"],
            "arity": t.get("arity", 1),
            "table": t.get("table", []),
            "required_operations": t.get("required_operations", []),
            "required_relations": t.get("required_relations", []),
        }
        for t in (raw.get("tasks") or [])
    ]

    profiles_out = [
        {
            "name": p["name"],
            "weights": p.get("weights", {}),
            "sequential_weights": p.get("sequential_weights", {}),
            "switch_cost": _rat_str(p["switch_cost"]) if p.get("switch_cost") is not None else None,
            "coupling_cost": _rat_str(p["coupling_cost"]) if p.get("coupling_cost") is not None else None,
        }
        for p in (raw.get("profiles") or [])
    ]

    quotients_out = [
        {
            "tasks": q.get("tasks", []),
            "partition": q.get("partition", []),
            "blocks": q.get("blocks", []),
        }
        for q in (rep.get("quotients") or [])
    ]

    comparisons = rep.get("comparisons") or {}
    obstructions = rep.get("obstructions") or []
    briefs = rep.get("briefs") or []

    return {
        "mode": "task_carrier_workbench",
        "title": _sanitize_ui_text(title or f"Task-Conditioned Carrier & Modality Explorer (|A| = {n})"),
        "subtitle": f"{len(tasks_out)} task(s) | {len(profiles_out)} modality profile(s) | {len(candidates_out)} single & {len(links_out)} linked carrier(s)",
        "route": audit_res["route"],
        "verified": bool(audit_res["verified"]),
        "elements": elements,
        "tasks": tasks_out,
        "profiles": profiles_out,
        "quotients": quotients_out,
        "candidates": candidates_out,
        "links": links_out,
        "evaluations": evals_out,
        "frontiers": rep.get("frontiers") or [],
        "briefs": briefs,
        "comparisons": {
            "task_shifts": comparisons.get("task_shifts") or [],
            "modality_flips": comparisons.get("modality_flips") or [],
            "no_single_winner": comparisons.get("no_single_winner") or [],
        },
        "obstructions": obstructions,
    }


# ---------------------------------------------------------------------------
# Payload Compiler 8: Nonlinear Continuous Repair (`nonlinear_repair_workbench`)
# ---------------------------------------------------------------------------

def _compile_nonlinear_repair(raw: dict[str, Any], audit_res: dict[str, Any], title: str | None) -> dict[str, Any]:
    rep = audit_res["report"]
    variables = list(raw.get("variables") or ["x", "y"])
    dim = len(variables)
    certs = list(rep.get("certificates") or [])
    cert_by_id = {c["id"]: c for c in certs if isinstance(c, dict) and "id" in c}

    geom_cert = next((c for c in certs if c.get("rule") in ("quadratic_band", "quadratic_body")), None)
    geometry: dict[str, Any] | None = None
    if geom_cert is not None:
        is_body = geom_cert["rule"] == "quadratic_body"
        center_exact = [_rat_str(v) for v in geom_cert["center"]]
        center_num = [_rat_float(v) for v in geom_cert["center"]]
        mat_exact = [[_rat_str(x) for x in row] for row in geom_cert["matrix"]]
        mat_num = [[_rat_float(x) for x in row] for row in geom_cert["matrix"]]
        lower_exact = "0" if is_body else _rat_str(geom_cert.get("lower", "0"))
        upper_exact = "1" if is_body else _rat_str(geom_cert.get("upper", "1"))
        geometry = {
            "id": geom_cert["id"],
            "kind": "body" if is_body else "band",
            "center_exact": center_exact,
            "center": center_num,
            "matrix_exact": mat_exact,
            "matrix": mat_num,
            "lower_exact": lower_exact,
            "lower": _rat_float(lower_exact),
            "upper_exact": upper_exact,
            "upper": _rat_float(upper_exact),
        }

    radial_cert = next((c for c in certs if c.get("rule") == "radial_repair"), None)
    fibre_cert = next((c for c in certs if c.get("rule") == "fibre_repair"), None)
    view_cert = next((c for c in certs if c.get("rule") == "coordinate_view"), None)
    disc_cert = next((c for c in certs if c.get("rule") == "quadratic_discriminant"), None)
    target_cert = next((c for c in certs if c.get("rule") == "nested_target"), None)
    cue_repair_cert = next((c for c in certs if c.get("rule") == "cue_repair"), None)

    witnesses: list[dict[str, Any]] = []
    for c in certs:
        rule = c.get("rule")
        if rule == "candidate_retraction_failure" and c.get("point"):
            pt = c["point"]
            witnesses.append(
                {
                    "id": c["id"],
                    "kind": "candidate_failure",
                    "label": f"Jump: Candidate Retraction Failure ({', '.join(_rat_str(v) for v in pt)})",
                    "point": [_rat_float(v) for v in pt],
                    "exact": [_rat_str(v) for v in pt],
                    "detail": str(c.get("failure", "image_not_legal")),
                }
            )
        elif rule == "radial_fibre_failure" and c.get("first") and c.get("second"):
            p1, p2 = c["first"], c["second"]
            witnesses.append(
                {
                    "id": c["id"],
                    "kind": "fibre_failure_pair",
                    "label": f"Jump: Fibre-Failure Pair ({', '.join(_rat_str(v) for v in p1)}) vs ({', '.join(_rat_str(v) for v in p2)})",
                    "point": [_rat_float(v) for v in p2],
                    "pair_first": [_rat_float(v) for v in p1],
                    "pair_second": [_rat_float(v) for v in p2],
                    "exact_first": [_rat_str(v) for v in p1],
                    "exact_second": [_rat_str(v) for v in p2],
                }
            )
        elif rule == "cue_leak" and isinstance(c.get("point"), dict):
            pt_obj = c["point"]
            base = [_rat_float(v) for v in pt_obj.get("base", [0, 0])]
            direc = [_rat_float(v) for v in pt_obj.get("direction", [1, 0])]
            rad = max(0.0, _rat_float(pt_obj.get("radicand", 0)))
            scale = rad ** 0.5
            coord = [base[i] + scale * direc[i] for i in range(min(len(base), len(direc)))]
            witnesses.append(
                {
                    "id": c["id"],
                    "kind": "cue_leak",
                    "label": f"Jump: Affine Cue Leak (radicand={_rat_str(pt_obj.get('radicand', '0'))})",
                    "point": coord,
                    "exact": [f"{_rat_str(pt_obj['base'][i])} + √{_rat_str(pt_obj['radicand'])}·{_rat_str(pt_obj['direction'][i])}" for i in range(len(coord))],
                }
            )

    frontier_set = set(rep.get("frontier") or [])
    plans_out = [
        {
            "id": p["id"],
            "strategy": p.get("strategy", "plan"),
            "on_frontier": p["id"] in frontier_set,
            "retraction_rule": (cert_by_id.get(p.get("retraction")) or {}).get("rule"),
            "enrichment_rule": (cert_by_id.get(p.get("enrichment")) or {}).get("rule"),
            "cue_rule": (cert_by_id.get(p.get("cue")) or {}).get("rule"),
            "chart_rule": (cert_by_id.get(p.get("chart")) or {}).get("rule"),
            "cost": [_rat_str(x) for x in (p.get("cost") or [])],
        }
        for p in (rep.get("plans") or [])
    ]

    decisions_out = [
        {
            "name": name,
            "status": d.get("status", "UNKNOWN"),
            "reason": d.get("reason", ""),
            "certificates": d.get("certificates", []),
        }
        for name, d in (rep.get("decisions") or {}).items()
    ]

    obstructions_out = [
        c
        for c in certs
        if c.get("rule") in (
            "topological_no_retraction",
            "pl_no_retraction",
            "fibre_no_commuting_retraction",
            "sign_enrichment_no_retraction",
            "affine_cue_impossible",
            "grid_collision",
            "radial_fibre_failure",
            "candidate_retraction_failure",
        )
    ]

    decisions_summary = ", ".join(f"{d['name']}={d['status']}" for d in decisions_out)
    return {
        "mode": "nonlinear_repair_workbench",
        "title": _sanitize_ui_text(title or f"Nonlinear Continuous Repair Workbench ({', '.join(variables)})"),
        "subtitle": f"Status: {rep.get('status')} | {len(plans_out)} policy plan(s) | {decisions_summary}",
        "route": audit_res["route"],
        "verified": bool(audit_res["verified"]),
        "status": rep.get("status"),
        "variables": variables,
        "dimension": dim,
        "geometry": geometry,
        "radial": {
            "cut_dimension": radial_cert.get("cut_dimension"),
            "cut_cardinality": radial_cert.get("cut_cardinality"),
            "mu": _rat_str(radial_cert.get("mu", "1")),
            "Lambda": _rat_str(radial_cert.get("Lambda", "1")),
            "reach_lower_squared": _rat_str(radial_cert.get("reach_lower_squared", "1")),
            "safe_margin": _rat_str(radial_cert.get("safe_margin", "0")),
            "safe_margin_num": _rat_float(radial_cert.get("safe_margin", "0")),
        } if radial_cert else None,
        "fibre": {
            "cut_dimension": fibre_cert.get("cut_dimension"),
            "safe_margin": _rat_str(fibre_cert.get("safe_margin", "0")),
        } if fibre_cert else None,
        "view": {
            "coordinate": view_cert.get("coordinate", 0),
            "scale": _rat_float(view_cert.get("scale", "1")),
            "offset": _rat_float(view_cert.get("offset", "0")),
            "scale_exact": _rat_str(view_cert.get("scale", "1")),
            "offset_exact": _rat_str(view_cert.get("offset", "0")),
            "intervals": [[_rat_str(a), _rat_str(b)] for a, b in (disc_cert.get("intervals") or [])] if disc_cert else [],
            "intervals_num": [[_rat_float(a), _rat_float(b)] for a, b in (disc_cert.get("intervals") or [])] if disc_cert else [],
            "degenerate": bool(disc_cert.get("degenerate", False)) if disc_cert else False,
        } if view_cert else None,
        "cue": {
            "tau_exact": _rat_str(target_cert.get("tau", "1/4")) if target_cert else None,
            "tau": _rat_float(target_cert.get("tau", "1/4")) if target_cert else None,
            "degree": cue_repair_cert.get("degree") if cue_repair_cert else None,
            "changed": bool(cue_repair_cert.get("changed", False)) if cue_repair_cert else False,
            "polynomial": cue_repair_cert.get("polynomial") if cue_repair_cert else None,
        } if (target_cert or cue_repair_cert) else None,
        "raw_legal_eq": (raw.get("legal") or {}).get("eq") or [],
        "raw_ambient_ge": (raw.get("ambient") or {}).get("ge") or [],
        "witnesses": witnesses,
        "plans": plans_out,
        "decisions": decisions_out,
        "obstructions": obstructions_out,
        "certificates": certs,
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
  // MODE 5: COMPOSITIONAL MULTI-SORT COUPLED CARRIERS WORKBENCH
  // =========================================================================
  function mountCompositionalWorkbench(root, toolbar) {
    let candIdx = 0;
    const selectedBySort = {};
    for (const sid of DATA.sort_order || []) selectedBySort[sid] = 0;
    const crossOps = (DATA.operations || []).filter(op => op.cross);
    const activeOps = crossOps.length ? crossOps : (DATA.operations || []);
    let opIdx = 0;

    function getCand() { return (DATA.candidates || [])[candIdx] || null; }

    function evalOp(op, argsByPos) {
      if (!op || !op.table || !op.table.length) return null;
      const sortSizes = {};
      const c = getCand();
      if (c) {
        for (const sv of c.sorts || []) sortSizes[sv.id] = sv.size;
      }
      let flat = 0;
      for (let i = 0; i < (op.inputs || []).length; i++) {
        const sz = sortSizes[op.inputs[i]] || 1;
        flat = flat * sz + (argsByPos[i] || 0);
      }
      return flat >= 0 && flat < op.table.length ? op.table[flat] : null;
    }

    function render() {
      toolbar.innerHTML = "";
      root.innerHTML = "";
      const c = getCand();

      (DATA.candidates || []).forEach((cand, idx) => {
        toolbar.appendChild(el("button", {
          class: "btn" + (idx === candIdx ? " active" : ""),
          text: cand.label,
          onclick: () => { candIdx = idx; render(); },
        }));
      });

      if (activeOps.length > 1) {
        toolbar.appendChild(el("span", { style: "width:8px" }));
        activeOps.forEach((op, idx) => {
          toolbar.appendChild(el("button", {
            class: "btn small" + (idx === opIdx ? " active" : ""),
            text: `${op.cross ? "Cross" : "Op"}: ${op.id.slice(0, 8)}`,
            onclick: () => { opIdx = idx; render(); },
          }));
        });
      }

      const op = activeOps[opIdx] || null;
      const opArgs = op ? (op.inputs || []).map(sid => selectedBySort[sid] || 0) : [];
      const opOutIdx = op ? evalOp(op, opArgs) : null;
      const opOutSort = op ? op.output : null;
      const crossPlan = (c && op) ? (c.cross || []).find(cr => cr.id === op.id) : null;

      const W = 700, H = 430;
      const svg = svgEl("svg", { class: "stage", viewBox: `0 0 ${W} ${H}` });
      svg.appendChild(svgEl("defs", {}, [
        svgEl("marker", { id: "comp-arr", viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" }, [
          svgEl("path", { d: "M 0 1 L 10 5 L 0 9 z", fill: "#047857" }),
        ]),
        svgEl("marker", { id: "comp-link", viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" }, [
          svgEl("path", { d: "M 0 1 L 10 5 L 0 9 z", fill: "#1d4ed8" }),
        ]),
      ]));

      const sortCenters = {};
      if (c && c.sorts && c.sorts.length) {
        const ns = c.sorts.length;
        const padX = 16, gapX = 24;
        const panelW = (W - 2 * padX - gapX * (ns - 1)) / ns;
        const panelY = 26, panelH = H - 46;

        c.sorts.forEach((sv, sIdx) => {
          const px0 = padX + sIdx * (panelW + gapX);
          const py0 = panelY;
          svg.appendChild(svgEl("rect", {
            x: px0, y: py0, width: panelW, height: panelH, rx: 10,
            fill: "#fbfaf6", stroke: "#cbd5e1", "stroke-width": 1.4,
          }));
          svg.appendChild(svgEl("text", {
            x: px0 + 12, y: py0 + 20, "font-size": 12, "font-weight": "700", fill: "#0f172a",
            text: `Sort ${sIdx}: ${sv.id.slice(0, 10)} (${sv.primary_family}, ${sv.total_dim}D)`,
          }));

          const selIdx = selectedBySort[sv.id] || 0;
          const isOutSort = opOutSort === sv.id;
          const nodeXY = [];

          if (sv.primary_family === "permutation" && sv.elements.length && sv.elements[0].perm) {
            // Render selected permutation braid in upper half + clickable element chips below
            const selElem = sv.elements[selIdx] || sv.elements[0];
            const perm = selElem.perm || [];
            const deg = perm.length || 1;
            const yTop = py0 + 54, yBot = py0 + 190;
            const bx0 = px0 + 36, bw = Math.max(40, panelW - 72);
            const dx = deg > 1 ? bw / (deg - 1) : 0;
            for (let i = 0; i < deg; i++) {
              const tx = bx0 + i * dx;
              const bx = bx0 + (perm[i] || 0) * dx;
              const d = `M ${tx} ${yTop} C ${tx} ${(yTop + yBot) / 2}, ${bx} ${(yTop + yBot) / 2}, ${bx} ${yBot}`;
              svg.appendChild(svgEl("path", { d, fill: "none", stroke: "#1d4ed8", "stroke-width": 2.6, opacity: 0.85 }));
              svg.appendChild(svgEl("circle", { cx: tx, cy: yTop, r: 5, fill: "#fff", stroke: "#1d4ed8", "stroke-width": 2 }));
              svg.appendChild(svgEl("text", { x: tx, y: yTop - 9, "text-anchor": "middle", "font-size": 10.5, "font-family": "ui-monospace,monospace", text: String(i) }));
              svg.appendChild(svgEl("circle", { cx: bx, cy: yBot, r: 5, fill: "#1d4ed8" }));
              svg.appendChild(svgEl("text", { x: bx, y: yBot + 16, "text-anchor": "middle", "font-size": 10.5, "font-family": "ui-monospace,monospace", text: String(perm[i]) }));
            }
            const cols = Math.min(sv.elements.length, 4);
            const cellW = (panelW - 28) / Math.max(cols, 1);
            sv.elements.forEach((em, eIdx) => {
              const col = eIdx % cols;
              const row = Math.floor(eIdx / cols);
              const ex = px0 + 14 + (col + 0.5) * cellW;
              const ey = py0 + 242 + row * 48;
              nodeXY.push([ex, ey]);
            });
          } else {
            // Coordinate / Hasse / Simplex plot inside panel
            const xs = sv.elements.map(em => em.pos[0]);
            const ys = sv.elements.map(em => em.pos[1]);
            const xmin = Math.min(...xs), xmax = Math.max(...xs);
            const ymin = Math.min(...ys), ymax = Math.max(...ys);
            const xspan = Math.max(xmax - xmin, 1e-6);
            const yspan = Math.max(ymax - ymin, 1e-6);
            const padIn = 44;
            const innerW = Math.max(40, panelW - 2 * padIn);
            const innerH = Math.max(40, panelH - 86 - padIn);
            const flatY = (ymax - ymin) < 1e-6;
            const flatX = (xmax - xmin) < 1e-6;

            if (flatY && !flatX) {
              // 1D line axis
              const midY = py0 + 48 + innerH / 2;
              svg.appendChild(svgEl("line", { x1: px0 + padIn - 12, y1: midY, x2: px0 + panelW - padIn + 12, y2: midY, stroke: "#94a3b8", "stroke-width": 2 }));
              svg.appendChild(svgEl("text", { x: px0 + panelW / 2, y: midY + 42, "text-anchor": "middle", "font-size": 11, fill: "#64748b", text: "1D collinear carrier" }));
            }

            sv.elements.forEach((em, eIdx) => {
              const nx = flatX ? (px0 + panelW / 2) : (px0 + padIn + ((em.pos[0] - xmin) / xspan) * innerW);
              const ny = flatY ? (py0 + 48 + innerH / 2) : (py0 + panelH - padIn - ((em.pos[1] - ymin) / yspan) * innerH);
              nodeXY.push([nx, ny]);
            });

            // Hasse edges (boolean / birkhoff / chain_lattice)
            for (const [i, j] of sv.hasse_edges || []) {
              if (nodeXY[i] && nodeXY[j]) {
                svg.appendChild(svgEl("line", {
                  x1: nodeXY[i][0], y1: nodeXY[i][1], x2: nodeXY[j][0], y2: nodeXY[j][1],
                  stroke: "#cbd5e1", "stroke-width": 1.6,
                }));
              }
            }
            // Simplex edges for 2D affine 3-element cycle
            if (sv.primary_family === "affine" && sv.total_dim === 2 && nodeXY.length === 3) {
              const ptsStr = nodeXY.map(p => p.join(",")).join(" ");
              svg.appendChild(svgEl("polygon", {
                points: ptsStr, fill: "rgba(4,120,87,0.08)", stroke: "#047857", "stroke-width": 1.6, "stroke-dasharray": "4 3",
              }));
            }
          }

          // Highlight action arrow inside target sort (selected -> output)
          if (isOutSort && opOutIdx != null && nodeXY[selIdx] && nodeXY[opOutIdx] && selIdx !== opOutIdx) {
            const [x1, y1] = nodeXY[selIdx], [x2, y2] = nodeXY[opOutIdx];
            const mx = (x1 + x2) / 2, my = (y1 + y2) / 2 - 22;
            svg.appendChild(svgEl("path", {
              d: `M ${x1} ${y1} Q ${mx} ${my} ${x2} ${y2}`,
              fill: "none", stroke: "#047857", "stroke-width": 2.6, "marker-end": "url(#comp-arr)",
            }));
          }

          // Clickable element nodes
          sv.elements.forEach((em, eIdx) => {
            const [nx, ny] = nodeXY[eIdx] || [px0 + panelW / 2, py0 + panelH / 2];
            const isSel = eIdx === selIdx;
            const isOut = isOutSort && eIdx === opOutIdx;
            const g = svgEl("g", {
              style: "cursor:pointer",
              onclick: () => { selectedBySort[sv.id] = eIdx; render(); },
            });
            g.appendChild(svgEl("circle", {
              cx: nx, cy: ny, r: isOut ? 11 : (isSel ? 9.5 : 7),
              fill: isOut ? "#047857" : (isSel ? (sIdx === 0 ? "#1d4ed8" : "#b45309") : "#475569"),
              stroke: "#fff", "stroke-width": 2,
            }));
            g.appendChild(svgEl("text", {
              x: nx, y: ny - 12, "text-anchor": "middle", "font-size": 10, "font-family": "ui-monospace,monospace",
              fill: isOut ? "#047857" : (isSel ? "#0f172a" : "#334155"), "font-weight": (isSel || isOut) ? "700" : "500",
              text: sv.elements.length <= 16 ? `${em.label} ${em.coord_str}` : em.label,
            }));
            svg.appendChild(g);
          });

          sortCenters[sv.id] = nodeXY[selIdx] || [px0 + panelW / 2, py0 + panelH / 2];
        });

        // Cross-sort coupling bridge curve between active source & target sort elements
        if (op && op.cross && op.inputs.length >= 2 && sortCenters[op.inputs[0]] && sortCenters[op.output]) {
          const pA = sortCenters[op.inputs[0]];
          const pB = sortCenters[op.output];
          const coupled = Boolean(crossPlan && crossPlan.coupled);
          const midX = (pA[0] + pB[0]) / 2;
          const midY = Math.min(pA[1], pB[1]) - 36;
          svg.appendChild(svgEl("path", {
            d: `M ${pA[0]} ${pA[1]} Q ${midX} ${midY} ${pB[0]} ${pB[1]}`,
            fill: "none",
            stroke: coupled ? "#1d4ed8" : "#b91c1c",
            "stroke-width": 2.4,
            "stroke-dasharray": coupled ? "6 3" : "3 4",
            "marker-end": "url(#comp-link)",
          }));
          const planLbl = coupled
            ? `coupled: ${(crossPlan.components || []).map(cp => cp.kind).join("+")}`
            : "uncoupled (obstruction / fallback)";
          svg.appendChild(svgEl("text", {
            x: midX, y: Math.max(16, midY - 6), "text-anchor": "middle", "font-size": 11, "font-weight": "700",
            fill: coupled ? "#1d4ed8" : "#b91c1c",
            text: planLbl,
          }));
        }
      }

      // Interactive Element Selectors
      const ctrlBody = el("div", { class: "card-body" });
      if (c) {
        (c.sorts || []).forEach((sv, sIdx) => {
          const sel = el("select", {
            class: "btn small",
            onchange: ev => { selectedBySort[sv.id] = Number(ev.target.value); render(); },
          }, sv.elements.map((em, i) => {
            const opt = el("option", { value: i, text: `${em.label} ${em.coord_str}` });
            if (i === (selectedBySort[sv.id] || 0)) opt.selected = true;
            return opt;
          }));
          ctrlBody.appendChild(el("label", { style: "display:inline-flex;align-items:center;gap:6px;margin-right:12px;margin-bottom:6px;font-size:0.82rem" }, [`Sort ${sIdx}:`, sel]));
        });
        if (op && opOutIdx != null) {
          const outSv = (c.sorts || []).find(sv => sv.id === op.output);
          const outEm = outSv && outSv.elements[opOutIdx];
          const argStr = opArgs.map((aIdx, k) => {
            const sv = (c.sorts || []).find(s => s.id === op.inputs[k]);
            return sv && sv.elements[aIdx] ? sv.elements[aIdx].label : String(aIdx);
          }).join(", ");
          ctrlBody.appendChild(el("div", {
            class: "mono",
            style: "margin-top:6px;color:var(--ok);font-weight:600;font-size:0.84rem",
            text: `${op.id}(${argStr}) = ${outEm ? `${outEm.label} → ${outEm.coord_str}` : opOutIdx}`,
          }));
        }
      }

      const leftCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [
            el("h2", { text: c ? `Multi-Sort Coupled Stage — ${c.label}` : "Compositional Carrier Stage" }),
            c ? el("span", { class: "badge " + (c.coupled_count > 0 ? "ok" : "warn"), text: c.coupled_count > 0 ? `${c.coupled_count} Native Coupling(s)` : "Factor-Local Only" }) : null,
          ]),
          el("div", { class: "svg-wrap" }, [svg]),
        ]),
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Live Cross-Sort Operation & Element Explorer" })]),
          ctrlBody,
        ]),
      ]);

      // Right Column: Cost / SI Factorization Ledger + Coupling Obstructions
      const costPairs = (DATA.cost_axes || []).map((ax, i) => `${ax}=${c && c.cost ? c.cost[i] : "—"}`);
      const rightCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Pareto Cost, SI & Relational-Lifting Ledger" })]),
          el("div", { class: "card-body" }, [
            el("div", { class: "kv" }, [
              el("div", { class: "k", text: "Frontier Size" }), el("div", { class: "v", text: `${DATA.frontier_count} / ${DATA.total_candidate_count} total` }),
              el("div", { class: "k", text: "Active Cost" }), el("div", { class: "v", text: costPairs.join(", ") || JSON.stringify(c ? c.cost : []) }),
              el("div", { class: "k", text: "Grammar" }), el("div", { class: "v", text: c ? (c.grammar || []).join(", ") : "—" }),
              ...(c && c.cross ? c.cross.map(cr => [
                el("div", { class: "k", text: `Cross ${cr.id.slice(0, 8)}` }),
                el("div", { class: "v", text: cr.coupled ? JSON.stringify(cr.components) : "uncoupled (null plan)" }),
              ]).flat() : []),
              ...(DATA.structure || []).map((st, idx) => [
                el("div", { class: "k", text: `Sort ${idx} SI` }),
                el("div", { class: "v", text: `|S|=${st.size}, ${st.si_count} SI / ${st.congruence_count} cong., ${st.direct_decompositions} direct decomp.` }),
              ]).flat(),
            ]),
          ]),
        ]),
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: `Coupling & Factor Obstructions (${(DATA.coupling_obstructions || []).length + (DATA.obstructions || []).length})` })]),
          el("div", { class: "card-body" }, [
            ((DATA.coupling_obstructions || []).length + (DATA.obstructions || []).length)
              ? el("ul", { style: "margin:0;padding-left:18px;font-size:0.82rem" }, [
                  ...(DATA.coupling_obstructions || []).map(o => el("li", {
                    class: "mono",
                    style: "margin-bottom:5px;color:var(--bad)",
                    text: `${o.kind} on ${o.op_id.slice(0, 8)}${o.cycle ? ` (cycle ${JSON.stringify(o.cycle)})` : ""} — ${o.scope}`,
                  })),
                  ...(DATA.obstructions || []).map(o => el("li", { class: "mono", text: JSON.stringify(o) })),
                ])
              : el("div", { class: "ok-note", text: "No coupling obstructions on this multi-sort specification." }),
          ]),
        ]),
      ]);

      root.appendChild(leftCol);
      root.appendChild(rightCol);
    }

    render();
  }

  // =========================================================================
  // MODE 6: GUARDED MULTI-DAG & 3D DIMENSION-LIFTING PROOF WORKBENCH
  // =========================================================================
  function evalGuardPred(pred, params, premObjs) {
    if (typeof pred === "boolean") return pred;
    if (!pred || typeof pred !== "object") return true;
    const op = pred.op;
    if (op === "and") return (pred.args || []).every(a => evalGuardPred(a, params, premObjs));
    if (op === "or") return (pred.args || []).some(a => evalGuardPred(a, params, premObjs));
    if (op === "not") return !evalGuardPred((pred.args || [])[0], params, premObjs);
    if (op === "implies") return !evalGuardPred(pred.args[0], params, premObjs) || evalGuardPred(pred.args[1], params, premObjs);
    const evalS = raw => {
      if (Array.isArray(raw) && (raw[0] === "coord" || raw[0] === "coord3")) {
        const obj = premObjs[raw[1]];
        return obj ? (obj.data[raw[2]] ?? 0) : 0;
      }
      if (Array.isArray(raw) && raw[0] === "pow") return Math.pow(evalS(raw[1]), evalS(raw[2]));
      return evalParamScalar(raw, params);
    };
    const diff = evalS(pred.lhs) - evalS(pred.rhs);
    const eps = 1e-6;
    if (op === "=") return Math.abs(diff) <= eps;
    if (op === "!=") return Math.abs(diff) > eps;
    if (op === "<") return diff < -eps;
    if (op === "<=") return diff <= eps;
    if (op === ">") return diff > eps;
    if (op === ">=") return diff >= -eps;
    return true;
  }

  function evalGuardedBranch(branch, params) {
    const g00 = evalParamScalar(DATA.metric[0], params);
    const g01 = evalParamScalar(DATA.metric[1], params);
    const g11 = evalParamScalar(DATA.metric[2], params);
    const dot2 = (a, b) => g00 * a[0] * b[0] + g01 * (a[0] * b[1] + a[1] * b[0]) + g11 * a[1] * b[1];
    const quad2 = (a, b) => dot2([a[0] - b[0], a[1] - b[1]], [a[0] - b[0], a[1] - b[1]]);
    const dot3 = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    const cross3 = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    const sub3 = (a, b) => [b[0] - a[0], b[1] - a[1], b[2] - a[2]];

    const premObjs = {};
    for (const [name, pdef] of Object.entries(DATA.premises || {})) {
      if (pdef.sort === "Point" || pdef.sort === "Point3") {
        premObjs[name] = { sort: pdef.sort, data: pdef.coordinates.map(e => evalParamScalar(e, params)) };
      } else if (pdef.sort === "Line" || pdef.sort === "Plane" || pdef.sort === "Conic") {
        premObjs[name] = { sort: pdef.sort, data: pdef.coefficients.map(e => evalParamScalar(e, params)) };
      } else if (pdef.sort === "Circle") {
        const ctr = pdef.center.map(e => evalParamScalar(e, params));
        premObjs[name] = { sort: "Circle", data: [ctr[0], ctr[1], evalParamScalar(pdef.radius_squared, params)] };
      } else if (pdef.sort === "Line3") {
        const pt = pdef.point.map(e => evalParamScalar(e, params));
        const dr = pdef.direction.map(e => evalParamScalar(e, params));
        premObjs[name] = { sort: "Line3", data: pt.concat(dr) };
      }
    }

    const nodes = (branch && branch.dag && branch.dag.nodes) || [];
    const env = {};
    const evaluated = [];
    for (const nd of nodes) {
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
              const r = (a * args[0].data[0] + b * args[0].data[1] + c) / den;
              const ft = [args[0].data[0] - r * nrm[0], args[0].data[1] - r * nrm[1]];
              obj = { sort: "Point", data: op === "project" ? ft : [2 * ft[0] - args[0].data[0], 2 * ft[1] - args[0].data[1]] };
            }
          } else if (op === "circle") {
            obj = { sort: "Circle", data: [args[0].data[0], args[0].data[1], quad2(args[0].data, args[1].data)] };
          } else if (op === "lift" || op === "paraboloid") {
            const p = args[0].data;
            obj = { sort: "Point3", data: [p[0], p[1], op === "lift" ? 0 : dot2(p, p)] };
          } else if (op === "power_plane") {
            const [cx, cy, r2] = args[0].data;
            obj = { sort: "Plane", data: [-2 * (g00 * cx + g01 * cy), -2 * (g01 * cx + g11 * cy), 1, dot2([cx, cy], [cx, cy]) - r2] };
          } else if (op === "project_base" || op === "project_xz") {
            const [x, y, z] = args[0].data;
            obj = { sort: "Point", data: [x, op === "project_base" ? y : z] };
          } else if (op === "project_line_base") {
            const [x, y, , u, v] = args[0].data;
            if (u * u + v * v < 1e-12) degen = true;
            else obj = { sort: "Line", data: [-v, u, v * x - u * y] };
          } else if (op === "restrict_plane") {
            const [a, b, , d] = args[0].data;
            if (a * a + b * b < 1e-12) degen = true;
            else obj = { sort: "Line", data: [a, b, d] };
          } else if (op === "join3") {
            const dr = sub3(args[0].data, args[1].data);
            if (dot3(dr, dr) < 1e-12) degen = true;
            else obj = { sort: "Line3", data: args[0].data.concat(dr) };
          } else if (op === "midpoint3") {
            obj = { sort: "Point3", data: [0, 1, 2].map(k => 0.5 * (args[0].data[k] + args[1].data[k])) };
          } else if (op === "join_plane") {
            const n = cross3(sub3(args[0].data, args[1].data), sub3(args[0].data, args[2].data));
            if (dot3(n, n) < 1e-12) degen = true;
            else obj = { sort: "Plane", data: n.concat([-dot3(n, args[0].data)]) };
          } else if (op === "meet_plane_plane") {
            const p1 = args[0].data, p2 = args[1].data;
            const n = p1.slice(0, 3), m = p2.slice(0, 3);
            const dr = cross3(n, m);
            const dd = dot3(dr, dr);
            if (dd < 1e-12) degen = true;
            else {
              const vec = [p2[3] * n[0] - p1[3] * m[0], p2[3] * n[1] - p1[3] * m[1], p2[3] * n[2] - p1[3] * m[2]];
              const base = cross3(vec, dr).map(v => v / dd);
              obj = { sort: "Line3", data: base.concat(dr) };
            }
          } else if (op === "meet_line_plane") {
            const ln = args[0].data, pl = args[1].data;
            const b0 = ln.slice(0, 3), dr = ln.slice(3, 6), n = pl.slice(0, 3);
            const den = dot3(n, dr);
            if (Math.abs(den) < 1e-12) degen = true;
            else {
              const s = -(dot3(n, b0) + pl[3]) / den;
              obj = { sort: "Point3", data: [0, 1, 2].map(k => b0[k] + s * dr[k]) };
            }
          } else if (op === "meet_line_line3") {
            const l1 = args[0].data, l2 = args[1].data;
            const o1 = l1.slice(0, 3), u = l1.slice(3, 6), v = l2.slice(3, 6);
            const off = sub3(o1, l2.slice(0, 3));
            const n = cross3(u, v);
            const nn = dot3(n, n);
            if (nn < 1e-12) degen = true;
            else {
              const s = dot3(cross3(off, v), n) / nn;
              obj = { sort: "Point3", data: [0, 1, 2].map(k => o1[k] + s * u[k]) };
            }
          } else if (op === "perpendicular3" || op === "project3") {
            const p = args[0].data, pl = args[1].data, n = pl.slice(0, 3);
            const nn = dot3(n, n);
            if (nn < 1e-12) degen = true;
            else if (op === "perpendicular3") obj = { sort: "Line3", data: p.concat(n) };
            else {
              const r = (dot3(n, p) + pl[3]) / nn;
              obj = { sort: "Point3", data: [0, 1, 2].map(k => p[k] - r * n[k]) };
            }
          }
        }
      }
      env[nd.id] = obj;
      evaluated.push({ node: nd, obj, degen });
    }
    return { premObjs, env, evaluated };
  }

  function mountGuarded3dWorkbench(root, toolbar) {
    const params = {};
    for (const p of DATA.parameters || []) params[p] = 1.0;
    let branchIdx = 0;
    let autoBranch = true;
    let view3d = Boolean(DATA.has_3d);
    let az = 0.65, elev = 0.42;
    let draggingOrbit = false, dragStart = null;

    function branchMatches(br, premObjs) {
      const names = DATA.guard_names || [];
      const cells = (br.guard && br.guard.cells) || [];
      if (!names.length) return cells.length > 0;
      const bits = names.map(nm => evalGuardPred(DATA.guard_vocabulary[nm], params, premObjs));
      return cells.some(row => row.every((b, i) => b === bits[i]));
    }

    function render() {
      toolbar.innerHTML = "";
      root.innerHTML = "";
      const branches = DATA.branches || [];
      const probePrem = evalGuardedBranch(branches[0] || null, params).premObjs;
      const matchFlags = branches.map(br => branchMatches(br, probePrem));
      if (autoBranch) {
        const active = matchFlags.indexOf(true);
        if (active >= 0) branchIdx = active;
      }
      const br = branches[branchIdx] || null;

      // Branch switcher buttons
      branches.forEach((b, idx) => {
        const isAct = matchFlags[idx];
        toolbar.appendChild(el("button", {
          class: "btn" + (idx === branchIdx ? " active" : ""),
          text: `Branch ${idx}: ${b.guard_text}` + (isAct ? " [ACTIVE]" : ""),
          onclick: () => { autoBranch = false; branchIdx = idx; render(); },
        }));
      });

      if (branches.length > 1) {
        toolbar.appendChild(el("button", {
          class: "btn small" + (autoBranch ? " active" : ""),
          text: "Auto-Sync Guard",
          onclick: () => { autoBranch = !autoBranch; render(); },
        }));
      }

      if (DATA.has_3d) {
        toolbar.appendChild(el("button", {
          class: "btn small" + (view3d ? " active" : ""),
          text: view3d ? "3D Orbit View" : "2D Base View",
          onclick: () => { view3d = !view3d; render(); },
        }));
        toolbar.appendChild(el("button", {
          class: "btn small",
          text: "Reset 3D Angle",
          onclick: () => { az = 0.65; elev = 0.42; render(); },
        }));
      }

      // Live parameter sliders
      for (const p of DATA.parameters || []) {
        toolbar.appendChild(el("span", { class: "mono", style: "margin-left:8px;font-size:0.82rem", text: `${p} = ${fmtNum(params[p])}` }));
        toolbar.appendChild(el("input", {
          type: "range", min: -2.5, max: 2.5, step: 0.1, value: params[p], style: "width:120px",
          oninput: ev => { params[p] = Number(ev.target.value); render(); },
        }));
        toolbar.appendChild(el("button", {
          class: "btn small",
          text: `${p}=0`,
          onclick: () => { params[p] = 0; render(); },
        }));
      }

      const { evaluated } = evalGuardedBranch(br, params);
      const outIds = new Set(Object.values((br && br.dag && br.dag.outputs) || {}));
      const outNames = {};
      for (const [k, v] of Object.entries((br && br.dag && br.dag.outputs) || {})) outNames[v] = k;

      const W = 620, H = 440;
      const svg = svgEl("svg", {
        class: "stage",
        viewBox: `0 0 ${W} ${H}`,
        style: view3d ? "touch-action:none;cursor:grab" : "",
      });

      if (view3d && DATA.has_3d) {
        // 3D Orthographic Projection
        const ca = Math.cos(az), sa = Math.sin(az), ce = Math.cos(elev), se = Math.sin(elev);
        const proj3 = (x, y, z) => {
          const rx = x * ca - y * sa;
          const ry = x * sa + y * ca;
          return [rx, ry * se + z * ce];
        };

        // Gather 3D bounds
        const pts3 = [[-2, -2, 0], [2, 2, 0], [0, 0, 2.5]];
        for (const item of evaluated) {
          if (!item.obj) continue;
          if (item.obj.sort === "Point") pts3.push([item.obj.data[0], item.obj.data[1], 0]);
          else if (item.obj.sort === "Point3") pts3.push(item.obj.data);
          else if (item.obj.sort === "Circle") {
            const [cx0, cy0, r2] = item.obj.data;
            const r = Math.sqrt(Math.max(0, r2));
            pts3.push([cx0 - r, cy0 - r, 0], [cx0 + r, cy0 + r, 0]);
          }
        }
        const uv = pts3.map(p => proj3(p[0], p[1], p[2]));
        const us = uv.map(p => p[0]), vs = uv.map(p => p[1]);
        const umin = Math.min(...us), umax = Math.max(...us);
        const vmin = Math.min(...vs), vmax = Math.max(...vs);
        const span = Math.max(umax - umin, vmax - vmin, 3.0) * 1.25;
        const uc = (umin + umax) / 2, vc = (vmin + vmax) / 2;
        const scale = Math.min(W, H) / span;
        const toSvg = (x, y, z) => {
          const [u, v] = proj3(x, y, z);
          return [W / 2 + (u - uc) * scale, H / 2 - (v - vc) * scale];
        };

        // Base z=0 reference grid
        for (let g = -2; g <= 2; g++) {
          const a = toSvg(g, -2, 0), b = toSvg(g, 2, 0);
          svg.appendChild(svgEl("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: "#e2e8f0", "stroke-width": 1 }));
          const c0 = toSvg(-2, g, 0), d0 = toSvg(2, g, 0);
          svg.appendChild(svgEl("line", { x1: c0[0], y1: c0[1], x2: d0[0], y2: d0[1], stroke: "#e2e8f0", "stroke-width": 1 }));
        }
        // Coordinate axes (x, y, z)
        const orig = toSvg(0, 0, 0);
        [["x", [2.4, 0, 0], "#94a3b8"], ["y", [0, 2.4, 0], "#94a3b8"], ["z", [0, 0, 2.8], "#64748b"]].forEach(([lbl, end, col]) => {
          const p = toSvg(end[0], end[1], end[2]);
          svg.appendChild(svgEl("line", { x1: orig[0], y1: orig[1], x2: p[0], y2: p[1], stroke: col, "stroke-width": 1.4 }));
          svg.appendChild(svgEl("text", { x: p[0] + 5, y: p[1], "font-size": 11, fill: col, "font-family": "ui-monospace,monospace", text: lbl }));
        });

        // Subtle paraboloid wireframe z = x^2 + y^2 when paraboloid constructor is used
        if (DATA.uses_paraboloid) {
          for (const y0 of [-1.2, 0, 1.2]) {
            const pts = [];
            for (let k = -16; k <= 16; k++) {
              const x0 = k * 0.125;
              pts.push(toSvg(x0, y0, x0 * x0 + y0 * y0).join(","));
            }
            svg.appendChild(svgEl("polyline", { points: pts.join(" "), fill: "none", stroke: y0 === 0 ? "rgba(29,78,216,0.45)" : "rgba(148,163,184,0.35)", "stroke-width": y0 === 0 ? 1.8 : 1 }));
          }
          for (const x0 of [-1.2, 0, 1.2]) {
            const pts = [];
            for (let k = -16; k <= 16; k++) {
              const y0 = k * 0.125;
              pts.push(toSvg(x0, y0, x0 * x0 + y0 * y0).join(","));
            }
            svg.appendChild(svgEl("polyline", { points: pts.join(" "), fill: "none", stroke: "rgba(148,163,184,0.3)", "stroke-width": 1 }));
          }
        }

        // Draw Planes, Circles, Lines, Line3
        for (const item of evaluated) {
          if (!item.obj) continue;
          const isOut = outIds.has(item.node.id);
          if (item.obj.sort === "Plane") {
            const [a, b, c0, d0] = item.obj.data;
            if (Math.abs(c0) > 1e-6) {
              const corners = [[-1.6, -1.6], [1.6, -1.6], [1.6, 1.6], [-1.6, 1.6]].map(([x, y]) => toSvg(x, y, -(a * x + b * y + d0) / c0).join(","));
              svg.appendChild(svgEl("polygon", { points: corners.join(" "), fill: "rgba(59,130,246,0.12)", stroke: "#3b82f6", "stroke-width": 1.3 }));
            }
          } else if (item.obj.sort === "Circle") {
            const [cx0, cy0, r2] = item.obj.data;
            if (r2 >= 0) {
              const r = Math.sqrt(r2);
              const pts = [];
              for (let k = 0; k <= 40; k++) {
                const th = (2 * Math.PI * k) / 40;
                pts.push(toSvg(cx0 + r * Math.cos(th), cy0 + r * Math.sin(th), 0).join(","));
              }
              svg.appendChild(svgEl("polyline", { points: pts.join(" "), fill: "none", stroke: "#3b82f6", "stroke-width": 1.6 }));
            }
          } else if (item.obj.sort === "Line3") {
            const [x, y, z, u, v, w] = item.obj.data;
            const nrm = Math.hypot(u, v, w) || 1;
            const p1 = toSvg(x - (2.4 * u) / nrm, y - (2.4 * v) / nrm, z - (2.4 * w) / nrm);
            const p2 = toSvg(x + (2.4 * u) / nrm, y + (2.4 * v) / nrm, z + (2.4 * w) / nrm);
            svg.appendChild(svgEl("line", { x1: p1[0], y1: p1[1], x2: p2[0], y2: p2[1], stroke: isOut ? "#047857" : "#b45309", "stroke-width": isOut ? 2.8 : 2 }));
          } else if (item.obj.sort === "Line") {
            const [a, b, c0] = item.obj.data;
            let p1, p2;
            if (Math.abs(b) >= Math.abs(a)) {
              p1 = toSvg(-2.2, (-a * -2.2 - c0) / b, 0);
              p2 = toSvg(2.2, (-a * 2.2 - c0) / b, 0);
            } else {
              p1 = toSvg((-b * -2.2 - c0) / a, -2.2, 0);
              p2 = toSvg((-b * 2.2 - c0) / a, 2.2, 0);
            }
            svg.appendChild(svgEl("line", { x1: p1[0], y1: p1[1], x2: p2[0], y2: p2[1], stroke: isOut ? "#047857" : "#64748b", "stroke-width": isOut ? 2.6 : 1.7 }));
          }
        }

        // Draw Points & Point3 (with vertical lift stems!)
        for (const item of evaluated) {
          if (!item.obj) continue;
          const isPrem = Boolean(item.node.premise);
          const isOut = outIds.has(item.node.id);
          const lbl = isPrem ? item.node.premise : (outNames[item.node.id] || item.node.id);
          if (item.obj.sort === "Point3") {
            const [x, y, z] = item.obj.data;
            const base = toSvg(x, y, 0);
            const p = toSvg(x, y, z);
            svg.appendChild(svgEl("line", { x1: base[0], y1: base[1], x2: p[0], y2: p[1], stroke: "#b45309", "stroke-width": 1.6, "stroke-dasharray": "4 3" }));
            svg.appendChild(svgEl("circle", { cx: p[0], cy: p[1], r: isOut ? 8.5 : 7, fill: isOut ? "#047857" : "#b45309", stroke: "#fff", "stroke-width": 2 }));
            svg.appendChild(svgEl("text", { x: p[0] + 10, y: p[1] - 7, "font-size": 11, "font-weight": "700", "font-family": "ui-monospace,monospace", fill: isOut ? "#047857" : "#b45309", text: `${lbl} (${fmtNum(x)},${fmtNum(y)},${fmtNum(z)})` }));
          } else if (item.obj.sort === "Point") {
            const [x, y] = item.obj.data;
            // If produced by project_xz, place on the (x, 0, z) vertical graph plane for visual clarity!
            const p = item.node.op === "project_xz" ? toSvg(x, 0, y) : toSvg(x, y, 0);
            svg.appendChild(svgEl("circle", { cx: p[0], cy: p[1], r: isOut ? 8.5 : 7, fill: isPrem ? "#1d4ed8" : (isOut ? "#047857" : "#64748b"), stroke: "#fff", "stroke-width": 2 }));
            svg.appendChild(svgEl("text", { x: p[0] + 10, y: p[1] + 14, "font-size": 11, "font-weight": "700", "font-family": "ui-monospace,monospace", fill: isPrem ? "#1d4ed8" : (isOut ? "#047857" : "#475569"), text: `${lbl} (${fmtNum(x)},${fmtNum(y)})` }));
          }
        }

        svg.addEventListener("pointerdown", ev => {
          draggingOrbit = true;
          dragStart = [ev.clientX, ev.clientY, az, elev];
          if (svg.setPointerCapture) svg.setPointerCapture(ev.pointerId);
        });
        svg.addEventListener("pointermove", ev => {
          if (!draggingOrbit || !dragStart) return;
          az = dragStart[2] + (ev.clientX - dragStart[0]) * 0.01;
          elev = Math.max(-1.2, Math.min(1.4, dragStart[3] + (ev.clientY - dragStart[1]) * 0.01));
          render();
        });
        svg.addEventListener("pointerup", () => { draggingOrbit = false; dragStart = null; });
      } else {
        // 2D Planar View for Guarded Proofs
        const pts = [[0, 0]];
        for (const item of evaluated) {
          if (item.obj && item.obj.sort === "Point") pts.push(item.obj.data);
          if (item.obj && item.obj.sort === "Point3") pts.push([item.obj.data[0], item.obj.data[1]]);
        }
        const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
        const cx = (Math.min(...xs) + Math.max(...xs)) / 2;
        const cy = (Math.min(...ys) + Math.max(...ys)) / 2;
        const span = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys), 3.2) * 1.45;
        const scale = Math.min(W, H) / span;
        const sx = x => W / 2 + (x - cx) * scale;
        const sy = y => H / 2 - (y - cy) * scale;

        svg.appendChild(svgEl("line", { x1: 0, y1: sy(0), x2: W, y2: sy(0), stroke: "#e2e8f0" }));
        svg.appendChild(svgEl("line", { x1: sx(0), y1: 0, x2: sx(0), y2: H, stroke: "#e2e8f0" }));

        for (const item of evaluated) {
          if (!item.obj) continue;
          const isOut = outIds.has(item.node.id);
          if (item.obj.sort === "Line") {
            const [a, b, c0] = item.obj.data;
            let p1, p2;
            if (Math.abs(b) >= Math.abs(a)) {
              const x1 = cx - span, x2 = cx + span;
              p1 = [x1, (-a * x1 - c0) / b];
              p2 = [x2, (-a * x2 - c0) / b];
            } else {
              const y1 = cy - span, y2 = cy + span;
              p1 = [(-b * y1 - c0) / a, y1];
              p2 = [(-b * y2 - c0) / a, y2];
            }
            svg.appendChild(svgEl("line", {
              x1: sx(p1[0]), y1: sy(p1[1]), x2: sx(p2[0]), y2: sy(p2[1]),
              stroke: isOut ? "#047857" : "#64748b", "stroke-width": isOut ? 2.6 : 1.8,
            }));
          } else if (item.obj.sort === "Circle" && item.obj.data[2] >= 0) {
            svg.appendChild(svgEl("circle", {
              cx: sx(item.obj.data[0]), cy: sy(item.obj.data[1]), r: Math.sqrt(item.obj.data[2]) * scale,
              fill: "rgba(29,78,216,0.04)", stroke: "#3b82f6", "stroke-width": 1.6,
            }));
          }
        }
        for (const item of evaluated) {
          if (!item.obj || (item.obj.sort !== "Point" && item.obj.sort !== "Point3")) continue;
          const [x, y] = item.obj.data;
          const isPrem = Boolean(item.node.premise);
          const isOut = outIds.has(item.node.id);
          const lbl = isPrem ? item.node.premise : (outNames[item.node.id] || item.node.id);
          svg.appendChild(svgEl("circle", {
            cx: sx(x), cy: sy(y), r: isOut ? 8.5 : 7,
            fill: isPrem ? "#1d4ed8" : (isOut ? "#047857" : "#b45309"),
            stroke: "#fff", "stroke-width": 2,
          }));
          svg.appendChild(svgEl("text", {
            x: sx(x) + 11, y: sy(y) - 8, "font-size": 12, "font-weight": "700", "font-family": "ui-monospace,monospace",
            fill: isPrem ? "#1d4ed8" : (isOut ? "#047857" : "#b45309"),
            text: `${lbl} (${fmtNum(x)}, ${fmtNum(y)})`,
          }));
        }
      }

      const leftCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [
            el("h2", { text: (view3d && DATA.has_3d) ? `3D Orthographic Projection (drag to rotate — az=${fmtNum(az)}, el=${fmtNum(elev)})` : `Guarded Branch Canvas — Branch ${branchIdx}` }),
            el("span", { class: "badge " + (DATA.status === "PROVED" ? "ok" : "warn"), text: DATA.status }),
          ]),
          el("div", { class: "svg-wrap" }, [svg]),
        ]),
      ]);

      const stepRows = evaluated.map(item => {
        const nd = item.node;
        const expr = nd.premise ? `premise ${nd.premise}` : `${nd.op}(${(nd.args || []).join(", ")})` + (nd.option ? ` [${nd.option}]` : "");
        const valStr = item.degen ? "DEGENERATE" : (item.obj ? `${item.obj.sort} (${item.obj.data.map(fmtNum).join(", ")})` : "—");
        return el("tr", {}, [
          el("td", { class: "mono", text: nd.id }),
          el("td", { class: "mono", text: expr }),
          el("td", { class: "mono", style: item.degen ? "color:var(--bad)" : "", text: valStr }),
        ]);
      });

      const rightCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [
            el("h2", { text: br ? `Branch ${branchIdx} Guard & DAG Steps` : "No Proof Cover Emitted" }),
            br ? el("span", { class: "badge " + (matchFlags[branchIdx] ? "ok" : "info"), text: br.guard_text }) : null,
          ]),
          el("div", { class: "card-body" }, [
            stepRows.length
              ? el("table", { class: "table-mini" }, [
                  el("thead", {}, [el("tr", {}, [el("th", { text: "Node" }), el("th", { text: "Constructor" }), el("th", { text: "Live Value" })])]),
                  el("tbody", {}, stepRows),
                ])
              : el("div", { class: "muted", text: DATA.obstruction ? JSON.stringify(DATA.obstruction) : "No DAG nodes." }),
          ]),
        ]),
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Branch-Local vs. Global Minimal Axiom Supports" })]),
          el("div", { class: "card-body" }, [
            el("div", { class: "kv" }, [
              el("div", { class: "k", text: "Global Minimal Supports" }),
              el("div", { class: "v", text: JSON.stringify((DATA.global_supports && DATA.global_supports.minimal) || []) }),
              ...(branches.map((b, idx) => [
                el("div", { class: "k", text: `Branch ${idx} Minimal` }),
                el("div", { class: "v", text: `${JSON.stringify(b.minimal_supports)} (guard: ${b.guard_text})` }),
              ]).flat()),
              el("div", { class: "k", text: "Policy Constructors" }),
              el("div", { class: "v", text: ((DATA.policy && DATA.policy.constructors) || []).join(", ") || "—" }),
              el("div", { class: "k", text: "Search Stats" }),
              el("div", { class: "v", text: `generated=${DATA.search.generated ?? 0}, retained=${DATA.search.retained ?? 0}, checks=${DATA.search.checks ?? 0}` }),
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
  // MODE 7: TASK-CONDITIONED CARRIER SYNTHESIS & MODALITY SWITCHER WORKBENCH
  // =========================================================================
  function mountTaskCarrierWorkbench(root, toolbar) {
    const tasks = DATA.tasks || [];
    const profiles = DATA.profiles || [];
    const candsById = new Map((DATA.candidates || []).map(c => [c.id, c]));
    const linksById = new Map((DATA.links || []).map(l => [l.id, l]));

    let taskIdx = 0; // -1 means Multi-Task Brief mode
    let profIdx = 0;
    let activeCarrierId = null;
    let selElemIdx = 0;

    function pickDefaultCarrier() {
      const prof = profiles[profIdx];
      if (!prof) return;
      if (taskIdx === -1) {
        const brief = (DATA.briefs || []).find(b => b.profile === prof.name) || (DATA.briefs || [])[0];
        if (brief) {
          if (brief.linked_strictly_better_than_all_singles && brief.linked_strictly_better_than_all_singles.length) {
            activeCarrierId = brief.linked_strictly_better_than_all_singles[0];
            return;
          }
          if (brief.frontier && brief.frontier.length) {
            activeCarrierId = brief.frontier[0];
            return;
          }
        }
      }
      const t = tasks[Math.max(0, taskIdx)];
      if (t) {
        const fr = (DATA.frontiers || []).find(f => f.task === t.name && f.profile === prof.name);
        if (fr && fr.members && fr.members.length) {
          activeCarrierId = fr.members[0];
          return;
        }
      }
      activeCarrierId = (DATA.candidates[0] && DATA.candidates[0].id) || null;
    }

    pickDefaultCarrier();

    function drawCarrierPanel(svg, cand, x0, y0, pw, ph, taskObj, quotObj, titleText) {
      svg.appendChild(svgEl("rect", {
        x: x0, y: y0, width: pw, height: ph, rx: 10,
        fill: "#fbfaf6", stroke: "#cbd5e1", "stroke-width": 1.4,
      }));
      svg.appendChild(svgEl("text", {
        x: x0 + 12, y: y0 + 21, "font-size": 12, "font-weight": "700", fill: "#0f172a",
        text: titleText,
      }));

      const pts = cand.points || [];
      const xs = pts.map(p => p.pos[0]), ys = pts.map(p => p.pos[1]);
      const xmin = Math.min(...xs), xmax = Math.max(...xs);
      const ymin = Math.min(...ys), ymax = Math.max(...ys);
      const pad = 48;
      const sx = x => (xmax - xmin < 1e-6) ? (x0 + pw / 2) : (x0 + pad + ((x - xmin) / (xmax - xmin)) * (pw - 2 * pad));
      const sy = y => (ymax - ymin < 1e-6) ? (y0 + ph / 2) : (y0 + ph - pad - ((y - ymin) / (ymax - ymin)) * (ph - 2 * pad - 20));

      // Subtle guide curve connecting domain points in order
      if (pts.length >= 2) {
        const ordered = pts.slice().sort((a, b) => a.pos[0] - b.pos[0] || a.pos[1] - b.pos[1]);
        svg.appendChild(svgEl("polyline", {
          points: ordered.map(p => `${sx(p.pos[0])},${sy(p.pos[1])}`).join(" "),
          fill: "none", stroke: "#cbd5e1", "stroke-width": 1.6, "stroke-dasharray": "4 3",
        }));
      }

      const palette = ["#1d4ed8", "#b45309", "#047857", "#7c3aed", "#dc2626"];
      const nodeScreen = [];

      // Syntactic congruence class halos
      if (quotObj && quotObj.blocks) {
        quotObj.blocks.forEach((blk, bIdx) => {
          if (blk.length > 1) {
            const bPts = blk.map(i => pts[i]).filter(Boolean);
            const bx = bPts.reduce((a, p) => a + sx(p.pos[0]), 0) / bPts.length;
            const by = bPts.reduce((a, p) => a + sy(p.pos[1]), 0) / bPts.length;
            const br = Math.max(22, ...bPts.map(p => Math.hypot(sx(p.pos[0]) - bx, sy(p.pos[1]) - by) + 18));
            svg.appendChild(svgEl("circle", {
              cx: bx, cy: by, r: br,
              fill: "rgba(29,78,216,0.06)", stroke: "#93c5fd", "stroke-width": 1.3, "stroke-dasharray": "3 3",
            }));
          }
        });
      }

      pts.forEach((p, idx) => {
        const px = sx(p.pos[0]), py = sy(p.pos[1]);
        nodeScreen.push([px, py]);
        const isSel = idx === selElemIdx;
        const tVal = taskObj && taskObj.arity === 1 ? taskObj.table[idx] : null;
        const colIdx = tVal === true ? 0 : (tVal === false ? 1 : (typeof tVal === "number" ? tVal % palette.length : idx % palette.length));
        const col = palette[colIdx];
        const g = svgEl("g", { style: "cursor:pointer", onclick: () => { selElemIdx = idx; render(); } });
        if (isSel) {
          g.appendChild(svgEl("circle", { cx: px, cy: py, r: 15, fill: "rgba(180,83,9,0.16)", stroke: "#b45309", "stroke-width": 2 }));
        }
        g.appendChild(svgEl("circle", {
          cx: px, cy: py, r: isSel ? 9.5 : 7.5,
          fill: col, stroke: "#fff", "stroke-width": 2,
        }));
        g.appendChild(svgEl("text", {
          x: px, y: py - 12, "text-anchor": "middle", "font-size": 10.5, "font-family": "ui-monospace,monospace",
          fill: "#1e293b", "font-weight": isSel ? "700" : "500",
          text: `${p.label} (${p.exact.join(",")})`,
        }));
        svg.appendChild(g);
      });

      return nodeScreen;
    }

    function render() {
      toolbar.innerHTML = "";
      root.innerHTML = "";
      const prof = profiles[profIdx] || { name: "P0", weights: {} };
      const activeTask = taskIdx >= 0 ? tasks[taskIdx] : null;
      const brief = (DATA.briefs || []).find(b => b.profile === prof.name) || null;
      const hasLinkedWin = Boolean(brief && brief.linked_strictly_better_than_all_singles && brief.linked_strictly_better_than_all_singles.length);

      // Task switcher buttons
      tasks.forEach((t, idx) => {
        toolbar.appendChild(el("button", {
          class: "btn" + (taskIdx === idx ? " active" : ""),
          text: `Task ${t.name}`,
          onclick: () => { taskIdx = idx; pickDefaultCarrier(); render(); },
        }));
      });
      if (tasks.length > 1 && brief) {
        toolbar.appendChild(el("button", {
          class: "btn" + (taskIdx === -1 ? " active" : ""),
          text: hasLinkedWin ? "Multi-Task Brief (Linked Dominates!)" : "Multi-Task Brief",
          onclick: () => { taskIdx = -1; pickDefaultCarrier(); render(); },
        }));
      }

      // Modality profile switcher buttons
      toolbar.appendChild(el("span", { style: "width:10px" }));
      profiles.forEach((p, idx) => {
        const wDesc = Object.keys(p.weights || {}).join("+") || "default";
        toolbar.appendChild(el("button", {
          class: "btn small" + (profIdx === idx ? " active" : ""),
          text: `Profile ${p.name} (${wDesc})`,
          onclick: () => { profIdx = idx; pickDefaultCarrier(); render(); },
        }));
      });

      // Carrier switcher buttons (singles + links)
      const carrierChoices = [
        ...(DATA.candidates || []).map(c => ({ id: c.id, lbl: `${c.id} (${c.family})`, linked: false })),
        ...(DATA.links || []).slice(0, 4).map(l => ({ id: l.id, lbl: `${l.id} (${l.left}↔${l.right})`, linked: true })),
      ];
      if (carrierChoices.length > 1) {
        toolbar.appendChild(el("span", { style: "width:10px" }));
        carrierChoices.forEach(ch => {
          toolbar.appendChild(el("button", {
            class: "btn small" + (activeCarrierId === ch.id ? " active" : ""),
            text: ch.lbl,
            onclick: () => { activeCarrierId = ch.id; render(); },
          }));
        });
      }

      const activeLink = linksById.get(activeCarrierId) || null;
      const activeCand = candsById.get(activeCarrierId) || (DATA.candidates || [])[0] || null;
      const quotObj = activeTask
        ? (DATA.quotients || []).find(q => (q.tasks || []).includes(activeTask.name))
        : (DATA.quotients || [])[0];

      const W = 680, H = 410;
      const svg = svgEl("svg", { class: "stage", viewBox: `0 0 ${W} ${H}` });

      if (activeLink) {
        const leftC = candsById.get(activeLink.left);
        const rightC = candsById.get(activeLink.right);
        const pw = (W - 52) / 2;
        const leftPos = leftC ? drawCarrierPanel(svg, leftC, 14, 18, pw, H - 36, activeTask || tasks[0], quotObj, `Left View ${leftC.id} (${leftC.family})`) : [];
        const rightPos = rightC ? drawCarrierPanel(svg, rightC, 38 + pw, 18, pw, H - 36, activeTask || tasks[1] || tasks[0], quotObj, `Right View ${rightC.id} (${rightC.family})`) : [];
        // Draw correspondence arcs between linked views
        for (let i = 0; i < Math.min(leftPos.length, rightPos.length); i++) {
          const isSel = i === selElemIdx;
          const [x1, y1] = leftPos[i], [x2, y2] = rightPos[i];
          svg.appendChild(svgEl("path", {
            d: `M ${x1} ${y1} C ${(x1 + x2) / 2} ${y1 - 24}, ${(x1 + x2) / 2} ${y2 - 24}, ${x2} ${y2}`,
            fill: "none",
            stroke: isSel ? "#b45309" : "rgba(4,120,87,0.36)",
            "stroke-width": isSel ? 2.8 : 1.4,
            "stroke-dasharray": isSel ? "" : "4 3",
          }));
        }
      } else if (activeCand) {
        drawCarrierPanel(svg, activeCand, 16, 18, W - 32, H - 36, activeTask, quotObj, `Carrier ${activeCand.id} — Medium ${activeCand.family} (dim ${activeCand.dimension})`);
      }

      // Active evaluations for current (task, profile)
      const evalRows = (DATA.evaluations || []).filter(e =>
        e.profile === prof.name && (activeTask ? e.task === activeTask.name : true)
      );
      const frObj = activeTask
        ? (DATA.frontiers || []).find(f => f.task === activeTask.name && f.profile === prof.name)
        : null;
      const frSet = new Set(frObj ? frObj.members : (brief ? brief.frontier : []));

      const leftCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [
            el("h2", { text: activeLink ? `Linked Two-View Stage: ${activeLink.id} (${activeLink.left} ↔ ${activeLink.right})` : `Geometric Carrier Stage — ${activeTask ? `Task ${activeTask.name}` : "Multi-Task Brief"} @ ${prof.name}` }),
            el("span", { class: "badge " + (frSet.has(activeCarrierId) ? "ok" : "info"), text: frSet.has(activeCarrierId) ? "Pareto Optimal" : "Candidate View" }),
          ]),
          el("div", { class: "svg-wrap" }, [svg]),
        ]),
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Adaptive Bellman Read Costs (C_P vs. C_seq)" })]),
          el("div", { class: "card-body" }, [
            el("table", { class: "table-mini" }, [
              el("thead", {}, [el("tr", {}, [
                el("th", { text: "Carrier" }), el("th", { text: "Task" }), el("th", { text: "C_P" }), el("th", { text: "C_seq" }), el("th", { text: "Dim" }), el("th", { text: "Status" }),
              ])]),
              el("tbody", {}, evalRows.slice(0, 12).map(ev => el("tr", {
                style: ev.id === activeCarrierId ? "background:#eff6ff;font-weight:600;cursor:pointer" : "cursor:pointer",
                onclick: () => { activeCarrierId = ev.id; render(); },
              }, [
                el("td", { class: "mono", text: `${ev.id} (${ev.kind})` }),
                el("td", { class: "mono", text: ev.task }),
                el("td", { class: "mono", text: ev.C_P }),
                el("td", { class: "mono", text: ev.C_seq }),
                el("td", { class: "mono", text: String(ev.dimension) }),
                el("td", { text: (ev.task_soundness && ev.cue_warrant && ev.kernel_adequacy) ? (frSet.has(ev.id) ? "FRONTIER" : "sound") : "defective" }),
              ]))),
            ]),
          ]),
        ]),
      ]);

      // Right Column: Syntactic Congruence Quotient + Shifts/Flips/Linked Dominance + Obstructions
      const comp = DATA.comparisons || {};
      const rightCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Syntactic Congruence Quotient & Element Focus" })]),
          el("div", { class: "card-body" }, [
            el("div", { class: "kv" }, [
              el("div", { class: "k", text: "Selected Element" }),
              el("div", { class: "v", text: `${DATA.elements[selElemIdx] ?? selElemIdx}` + (activeTask && activeTask.arity === 1 ? ` | ${activeTask.name} = ${activeTask.table[selElemIdx]}` : "") }),
              el("div", { class: "k", text: "Quotient Classes" }),
              el("div", { class: "v", text: quotObj ? JSON.stringify(quotObj.blocks.map(b => b.map(i => DATA.elements[i]))) : "—" }),
              el("div", { class: "k", text: "Profile Weights" }),
              el("div", { class: "v", text: `P=${JSON.stringify(prof.weights)}, seq=${JSON.stringify(prof.sequential_weights)}` }),
            ]),
          ]),
        ]),
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Task Shifts, Modality Flips & Linked Dominance" })]),
          el("div", { class: "card-body" }, [
            el("div", { class: "kv" }, [
              el("div", { class: "k", text: "Task Shifts" }),
              el("div", { class: "v", text: (comp.task_shifts || []).length ? (comp.task_shifts || []).map(s => `${s.from_task}[${s.from_frontier}] → ${s.to_task}[${s.to_frontier}]`).join("; ") : "none" }),
              el("div", { class: "k", text: "Modality Flips" }),
              el("div", { class: "v", text: (comp.modality_flips || []).length ? `${comp.modality_flips.length} flip(s), e.g. ${comp.modality_flips[0].a} vs ${comp.modality_flips[0].b} (${comp.modality_flips[0].costs.join(", ")})` : "none" }),
              el("div", { class: "k", text: "No Single Winner" }),
              el("div", { class: "v", text: (comp.no_single_winner || []).length ? JSON.stringify(comp.no_single_winner[0].minimizers) : "none" }),
              el("div", { class: "k", text: "Linked Dominates" }),
              el("div", { class: "v", text: hasLinkedWin ? `${brief.linked_strictly_better_than_all_singles.join(", ")} (beats all single views)` : "none" }),
            ]),
          ]),
        ]),
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: `Certified Obstructions (${(DATA.obstructions || []).length})` })]),
          el("div", { class: "card-body" }, [
            (DATA.obstructions || []).length
              ? el("ul", { style: "margin:0;padding-left:18px;font-size:0.82rem" }, (DATA.obstructions || []).map(o => el("li", { class: "mono", style: "color:var(--bad)", text: JSON.stringify(o) })))
              : el("div", { class: "ok-note", text: "Zero task/modality obstructions emitted." }),
          ]),
        ]),
      ]);

      root.appendChild(leftCol);
      root.appendChild(rightCol);
    }

    render();
  }

  // =========================================================================
  // MODE 8: NONLINEAR CONTINUOUS REPAIR & CURVED-MANIFOLD DRAGGING WORKBENCH
  // =========================================================================
  function mountNonlinearRepairWorkbench(root, toolbar) {
    let planIdx = 0;
    let showCollar = true;
    let showCue = true;
    let showJump = true;
    let sliceZ = (DATA.geometry && DATA.geometry.center.length >= 3) ? DATA.geometry.center[2] : 0;
    let curPt = [0.65, 0.45];
    let highlightPair = null;
    let dragging = false;

    if (DATA.geometry) {
      const c = DATA.geometry.center;
      const rMid = DATA.geometry.kind === "body" ? 0.55 : Math.sqrt(Math.max(0.25, (DATA.geometry.lower + DATA.geometry.upper) * 0.5));
      const a00 = Math.max(1e-6, DATA.geometry.matrix[0][0]);
      const a11 = Math.max(1e-6, DATA.geometry.matrix[1][1]);
      curPt = [c[0] + (rMid * 0.7) / Math.sqrt(a00), c[1] + (rMid * 0.6) / Math.sqrt(a11)];
    }

    function getPlan() { return (DATA.plans || [])[planIdx] || null; }

    function slice2DParams() {
      const g = DATA.geometry;
      if (!g) return null;
      const c = g.center, Q = g.matrix;
      const a = Q[0][0], b = Q[0][1], d = Q[1][1];
      let cx = c[0], cy = c[1], zShift = 0;
      if (c.length >= 3) {
        const dz = sliceZ - c[2];
        const q02 = Q[0][2] || 0, q12 = Q[1][2] || 0, q22 = Q[2][2] || 1;
        const det = Math.max(1e-9, a * d - b * b);
        const ix0 = (d * q02 - b * q12) / det;
        const ix1 = (-b * q02 + a * q12) / det;
        cx = c[0] - ix0 * dz;
        cy = c[1] - ix1 * dz;
        zShift = (q22 - (q02 * ix0 + q12 * ix1)) * dz * dz;
      }
      return { cx, cy, a, b, d, zShift };
    }

    function evalQ2(sl, pt) {
      const dx = pt[0] - sl.cx, dy = pt[1] - sl.cy;
      return sl.a * dx * dx + 2 * sl.b * dx * dy + sl.d * dy * dy + sl.zShift;
    }

    function ellipsePoints(sl, rhs, steps) {
      const val = rhs - sl.zShift;
      if (val <= 1e-9) return [];
      const rad = Math.sqrt(val);
      const sa = Math.sqrt(Math.max(1e-9, sl.a));
      const det = Math.max(1e-9, sl.a * sl.d - sl.b * sl.b);
      const sdet = Math.sqrt(det);
      const pts = [];
      for (let k = 0; k <= steps; k++) {
        const th = (2 * Math.PI * k) / steps;
        const u = Math.cos(th), v = Math.sin(th);
        const dx = rad * (u / sa - (sl.b * v) / (sa * sdet));
        const dy = rad * ((sa * v) / sdet);
        pts.push([sl.cx + dx, sl.cy + dy]);
      }
      return pts;
    }

    function computeRetraction(sl, pt, strategy) {
      if (!sl) return pt.slice();
      const g = DATA.geometry;
      if (g.kind === "body") {
        const q = evalQ2(sl, pt);
        if (q <= 1.0 + 1e-9) return pt.slice();
        const s = 1 / Math.sqrt(q);
        return [sl.cx + (pt[0] - sl.cx) * s, sl.cy + (pt[1] - sl.cy) * s];
      }
      if (strategy === "fibre" && DATA.view) {
        // Fibre repair: preserve view coordinate x0 and project orthogonally onto upper/lower branch
        const dx = pt[0] - sl.cx;
        const rhs = 1 - sl.zShift;
        const disc = (sl.b * dx) * (sl.b * dx) - sl.d * (sl.a * dx * dx - rhs);
        if (disc >= 0) {
          const sgn = (pt[1] - sl.cy) >= 0 ? 1 : -1;
          const dy = (-sl.b * dx + sgn * Math.sqrt(disc)) / sl.d;
          return [pt[0], sl.cy + dy];
        }
        const maxDx = Math.sqrt(Math.max(0, (rhs * sl.d) / Math.max(1e-9, sl.a * sl.d - sl.b * sl.b)));
        const clampedDx = dx >= 0 ? maxDx : -maxDx;
        return [sl.cx + clampedDx, sl.cy - (sl.b * clampedDx) / sl.d];
      }
      // Radial algebraic repair: x -> c + (x - c) / sqrt(q(x))
      const dx = pt[0] - sl.cx, dy = pt[1] - sl.cy;
      const q2 = sl.a * dx * dx + 2 * sl.b * dx * dy + sl.d * dy * dy;
      const target = Math.max(1e-9, 1 - sl.zShift);
      if (q2 < 1e-10) return null; // On singular jump locus Sigma!
      const s = Math.sqrt(target / q2);
      return [sl.cx + dx * s, sl.cy + dy * s];
    }

    function render() {
      toolbar.innerHTML = "";
      root.innerHTML = "";
      const plan = getPlan();
      const strategy = plan ? plan.strategy : "radial_plain";

      (DATA.plans || []).forEach((p, idx) => {
        toolbar.appendChild(el("button", {
          class: "btn" + (idx === planIdx ? " active" : ""),
          text: `Plan ${p.id}: ${p.strategy}` + (p.on_frontier ? " ★" : ""),
          onclick: () => { planIdx = idx; render(); },
        }));
      });

      const mkToggle = (lbl, val, set) => el("button", {
        class: "btn small" + (val ? " active" : ""),
        text: lbl,
        onclick: () => { set(!val); render(); },
      });
      toolbar.appendChild(el("span", { style: "width:8px" }));
      if (DATA.radial) toolbar.appendChild(mkToggle("Reach Collar", showCollar, v => showCollar = v));
      if (DATA.cue) toolbar.appendChild(mkToggle("Curved Cue", showCue, v => showCue = v));
      toolbar.appendChild(mkToggle("Jump Locus Σ", showJump, v => showJump = v));

      for (const wt of DATA.witnesses || []) {
        toolbar.appendChild(el("button", {
          class: "btn small danger",
          text: wt.label,
          onclick: () => {
            curPt = wt.point.slice(0, 2);
            highlightPair = wt.kind === "fibre_failure_pair" ? [wt.pair_first.slice(0, 2), wt.pair_second.slice(0, 2)] : null;
            render();
          },
        }));
      }

      if (DATA.dimension >= 3 && DATA.geometry) {
        const cz = DATA.geometry.center[2] || 0;
        toolbar.appendChild(el("span", { class: "mono", style: "margin-left:8px;font-size:0.82rem", text: `${DATA.variables[2]}=${fmtNum(sliceZ)}` }));
        toolbar.appendChild(el("input", {
          type: "range", min: cz - 0.5, max: cz + 0.5, step: 0.05, value: sliceZ, style: "width:110px",
          oninput: ev => { sliceZ = Number(ev.target.value); render(); },
        }));
      }

      const sl = slice2DParams();
      const W = 620, H = 430, PAD = 48;
      let rxSpan = 1.5, rySpan = 1.5, cx0 = 0, cy0 = 0;
      if (sl && DATA.geometry) {
        cx0 = sl.cx; cy0 = sl.cy;
        const maxR = Math.max(1.0, DATA.geometry.upper);
        const outer = ellipsePoints(sl, maxR, 48);
        if (outer.length) {
          rxSpan = Math.max(0.25, ...outer.map(p => Math.abs(p[0] - cx0)));
          rySpan = Math.max(0.25, ...outer.map(p => Math.abs(p[1] - cy0)));
        }
      }
      const span = Math.max(rxSpan, rySpan) * 2.45;
      const scale = Math.min(W - 2 * PAD, H - 2 * PAD) / span;
      const sx = x => W / 2 + (x - cx0) * scale;
      const sy = y => H / 2 - (y - cy0) * scale;
      const ix = px => cx0 + (px - W / 2) / scale;
      const iy = py => cy0 - (py - H / 2) / scale;

      const svg = svgEl("svg", { class: "stage", viewBox: `0 0 ${W} ${H}`, style: "touch-action:none;cursor:crosshair" });
      svg.appendChild(svgEl("defs", {}, [
        svgEl("marker", { id: "nl-arr", viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse" }, [
          svgEl("path", { d: "M 0 1 L 10 5 L 0 9 z", fill: "#047857" }),
        ]),
      ]));

      // Axes
      svg.appendChild(svgEl("line", { x1: PAD, y1: sy(cy0), x2: W - PAD, y2: sy(cy0), stroke: "#e2e8f0" }));
      svg.appendChild(svgEl("line", { x1: sx(cx0), y1: PAD, x2: sx(cx0), y2: H - PAD, stroke: "#e2e8f0" }));

      if (sl && DATA.geometry) {
        const toPath = pts => pts.length ? ("M " + pts.map(p => `${sx(p[0]).toFixed(1)} ${sy(p[1]).toFixed(1)}`).join(" L ") + " Z") : "";
        // Ambient quadratic domain M
        const outerPts = ellipsePoints(sl, DATA.geometry.upper, 72);
        if (outerPts.length) {
          svg.appendChild(svgEl("path", {
            d: toPath(outerPts), fill: "#f1f5f9", stroke: "#94a3b8", "stroke-width": 1.4, "stroke-dasharray": "5 4",
          }));
        }
        if (DATA.geometry.lower > 1e-9) {
          const innerPts = ellipsePoints(sl, DATA.geometry.lower, 64);
          if (innerPts.length) {
            svg.appendChild(svgEl("path", {
              d: toPath(innerPts), fill: "#fffefb", stroke: "#94a3b8", "stroke-width": 1.4, "stroke-dasharray": "5 4",
            }));
          }
        }

        // Shaded Federer-reach safe collar around C (q = 1)
        if (showCollar && DATA.radial && DATA.geometry.kind === "band") {
          const sm = Math.max(0.08, Math.min(0.45, DATA.radial.safe_margin_num * 1.6));
          const cOut = ellipsePoints(sl, Math.min(DATA.geometry.upper, (1 + sm) * (1 + sm)), 72);
          const cIn = ellipsePoints(sl, Math.max(DATA.geometry.lower, (1 - sm) * (1 - sm)), 72);
          if (cOut.length && cIn.length) {
            svg.appendChild(svgEl("path", {
              d: toPath(cOut) + " " + toPath(cIn.slice().reverse()),
              fill: "rgba(4,120,87,0.12)", "fill-rule": "evenodd", stroke: "rgba(4,120,87,0.35)", "stroke-width": 1,
            }));
          }
        }

        // Legal curved manifold C
        const legalPts = ellipsePoints(sl, 1.0, 96);
        if (legalPts.length) {
          svg.appendChild(svgEl("path", {
            d: toPath(legalPts),
            fill: DATA.geometry.kind === "body" ? "rgba(29,78,216,0.09)" : "none",
            stroke: "#1d4ed8", "stroke-width": 2.6,
          }));
        }

        // Curved degree-2 cue contour (q(x) <= tau)
        if (showCue && DATA.cue && DATA.cue.tau != null) {
          const cuePts = ellipsePoints(sl, DATA.cue.tau, 72);
          if (cuePts.length) {
            svg.appendChild(svgEl("path", {
              d: toPath(cuePts),
              fill: "rgba(124,58,237,0.18)", stroke: "#7c3aed", "stroke-width": 2.2,
            }));
          }
        }

        // Singular jump locus Sigma
        if (showJump) {
          if (strategy === "fibre") {
            svg.appendChild(svgEl("line", {
              x1: sx(cx0 - rxSpan), y1: sy(cy0), x2: sx(cx0 + rxSpan), y2: sy(cy0),
              stroke: "#b91c1c", "stroke-width": 2.2, "stroke-dasharray": "4 3",
            }));
            svg.appendChild(svgEl("text", { x: sx(cx0 + rxSpan) - 6, y: sy(cy0) - 8, "text-anchor": "end", "font-size": 11, fill: "#b91c1c", "font-weight": "700", text: "1D Fold Cut Σ" }));
          } else if (DATA.radial && DATA.radial.cut_cardinality > 0) {
            const px = sx(sl.cx), py = sy(sl.cy);
            svg.appendChild(svgEl("line", { x1: px - 7, y1: py - 7, x2: px + 7, y2: py + 7, stroke: "#b91c1c", "stroke-width": 2.6 }));
            svg.appendChild(svgEl("line", { x1: px - 7, y1: py + 7, x2: px + 7, y2: py - 7, stroke: "#b91c1c", "stroke-width": 2.6 }));
            svg.appendChild(svgEl("text", { x: px + 11, y: py + 4, "font-size": 11, fill: "#b91c1c", "font-weight": "700", text: "Σ (0D Center Cut)" }));
          }
        }
      } else {
        svg.appendChild(svgEl("text", { x: W / 2, y: H / 2, "text-anchor": "middle", fill: "#64748b", text: "Non-quadratic algebraic curve — inspect certified decisions & obstructions on the right." }));
      }

      // Witness markers
      for (const wt of DATA.witnesses || []) {
        svg.appendChild(svgEl("circle", {
          cx: sx(wt.point[0]), cy: sy(wt.point[1]), r: 6.5,
          fill: "none", stroke: "#b91c1c", "stroke-width": 2, "stroke-dasharray": "2 2",
        }));
      }
      if (highlightPair) {
        highlightPair.forEach(pt => {
          svg.appendChild(svgEl("circle", { cx: sx(pt[0]), cy: sy(pt[1]), r: 6, fill: "rgba(185,28,28,0.22)", stroke: "#b91c1c", "stroke-width": 2 }));
        });
      }

      // Live draggable elements
      const repLine = svgEl("line", { stroke: "#047857", "stroke-width": 2.5, "stroke-dasharray": "4 3", "marker-end": "url(#nl-arr)" });
      const repDot = svgEl("circle", { r: 6.5, fill: "#047857", stroke: "#fff", "stroke-width": 1.8 });
      const curDot = svgEl("circle", { r: 9.5, fill: "#b45309", stroke: "#fff", "stroke-width": 2.4, style: "cursor:grab" });
      svg.appendChild(repLine);
      svg.appendChild(repDot);
      svg.appendChild(curDot);

      const readoutEl = el("div", { class: "kv" });
      const viewSvg = DATA.view ? svgEl("svg", { class: "stage", viewBox: "0 0 420 120" }) : null;

      function updateLive() {
        const pt = curPt;
        const rpt = computeRetraction(sl, pt, strategy);
        const qVal = sl ? evalQ2(sl, pt) : 0;

        curDot.setAttribute("cx", sx(pt[0]));
        curDot.setAttribute("cy", sy(pt[1]));
        if (rpt) {
          repDot.setAttribute("cx", sx(rpt[0]));
          repDot.setAttribute("cy", sy(rpt[1]));
          repDot.setAttribute("opacity", "1");
          repLine.setAttribute("x1", sx(pt[0]));
          repLine.setAttribute("y1", sy(pt[1]));
          repLine.setAttribute("x2", sx(rpt[0]));
          repLine.setAttribute("y2", sy(rpt[1]));
          repLine.setAttribute("opacity", "1");
        } else {
          repDot.setAttribute("opacity", "0");
          repLine.setAttribute("opacity", "0");
        }

        readoutEl.innerHTML = "";
        const addRow = (k, v) => {
          readoutEl.appendChild(el("div", { class: "k", text: k }));
          readoutEl.appendChild(el("div", { class: "v", text: v }));
        };
        addRow(`Dragged x = (${DATA.variables.slice(0, 2).join(", ")})`, `(${fmtNum(pt[0])}, ${fmtNum(pt[1])})`);
        if (sl && DATA.geometry) {
          const inAmb = qVal >= DATA.geometry.lower - 1e-6 && qVal <= DATA.geometry.upper + 1e-6;
          addRow("Quadratic Form q(x)", `${fmtNum(qVal)} (${inAmb ? "∈ Ambient M" : "outside M"})`);
        }
        addRow(`Retraction R(x) [${strategy}]`, rpt ? `(${fmtNum(rpt[0])}, ${fmtNum(rpt[1])})` : "SINGULAR JUMP (x ∈ Σ)");
        if (DATA.radial) {
          const distToC = sl ? Math.abs(Math.sqrt(Math.max(0, qVal)) - 1) : 0;
          addRow("Federer Safe Collar", `margin=${DATA.radial.safe_margin} | reach²≥${DATA.radial.reach_lower_squared} | |√q-1|=${fmtNum(distToC)}`);
        }
        if (DATA.cue && DATA.cue.tau != null) {
          const cueOn = qVal <= DATA.cue.tau + 1e-6;
          addRow(`Degree-${DATA.cue.degree ?? 2} Cue (q ≤ ${DATA.cue.tau_exact})`, cueOn ? "ACTIVE (matches target)" : "inactive");
        }

        if (viewSvg && DATA.view) {
          viewSvg.innerHTML = "";
          const coordIdx = DATA.view.coordinate || 0;
          const sc = DATA.view.scale || 1, off = DATA.view.offset || 0;
          const piX = sc * pt[coordIdx] + off;
          const piRx = rpt ? (sc * rpt[coordIdx] + off) : piX;
          const vmax = Math.max(2.1, rxSpan * Math.abs(sc) + Math.abs(off) + 0.2);
          const vmap = v => 36 + ((v + vmax) / (2 * vmax)) * 348;

          // Fold discriminant root intervals
          for (const iv of DATA.view.intervals_num || []) {
            viewSvg.appendChild(svgEl("rect", {
              x: vmap(Math.min(iv[0], iv[1])), y: 42,
              width: Math.max(4, Math.abs(vmap(iv[1]) - vmap(iv[0]))), height: 28,
              fill: "rgba(180,83,9,0.14)", stroke: "#b45309", "stroke-dasharray": "2 2",
            }));
          }
          viewSvg.appendChild(svgEl("line", { x1: 36, y1: 56, x2: 384, y2: 56, stroke: "#94a3b8", "stroke-width": 3, "stroke-linecap": "round" }));

          const enriched = strategy === "radial_enriched";
          const comm = strategy === "fibre" || enriched || Math.abs(piX - piRx) < 1e-4;
          if (!comm) {
            viewSvg.appendChild(svgEl("line", { x1: vmap(piX), y1: 56, x2: vmap(piRx), y2: 56, stroke: "#b91c1c", "stroke-width": 4.5 }));
          }
          viewSvg.appendChild(svgEl("circle", { cx: vmap(piX), cy: 40, r: 6.5, fill: "#1d4ed8" }));
          viewSvg.appendChild(svgEl("text", { x: vmap(piX), y: 24, "text-anchor": "middle", "font-size": 10.5, fill: "#1d4ed8", "font-family": "ui-monospace,monospace", text: `π(x)=${fmtNum(piX)}` }));
          viewSvg.appendChild(svgEl("circle", { cx: vmap(piRx), cy: 72, r: 6.5, fill: comm ? "#047857" : "#b91c1c" }));
          viewSvg.appendChild(svgEl("text", { x: vmap(piRx), y: 96, "text-anchor": "middle", "font-size": 10.5, fill: comm ? "#047857" : "#b91c1c", "font-family": "ui-monospace,monospace", text: enriched ? `π̃(x)=(${fmtNum(piX)}, ${fmtNum(piRx)})` : `π(R(x))=${fmtNum(piRx)}` }));
        }
      }

      function pointerToCoord(ev) {
        const rect = svg.getBoundingClientRect();
        const px = ((ev.clientX - rect.left) / rect.width) * W;
        const py = ((ev.clientY - rect.top) / rect.height) * H;
        curPt = [ix(px), iy(py)];
        highlightPair = null;
        updateLive();
      }
      svg.addEventListener("pointerdown", ev => { dragging = true; if (svg.setPointerCapture) svg.setPointerCapture(ev.pointerId); pointerToCoord(ev); });
      svg.addEventListener("pointermove", ev => { if (dragging) pointerToCoord(ev); });
      svg.addEventListener("pointerup", () => { dragging = false; });

      updateLive();

      const leftCol = el("div", { class: "stack" }, [
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [
            el("h2", { text: `Curved Manifold Canvas — ${strategy} (drag orange handle x)` }),
            el("span", { class: "badge " + (DATA.status === "CERTIFIED" ? "ok" : "warn"), text: DATA.status }),
          ]),
          el("div", { class: "svg-wrap" }, [svg]),
        ]),
        el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [el("h2", { text: "Live Retraction, Collar & Cue Readout" })]),
          el("div", { class: "card-body" }, [readoutEl]),
        ]),
      ]);

      const rightCol = el("div", { class: "stack" });
      if (viewSvg && DATA.view) {
        rightCol.appendChild(el("div", { class: "card" }, [
          el("div", { class: "card-head" }, [
            el("h2", { text: "Synchronized Folded-View Commutation & Enrichment" }),
            el("span", { class: "badge " + (strategy === "radial_enriched" ? "ok" : "info"), text: strategy === "radial_enriched" ? "Coarsest Enrichment" : (strategy === "fibre" ? "Fibre Cut Commutes" : "Plain Projection") }),
          ]),
          el("div", { class: "card-body" }, [
            viewSvg,
            el("div", { class: "muted mono", style: "margin-top:6px", text: `Fold root intervals: ${JSON.stringify(DATA.view.intervals)}` }),
          ]),
        ]));
      }

      rightCol.appendChild(el("div", { class: "card" }, [
        el("div", { class: "card-head" }, [el("h2", { text: "Certified Decisions & Topological/PL Obstructions" })]),
        el("div", { class: "card-body" }, [
          el("div", { class: "kv" }, (DATA.decisions || []).map(d => [
            el("div", { class: "k", text: `${d.name} [${d.status}]` }),
            el("div", { class: "v", text: d.reason }),
          ]).flat()),
          (DATA.obstructions || []).length
            ? el("ul", { class: "defect-list", style: "margin-top:8px" }, (DATA.obstructions || []).map(o => el("li", {
                class: "mono",
                text: `${o.rule}` + (o.homology_degree != null ? ` (H_${o.homology_degree} split-inclusion)` : "") + (o.failure ? ` (${o.failure})` : ""),
              })))
            : null,
        ]),
      ]));

      rightCol.appendChild(el("div", { class: "card" }, [
        el("div", { class: "card-head" }, [el("h2", { text: "Policy-Catalogue Pareto Plans" })]),
        el("div", { class: "card-body" }, [
          (DATA.plans || []).length
            ? el("table", { class: "table-mini" }, [
                el("thead", {}, [el("tr", {}, [el("th", { text: "Plan" }), el("th", { text: "Strategy" }), el("th", { text: "Cost Tuple" }), el("th", { text: "Pareto" })])]),
                el("tbody", {}, (DATA.plans || []).map((p, idx) => el("tr", {
                  style: idx === planIdx ? "background:#eff6ff;font-weight:600;cursor:pointer" : "cursor:pointer",
                  onclick: () => { planIdx = idx; render(); },
                }, [
                  el("td", { class: "mono", text: p.id }),
                  el("td", { class: "mono", text: p.strategy }),
                  el("td", { class: "mono", text: `[${p.cost.join(", ")}]` }),
                  el("td", { text: p.on_frontier ? "FRONTIER" : "sub" }),
                ]))),
              ])
            : el("div", { class: "muted", text: "No feasible repair plans in policy catalogue." }),
        ]),
      ]));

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
  else if (DATA.mode === "compositional_workbench") mountCompositionalWorkbench(root, toolbar);
  else if (DATA.mode === "guarded_3d_workbench") mountGuarded3dWorkbench(root, toolbar);
  else if (DATA.mode === "task_carrier_workbench") mountTaskCarrierWorkbench(root, toolbar);
  else if (DATA.mode === "nonlinear_repair_workbench") mountNonlinearRepairWorkbench(root, toolbar);
  else mountRepairSummary(root, toolbar);
})();
"""


def render_workbench_html(payload: dict[str, Any]) -> str:
    """Render a self-contained offline interactive HTML/SVG workbench from a compiled payload."""
    title_esc = html.escape(_sanitize_ui_text(str(payload.get("title", "Diagrammatic Maximalism Workbench"))))
    sub_esc = html.escape(_sanitize_ui_text(str(payload.get("subtitle", ""))))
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
    repair: bool = False,
) -> dict[str, Any]:
    """Audit a specification with exact arithmetic and compile an interactive HTML/SVG workbench."""
    input_path = Path(input_path)
    raw = load_exact_json(input_path)
    kind = detect_kind(raw)
    if kind in CERTIFICATE_ROUTES:
        raise AuditSpecError(f"Use dm.py audit for {kind!r}; this route produces a JSON certificate.")
    audit_res = run_audit(input_path)
    route = audit_res["route"]

    # Optional --repair chaining: cleanly lower finite dm.candidate/1 or dm.bundle/1 into interactive_repair
    if repair and route == "fixed_candidate_auditor":
        q103_spec = _lower_dm_to_q103_finite(raw, audit_res)
        with tempfile.TemporaryDirectory() as tmp:
            q103_path = Path(tmp) / "lowered_repair.json"
            q103_path.write_text(json.dumps(q103_spec, indent=2), encoding="utf-8")
            audit_res = run_audit(q103_path)
        raw = q103_spec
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
    elif route == "compositional_carriers":
        payload = _compile_compositional_carriers(raw, audit_res, title)
    elif route == "guarded_3d_proofs":
        payload = _compile_guarded_3d_proofs(raw, audit_res, title)
    elif route == "task_carrier_synthesis":
        payload = _compile_task_carrier_synthesis(raw, audit_res, title)
    elif route == "nonlinear_repair":
        payload = _compile_nonlinear_repair(raw, audit_res, title)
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
    parser.add_argument(
        "--repair",
        action="store_true",
        help="Automatically lower a finite candidate/bundle spec into automated interactive repair before building.",
    )
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON build summary.")
    args = parser.parse_args(argv)
    try:
        res = build_workbench(args.input, out_html=args.out, title=args.title, repair=args.repair)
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
