#!/usr/bin/env python3
"""Cross-module Diagrammatic Maximalism pipeline.

Composes previously siloed capabilities into one exact end-to-end workflow:
  1. Tag-free structure discovery & law-absorbing carrier synthesis
     (`Q59` compositional synthesizer built on `Q55` `substrate_synthesizer`,
     or `Q55` baseline directly), emitting `Q56` universal law-absorption
     ledgers and `Q58` parallel spatial quality metrics.
  2. Isolated standalone verification (`python3 -I checker.py`).
  3. Exact rational geometric audit bridging `Q69` (Dragology `D2` Voronoi
     drag margin delta/2 & target-collision detection) and `Q75` (scale-normalized
     finite-resolution margin mu_Phi, condition number kappa_Phi, safe quantization
     grid step eps_max, and lawful anisotropic affine chart preconditioning).
  4. Unified multi-criteria Pareto ranking combining Q56 absorbed laws,
     Q58 parallel spatial metrics, Q69 D2 well-posedness, and Q75 conditioning.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
Q55_DIR = TOOLS_DIR / "substrate_synthesizer"
Q59_DIR = TOOLS_DIR / "engines" / "compositional_synthesizer"


def _to_fraction(value: Any) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, float):
        return Fraction(str(value))
    if isinstance(value, str):
        return Fraction(value)
    if isinstance(value, dict) and "num" in value and "den" in value:
        return Fraction(int(value["num"]), int(value["den"]))
    raise TypeError(f"Unsupported coordinate value: {value!r}")


def _extract_scene_points(scene: dict[str, Any]) -> list[tuple[str, Fraction, Fraction]]:
    """Extract exact rational (label, x, y) target coordinates from a synthesized scene."""
    geom = scene.get("geometry") or {}
    pts: list[tuple[str, Fraction, Fraction]] = []
    for kind in ("nodes", "cells"):
        for idx, item in enumerate(geom.get(kind, [])):
            if isinstance(item, dict) and "x" in item and "y" in item:
                label = json.dumps(item.get("key", f"{kind}_{idx}"), sort_keys=True)
                pts.append((label, _to_fraction(item["x"]), _to_fraction(item["y"])))
    return pts


def audit_scene_geometry(scene: dict[str, Any]) -> dict[str, Any]:
    """Compute exact Q69 (D2 Voronoi) and Q75 (conditioning/preconditioning) metrics."""
    pts = _extract_scene_points(scene)
    n = len(pts)
    if n < 2:
        return {
            "point_count": n,
            "unique_point_count": n,
            "collision_pairs": 0,
            "d2_well_posed": n <= 1,
            "min_sep_sq": None,
            "voronoi_margin": None,
            "bbox": None,
            "normalized_margin": None,
            "condition_number": None,
            "safe_grid_step": None,
            "preconditioned_margin": None,
            "preconditioning_gain": 1.0,
        }

    # Exact pairwise separation & collision detection (Q69)
    xs = [p[1] for p in pts]
    ys = [p[2] for p in pts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    dx = max_x - min_x
    dy = max_y - min_y
    span = max(dx, dy)

    coord_groups: dict[tuple[Fraction, Fraction], int] = {}
    for _, x, y in pts:
        coord_groups[(x, y)] = coord_groups.get((x, y), 0) + 1
    unique_coords = list(coord_groups.keys())
    collision_pairs = sum(c * (c - 1) // 2 for c in coord_groups.values() if c > 1)

    # Exact minimum positive squared separation among distinct coordinates
    min_d2: Fraction | None = None
    if len(unique_coords) >= 2:
        for i in range(len(unique_coords)):
            xi, yi = unique_coords[i]
            for j in range(i + 1, len(unique_coords)):
                xj, yj = unique_coords[j]
                d2 = (xi - xj) * (xi - xj) + (yi - yj) * (yi - yj)
                if min_d2 is None or d2 < min_d2:
                    min_d2 = d2

    if collision_pairs > 0 or min_d2 is None or span == 0:
        effective_delta = 0.0 if collision_pairs > 0 else (math.sqrt(float(min_d2)) if min_d2 else 0.0)
        return {
            "point_count": n,
            "unique_point_count": len(unique_coords),
            "collision_pairs": collision_pairs,
            "d2_well_posed": False,
            "min_sep_sq": "0" if collision_pairs > 0 else (str(min_d2) if min_d2 is not None else "0"),
            "distinct_min_sep": round(math.sqrt(float(min_d2)), 6) if min_d2 else 0.0,
            "voronoi_margin": 0.0,
            "bbox": {"dx": str(dx), "dy": str(dy)},
            "normalized_margin": 0.0,
            "condition_number": None,
            "safe_grid_step": 0.0,
            "preconditioned_margin": 0.0,
            "preconditioning_gain": 1.0,
            "effective_delta": effective_delta,
        }

    delta = math.sqrt(float(min_d2))
    span_f = float(span)
    mu_raw = delta / span_f
    kappa_raw = span_f / delta
    voronoi_margin = delta / 2.0
    safe_grid_step = delta / (2.0 * math.sqrt(2.0))

    # Lawful anisotropic affine chart preconditioning onto [0, 1]^2 (Q75)
    # Preserves axis-aligned order, collinearity, and grid structure while removing aspect stretch.
    if dx > 0 and dy > 0:
        pre_d2: Fraction | None = None
        norm_pts = [((x - min_x) / dx, (y - min_y) / dy) for (x, y) in unique_coords]
        for i in range(len(norm_pts)):
            xi, yi = norm_pts[i]
            for j in range(i + 1, len(norm_pts)):
                xj, yj = norm_pts[j]
                d2 = (xi - xj) * (xi - xj) + (yi - yj) * (yi - yj)
                if pre_d2 is None or d2 < pre_d2:
                    pre_d2 = d2
        mu_pre = math.sqrt(float(pre_d2)) if pre_d2 is not None else mu_raw
    else:
        mu_pre = mu_raw

    gain = (mu_pre / mu_raw) if mu_raw > 0 else 1.0
    return {
        "point_count": n,
        "unique_point_count": len(unique_coords),
        "collision_pairs": 0,
        "d2_well_posed": True,
        "min_sep_sq": str(min_d2),
        "voronoi_margin": round(voronoi_margin, 6),
        "bbox": {"dx": str(dx), "dy": str(dy)},
        "aspect_ratio": round(float(max(dx, dy) / min(dx, dy)), 4) if dx > 0 and dy > 0 else None,
        "normalized_margin": round(mu_raw, 6),
        "condition_number": round(kappa_raw, 4),
        "safe_grid_step": round(safe_grid_step, 6),
        "preconditioned_margin": round(mu_pre, 6),
        "preconditioning_gain": round(gain, 4),
    }


def _scene_ledger_summary(scene: dict[str, Any]) -> dict[str, Any]:
    ledger = scene.get("ledger") or {}
    counts = {"A": 0, "L": 0, "E": 0, "U": 0}
    if "entries" in ledger:
        for e in ledger.get("entries") or []:
            st = e.get("status")
            if st in counts:
                counts[st] += 1
    else:
        counts["A"] = len(ledger.get("absorbed") or [])
        counts["E"] = len(ledger.get("external") or [])
    return {
        "qualifies": bool(ledger.get("qualifies", False)),
        "counts": counts,
        "absorbed_laws": counts["A"],
    }


def _load_module(module_name: str, file_path: Path, sys_dir: Path) -> Any:
    sys_str = str(sys_dir)
    if sys_str not in sys.path:
        sys.path.insert(0, sys_str)
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {file_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _pareto_nondominated(rows: list[dict[str, Any]]) -> list[Any]:
    """Compute unweighted Pareto frontier maximizing (absorbed_laws, preconditioned_margin)
    and minimizing (point_count) among qualifying, D2-well-posed scenes."""
    candidates = [
        r for r in rows
        if r["absorption"]["qualifies"] and r["geometry_audit"]["d2_well_posed"]
    ]
    if not candidates:
        candidates = rows
    front: list[Any] = []
    for a in candidates:
        va = (
            a["absorption"]["absorbed_laws"],
            a["geometry_audit"]["preconditioned_margin"] or 0.0,
            -a["geometry_audit"]["point_count"],
        )
        dominated = False
        for b in candidates:
            if b["scene_id"] == a["scene_id"]:
                continue
            vb = (
                b["absorption"]["absorbed_laws"],
                b["geometry_audit"]["preconditioned_margin"] or 0.0,
                -b["geometry_audit"]["point_count"],
            )
            if all(bi >= ai for bi, ai in zip(vb, va)) and any(bi > ai for bi, ai in zip(vb, va)):
                dominated = True
                break
        if not dominated:
            front.append(a["scene_id"])
    return front


def run_pipeline(
    input_path: Path,
    engine_name: str = "compositional",
    out_dir: Path | None = None,
    verify: bool = True,
) -> dict[str, Any]:
    """Run carrier synthesis -> isolated checker verification -> Voronoi/conditioning geometric audit."""
    raw = json.loads(input_path.read_text(encoding="utf-8"))
    norm_engine = {"q59": "compositional", "q55": "uniform"}.get(engine_name, engine_name)
    if norm_engine == "compositional":
        mod = _load_module("dm_compositional_engine", Q59_DIR / "engine.py", Q59_DIR)
        bundle = mod.synthesize(raw)
        checker_path = Q59_DIR / "checker.py"
        obs_path = Q55_DIR / "observations.json"
    elif norm_engine == "uniform":
        mod = _load_module("dm_uniform_synth", Q55_DIR / "synth.py", Q55_DIR)
        bundle = mod.synthesize(raw)
        checker_path = Q55_DIR / "checker.py"
        obs_path = Q55_DIR / "observations.json"
    else:
        raise ValueError(
            f"Unknown synthesis engine: {engine_name!r} (expected 'compositional' or 'uniform')"
        )

    # Isolated standalone verification via python3 -I checker.py
    checker_verified = False
    checker_output: Any = None
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        bundle_file = tmp_dir / "bundle.json"
        bundle_file.write_text(json.dumps(bundle), encoding="utf-8")
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "bundle.json").write_text(json.dumps(bundle, indent=2), encoding="utf-8")
        if verify:
            cmd = [sys.executable, "-I", str(checker_path), str(input_path.resolve()), str(bundle_file)]
            if norm_engine == "uniform":
                cmd.append(str(obs_path))
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            checker_verified = proc.returncode == 0
            try:
                checker_output = json.loads(proc.stdout) if proc.stdout.strip() else proc.stderr.strip()
            except json.JSONDecodeError:
                checker_output = (proc.stdout + "\n" + proc.stderr).strip()

    # Audit every synthesized scene with exact Q69 Voronoi + Q75 conditioning metrics
    scenes_report: list[dict[str, Any]] = []
    for scene in bundle.get("scenes", []):
        sid = scene.get("id")
        label = scene.get("substrate") or (
            scene.get("term", {}).get("op") if isinstance(scene.get("term"), dict) else str(sid)
        )
        scenes_report.append(
            {
                "scene_id": sid,
                "carrier": label,
                "absorption": _scene_ledger_summary(scene),
                "geometry_audit": audit_scene_geometry(scene),
            }
        )

    report = {
        "schema": "dm-pipeline-v1",
        "input": str(input_path),
        "engine": engine_name,
        "isolated_checker_verified": checker_verified,
        "checker_summary": (
            checker_output.get("status", checker_output.get("ok"))
            if isinstance(checker_output, dict)
            else checker_output
        ),
        "scene_count": len(scenes_report),
        "qualifying_d2_well_posed_count": sum(
            1 for r in scenes_report
            if r["absorption"]["qualifies"] and r["geometry_audit"]["d2_well_posed"]
        ),
        "joint_pareto_scene_ids": _pareto_nondominated(scenes_report),
        "scenes": scenes_report,
    }
    if out_dir is not None:
        (out_dir / "pipeline_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run cross-module carrier synthesis + Voronoi/conditioning geometric audit pipeline.")
    parser.add_argument("input", type=Path, help="Path to a finite multi-sorted structure JSON input.")
    parser.add_argument(
        "--engine",
        choices=("compositional", "uniform", "q59", "q55"),
        default="compositional",
        help="Synthesis engine (default: compositional).",
    )
    parser.add_argument("--out", type=Path, default=None, help="Optional directory to write bundle.json and pipeline_report.json.")
    parser.add_argument("--no-verify", action="store_true", help="Skip isolated python3 -I checker.py verification.")
    args = parser.parse_args(argv)
    report = run_pipeline(args.input, engine_name=args.engine, out_dir=args.out, verify=not args.no_verify)
    print(json.dumps(report, indent=2))
    return 0 if (args.no_verify or report["isolated_checker_verified"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
