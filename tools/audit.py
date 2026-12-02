#!/usr/bin/env python3
"""Unified developer-facing fixed-candidate & visual-proof auditor.

Accepts ergonomic fixed-candidate specs (`dm.candidate/1`, `dm.bundle/1`) with
human-readable infix expressions and sensible defaults, raw fixed-candidate
specs (`q100.candidate/1`, `q100.bundle/1`), universal visual-proof specs
(`free_visual_proofs`), opaque finite algebraic/relational specs
(`carrier_discovery`), or multi-sorted finite structures (`pipeline.py`).

Every verdict is backed by the corresponding engine and independently verified
by its isolated `python3 -I checker.py` subprocess using exact arithmetic.
"""

from __future__ import annotations

import argparse
import ast
import itertools
import json
import re
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
ENGINES_DIR = TOOLS_DIR / "engines"

CANDIDATE_AUDITOR_DIR = ENGINES_DIR / "candidate_auditor"
FREE_VISUAL_PROOFS_DIR = ENGINES_DIR / "free_visual_proofs"
CARRIER_DISCOVERY_DIR = ENGINES_DIR / "carrier_discovery"
MULTIPOINT_CARRIER_DIR = ENGINES_DIR / "multipoint_carrier_discovery"
SYMBOLIC_AUDITOR_DIR = ENGINES_DIR / "symbolic_auditor"
INTERACTIVE_REPAIR_DIR = ENGINES_DIR / "interactive_repair"
MULTISTEP_PROOFS_DIR = ENGINES_DIR / "multistep_visual_proofs"
ALGEBRAIC_CARRIER_DIR = ENGINES_DIR / "algebraic_carrier_discovery"
COMPOSITIONAL_CARRIERS_DIR = ENGINES_DIR / "compositional_carriers"
GUARDED_3D_PROOFS_DIR = ENGINES_DIR / "guarded_3d_proofs"
TASK_CARRIER_DIR = ENGINES_DIR / "task_carrier_synthesis"
NONLINEAR_REPAIR_DIR = ENGINES_DIR / "nonlinear_repair"

_RATIONAL_RE = re.compile(r"^[+-]?\d+(?:/\d+)?$")
_VAR_IDX_RE = re.compile(r"^([xvt])(\d+)$")


class AuditSpecError(ValueError):
    """Raised when a developer specification violates exact schema rules."""


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _unique_object_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise AuditSpecError(f"Duplicate JSON key: {k!r}")
        out[k] = v
    return out


def _reject_float(token: str) -> Any:
    raise AuditSpecError(
        f"Floating-point or non-exact JSON token {token!r} is forbidden; "
        "use integers or exact rational strings such as \"1/2\"."
    )


def load_exact_json(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    return json.loads(
        text,
        object_pairs_hook=_unique_object_pairs,
        parse_float=_reject_float,
        parse_constant=_reject_float,
    )


def _fmt_fraction(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _to_rational_str(value: Any, location: str = "scalar") -> str:
    if isinstance(value, bool):
        raise AuditSpecError(f"{location}: boolean {value!r} is not a rational scalar")
    if isinstance(value, int):
        return str(value)
    if isinstance(value, Fraction):
        return _fmt_fraction(value)
    if isinstance(value, str):
        s = value.strip()
        if not _RATIONAL_RE.match(s):
            raise AuditSpecError(f"{location}: invalid rational literal {value!r}")
        try:
            frac = Fraction(s)
        except ZeroDivisionError as exc:
            raise AuditSpecError(f"{location}: zero denominator in {value!r}") from exc
        return _fmt_fraction(frac)
    raise AuditSpecError(f"{location}: unsupported rational value {value!r}")


def _is_rational_literal(expr: Any) -> bool:
    return isinstance(expr, str) and bool(_RATIONAL_RE.match(expr.strip()))


def _compile_ast(
    node: ast.AST,
    *,
    allowed_vars: set[str],
    x_map: dict[str, int],
    v_map: dict[str, int],
    t_map: dict[str, int],
    location: str,
) -> Any:
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool):
            return node.value
        if isinstance(node.value, int):
            return str(node.value)
        raise AuditSpecError(
            f"{location}: unsupported constant {node.value!r} (only integers and booleans allowed)"
        )

    if isinstance(node, ast.Name):
        ident = node.id
        if ident in ("true", "True"):
            return True
        if ident in ("false", "False"):
            return False
        if "x" in allowed_vars and ident in x_map:
            return ["x", x_map[ident]]
        if "v" in allowed_vars and ident in v_map:
            return ["v", v_map[ident]]
        if "t" in allowed_vars and ident in t_map:
            return ["t", t_map[ident]]
        m = _VAR_IDX_RE.match(ident)
        if m:
            prefix, idx_str = m.group(1), m.group(2)
            if prefix not in allowed_vars:
                raise AuditSpecError(
                    f"{location}: variable {ident!r} is not in scope (allowed: {sorted(allowed_vars)})"
                )
            return [prefix, int(idx_str)]
        raise AuditSpecError(f"{location}: unknown identifier {ident!r}")

    if isinstance(node, ast.Subscript):
        if not isinstance(node.value, ast.Name) or node.value.id not in ("x", "v", "t"):
            raise AuditSpecError(f"{location}: subscript base must be x, v, or t")
        prefix = node.value.id
        if prefix not in allowed_vars:
            raise AuditSpecError(
                f"{location}: subscript {prefix}[...] is not in scope (allowed: {sorted(allowed_vars)})"
            )
        sl = node.slice
        if isinstance(sl, ast.Constant) and type(sl.value) is int and sl.value >= 0:
            return [prefix, sl.value]
        raise AuditSpecError(f"{location}: coordinate subscript must be a nonnegative integer")

    if isinstance(node, ast.UnaryOp):
        operand = _compile_ast(
            node.operand,
            allowed_vars=allowed_vars,
            x_map=x_map,
            v_map=v_map,
            t_map=t_map,
            location=location,
        )
        if isinstance(node.op, ast.UAdd):
            return operand
        if isinstance(node.op, ast.USub):
            if _is_rational_literal(operand):
                return _fmt_fraction(-Fraction(operand))
            return ["-", operand]
        if isinstance(node.op, ast.Not):
            return ["not", operand]
        raise AuditSpecError(f"{location}: unsupported unary operator {type(node.op).__name__}")

    if isinstance(node, ast.BinOp):
        left = _compile_ast(
            node.left,
            allowed_vars=allowed_vars,
            x_map=x_map,
            v_map=v_map,
            t_map=t_map,
            location=location,
        )
        right = _compile_ast(
            node.right,
            allowed_vars=allowed_vars,
            x_map=x_map,
            v_map=v_map,
            t_map=t_map,
            location=location,
        )
        if isinstance(node.op, ast.Add):
            return ["+", left, right]
        if isinstance(node.op, ast.Sub):
            return ["-", left, right]
        if isinstance(node.op, ast.Mult):
            return ["*", left, right]
        if isinstance(node.op, ast.Div):
            if _is_rational_literal(left) and _is_rational_literal(right):
                denom = Fraction(right)
                if denom == 0:
                    raise AuditSpecError(f"{location}: constant division by zero")
                return _fmt_fraction(Fraction(left) / denom)
            return ["/", left, right]
        raise AuditSpecError(f"{location}: unsupported binary operator {type(node.op).__name__}")

    if isinstance(node, ast.BoolOp):
        vals = [
            _compile_ast(
                v,
                allowed_vars=allowed_vars,
                x_map=x_map,
                v_map=v_map,
                t_map=t_map,
                location=location,
            )
            for v in node.values
        ]
        if isinstance(node.op, ast.And):
            return ["and", *vals]
        if isinstance(node.op, ast.Or):
            return ["or", *vals]
        raise AuditSpecError(f"{location}: unsupported boolean operator {type(node.op).__name__}")

    if isinstance(node, ast.Compare):
        left = _compile_ast(
            node.left,
            allowed_vars=allowed_vars,
            x_map=x_map,
            v_map=v_map,
            t_map=t_map,
            location=location,
        )
        parts: list[Any] = []
        cur = left
        for op, comp_node in zip(node.ops, node.comparators):
            nxt = _compile_ast(
                comp_node,
                allowed_vars=allowed_vars,
                x_map=x_map,
                v_map=v_map,
                t_map=t_map,
                location=location,
            )
            if isinstance(op, ast.Eq):
                parts.append(["eq", cur, nxt])
            elif isinstance(op, ast.NotEq):
                parts.append(["not", ["eq", cur, nxt]])
            elif isinstance(op, ast.Lt):
                parts.append(["lt", cur, nxt])
            elif isinstance(op, ast.LtE):
                parts.append(["le", cur, nxt])
            elif isinstance(op, ast.Gt):
                parts.append(["lt", nxt, cur])
            elif isinstance(op, ast.GtE):
                parts.append(["le", nxt, cur])
            else:
                raise AuditSpecError(f"{location}: unsupported comparison {type(op).__name__}")
            cur = nxt
        return parts[0] if len(parts) == 1 else ["and", *parts]

    if isinstance(node, ast.IfExp):
        cond = _compile_ast(
            node.test, allowed_vars=allowed_vars, x_map=x_map, v_map=v_map, t_map=t_map, location=location
        )
        then_e = _compile_ast(
            node.body, allowed_vars=allowed_vars, x_map=x_map, v_map=v_map, t_map=t_map, location=location
        )
        else_e = _compile_ast(
            node.orelse, allowed_vars=allowed_vars, x_map=x_map, v_map=v_map, t_map=t_map, location=location
        )
        return ["if", cond, then_e, else_e]

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.keywords:
            raise AuditSpecError(f"{location}: only simple positional function calls are supported")
        fn = node.func.id
        args = [
            _compile_ast(
                a, allowed_vars=allowed_vars, x_map=x_map, v_map=v_map, t_map=t_map, location=location
            )
            for a in node.args
        ]
        if fn == "abs":
            if len(args) != 1:
                raise AuditSpecError(f"{location}: abs() takes exactly 1 argument")
            return ["abs", args[0]]
        if fn in ("min", "max"):
            if len(args) < 2:
                raise AuditSpecError(f"{location}: {fn}() requires at least 2 arguments")
            return [fn, *args]
        if fn in ("if_else", "ite"):
            if len(args) != 3:
                raise AuditSpecError(f"{location}: {fn}() requires 3 arguments (cond, then, else)")
            return ["if", args[0], args[1], args[2]]
        if fn == "q":
            if len(args) != 2 or not (_is_rational_literal(args[0]) and _is_rational_literal(args[1])):
                raise AuditSpecError(f"{location}: q(num, den) requires 2 integer/rational literals")
            den = Fraction(args[1])
            if den == 0:
                raise AuditSpecError(f"{location}: zero denominator in q()")
            return _fmt_fraction(Fraction(args[0]) / den)
        raise AuditSpecError(f"{location}: unsupported function {fn!r}")

    raise AuditSpecError(f"{location}: unsupported syntax node {type(node).__name__}")


def compile_expr(
    expr: Any,
    *,
    allowed_vars: set[str],
    x_map: dict[str, int],
    v_map: dict[str, int],
    t_map: dict[str, int],
    location: str,
) -> Any:
    """Compile an infix string, scalar literal, or raw S-expression into q100 syntax."""
    if isinstance(expr, bool):
        return expr
    if isinstance(expr, int):
        return str(expr)
    if isinstance(expr, list):
        if not expr:
            raise AuditSpecError(f"{location}: empty S-expression")
        op = expr[0]
        if op in ("x", "v", "t"):
            if len(expr) != 2 or type(expr[1]) is not int or expr[1] < 0:
                raise AuditSpecError(f"{location}: invalid coordinate reference {expr!r}")
            if op not in allowed_vars:
                raise AuditSpecError(f"{location}: coordinate {op!r} is not in scope")
            return [op, expr[1]]
        if op == "lookup":
            if len(expr) != 4:
                raise AuditSpecError(f"{location}: lookup requires [keys, rows, default]")
            keys = [
                compile_expr(k, allowed_vars=allowed_vars, x_map=x_map, v_map=v_map, t_map=t_map, location=location)
                for k in expr[1]
            ]
            rows = []
            for row in expr[2]:
                if not isinstance(row, list) or len(row) != 2:
                    raise AuditSpecError(f"{location}: invalid lookup row {row!r}")
                row_keys = [_to_rational_str(k, location) for k in row[0]]
                row_val = row[1] if isinstance(row[1], bool) else _to_rational_str(row[1], location)
                rows.append([row_keys, row_val])
            default_val = expr[3] if isinstance(expr[3], bool) else _to_rational_str(expr[3], location)
            return ["lookup", keys, rows, default_val]
        return [
            op,
            *[
                compile_expr(a, allowed_vars=allowed_vars, x_map=x_map, v_map=v_map, t_map=t_map, location=location)
                for a in expr[1:]
            ],
        ]
    if isinstance(expr, str):
        s = expr.strip()
        if not s:
            raise AuditSpecError(f"{location}: empty expression string")
        if _RATIONAL_RE.match(s):
            return _to_rational_str(s, location)
        try:
            tree = ast.parse(s, mode="eval")
        except SyntaxError as exc:
            raise AuditSpecError(f"{location}: syntax error in expression {expr!r}: {exc.msg}") from exc
        return _compile_ast(
            tree.body,
            allowed_vars=allowed_vars,
            x_map=x_map,
            v_map=v_map,
            t_map=t_map,
            location=location,
        )
    raise AuditSpecError(f"{location}: unsupported expression {expr!r}")


def _compile_vector(
    vec: Any,
    *,
    allowed_vars: set[str],
    x_map: dict[str, int],
    v_map: dict[str, int],
    t_map: dict[str, int],
    location: str,
) -> list[Any]:
    if not isinstance(vec, list) or not vec:
        raise AuditSpecError(f"{location}: expected a nonempty vector of expressions")
    return [
        compile_expr(
            item,
            allowed_vars=allowed_vars,
            x_map=x_map,
            v_map=v_map,
            t_map=t_map,
            location=f"{location}[{i}]",
        )
        for i, item in enumerate(vec)
    ]


def _eval_q100_expr(expr: Any, env: dict[str, tuple[Fraction, ...]]) -> Fraction | bool:
    """Exact Fraction/bool evaluator for lowered q100 expressions (used for auto-deriving universe/viewport)."""
    if isinstance(expr, bool):
        return expr
    if isinstance(expr, str):
        return Fraction(expr)
    if not isinstance(expr, list) or not expr:
        raise AuditSpecError(f"Invalid lowered expression: {expr!r}")
    op = expr[0]
    if op in ("x", "v", "t"):
        return env[op][expr[1]]
    if op == "+":
        acc = Fraction(0)
        for a in expr[1:]:
            val = _eval_q100_expr(a, env)
            assert isinstance(val, Fraction)
            acc += val
        return acc
    if op == "*":
        acc = Fraction(1)
        for a in expr[1:]:
            val = _eval_q100_expr(a, env)
            assert isinstance(val, Fraction)
            acc *= val
        return acc
    if op == "-":
        if len(expr) == 2:
            val = _eval_q100_expr(expr[1], env)
            assert isinstance(val, Fraction)
            return -val
        a = _eval_q100_expr(expr[1], env)
        b = _eval_q100_expr(expr[2], env)
        assert isinstance(a, Fraction) and isinstance(b, Fraction)
        return a - b
    if op == "/":
        a = _eval_q100_expr(expr[1], env)
        b = _eval_q100_expr(expr[2], env)
        assert isinstance(a, Fraction) and isinstance(b, Fraction)
        if b == 0:
            raise AuditSpecError("Division by zero while evaluating expression")
        return a / b
    if op == "abs":
        a = _eval_q100_expr(expr[1], env)
        assert isinstance(a, Fraction)
        return abs(a)
    if op == "min":
        vals = [_eval_q100_expr(a, env) for a in expr[1:]]
        return min(vals)  # type: ignore[type-var]
    if op == "max":
        vals = [_eval_q100_expr(a, env) for a in expr[1:]]
        return max(vals)  # type: ignore[type-var]
    if op == "eq":
        a = _eval_q100_expr(expr[1], env)
        b = _eval_q100_expr(expr[2], env)
        return type(a) is type(b) and a == b
    if op == "lt":
        a = _eval_q100_expr(expr[1], env)
        b = _eval_q100_expr(expr[2], env)
        assert isinstance(a, Fraction) and isinstance(b, Fraction)
        return a < b
    if op == "le":
        a = _eval_q100_expr(expr[1], env)
        b = _eval_q100_expr(expr[2], env)
        assert isinstance(a, Fraction) and isinstance(b, Fraction)
        return a <= b
    if op == "not":
        a = _eval_q100_expr(expr[1], env)
        assert isinstance(a, bool)
        return not a
    if op == "and":
        for a in expr[1:]:
            val = _eval_q100_expr(a, env)
            assert isinstance(val, bool)
            if not val:
                return False
        return True
    if op == "or":
        for a in expr[1:]:
            val = _eval_q100_expr(a, env)
            assert isinstance(val, bool)
            if val:
                return True
        return False
    if op == "if":
        cond = _eval_q100_expr(expr[1], env)
        assert isinstance(cond, bool)
        return _eval_q100_expr(expr[2] if cond else expr[3], env)
    if op == "lookup":
        key_tuple = tuple(_eval_q100_expr(k, env) for k in expr[1])
        for row_keys, row_val in expr[2]:
            if tuple(Fraction(k) for k in row_keys) == key_tuple:
                return row_val if isinstance(row_val, bool) else Fraction(row_val)
        default_val = expr[3]
        return default_val if isinstance(default_val, bool) else Fraction(default_val)
    raise AuditSpecError(f"Unsupported lowered operator: {op!r}")


def _eval_vec(vec: list[Any], x: tuple[Fraction, ...]) -> tuple[Fraction, ...]:
    env = {"x": x}
    res: list[Fraction] = []
    for item in vec:
        val = _eval_q100_expr(item, env)
        if not isinstance(val, Fraction):
            raise AuditSpecError(f"Expected rational vector component, got {val!r}")
        res.append(val)
    return tuple(res)


def _legal_states(lowered: dict[str, Any]) -> list[tuple[Fraction, ...]]:
    axes = [[Fraction(v) for v in axis] for axis in lowered["space"]["axes"]]
    amb_expr = lowered["space"]["ambient"]
    leg_expr = lowered["space"]["legal"]
    out: list[tuple[Fraction, ...]] = []
    for pt in itertools.product(*axes):
        env = {"x": pt}
        if _eval_q100_expr(amb_expr, env) is True:
            if _eval_q100_expr(leg_expr, env) is True:
                out.append(pt)
    return out


def _lower_single_candidate(
    raw: dict[str, Any],
    *,
    default_contract: str | None = None,
    default_grid: Any = None,
    default_viewport: Any = None,
    default_universe: Any = None,
) -> tuple[dict[str, Any], list[tuple[Fraction, ...]]]:
    """Lower one `dm.candidate/1` dict to canonical `q100.candidate/1` (possibly leaving viewport/universe for bundle pass)."""
    cid = raw.get("id")
    if not isinstance(cid, str) or not cid:
        raise AuditSpecError("Candidate requires a nonempty string 'id'")

    contract = raw.get("contract", default_contract or "default")
    if not isinstance(contract, str) or not contract:
        raise AuditSpecError(f"Candidate {cid!r}: 'contract' must be a nonempty string")

    space = raw.get("space")
    if not isinstance(space, dict) or "axes" not in space:
        raise AuditSpecError(f"Candidate {cid!r}: 'space.axes' is required")

    raw_axes = space["axes"]
    if not isinstance(raw_axes, list) or not raw_axes:
        raise AuditSpecError(f"Candidate {cid!r}: 'space.axes' must be a nonempty list of axes")
    norm_axes: list[list[str]] = []
    for ax_i, axis in enumerate(raw_axes):
        if not isinstance(axis, list) or not axis:
            raise AuditSpecError(f"Candidate {cid!r}: space.axes[{ax_i}] must be nonempty")
        fracs = sorted({Fraction(_to_rational_str(v, f"{cid}.space.axes[{ax_i}]")) for v in axis})
        if len(fracs) != len(axis):
            raise AuditSpecError(f"Candidate {cid!r}: space.axes[{ax_i}] contains duplicate values")
        norm_axes.append([_fmt_fraction(f) for f in fracs])

    x_names_raw = space.get("names", [])
    if not isinstance(x_names_raw, list) or (x_names_raw and len(x_names_raw) != len(norm_axes)):
        raise AuditSpecError(f"Candidate {cid!r}: space.names length must match space.axes")
    x_map = {name: i for i, name in enumerate(x_names_raw)}

    ambient_expr = compile_expr(
        space.get("ambient", True),
        allowed_vars={"x"},
        x_map=x_map,
        v_map={},
        t_map={},
        location=f"{cid}.space.ambient",
    )
    legal_expr = compile_expr(
        space.get("legal", True),
        allowed_vars={"x"},
        x_map=x_map,
        v_map={},
        t_map={},
        location=f"{cid}.space.legal",
    )

    if "semantic" not in raw or "task" not in raw or "observation" not in raw:
        raise AuditSpecError(f"Candidate {cid!r}: 'semantic', 'task', and 'observation' are required")

    semantic_vec = _compile_vector(
        raw["semantic"], allowed_vars={"x"}, x_map=x_map, v_map={}, t_map={}, location=f"{cid}.semantic"
    )
    task_vec = _compile_vector(
        raw["task"], allowed_vars={"x"}, x_map=x_map, v_map={}, t_map={}, location=f"{cid}.task"
    )
    observation_vec = _compile_vector(
        raw["observation"], allowed_vars={"x"}, x_map=x_map, v_map={}, t_map={}, location=f"{cid}.observation"
    )
    geometry_vec = (
        _compile_vector(
            raw["geometry"], allowed_vars={"x"}, x_map=x_map, v_map={}, t_map={}, location=f"{cid}.geometry"
        )
        if raw.get("geometry") is not None
        else list(observation_vec)
    )
    base_vec = (
        _compile_vector(raw["base"], allowed_vars={"x"}, x_map=x_map, v_map={}, t_map={}, location=f"{cid}.base")
        if raw.get("base") is not None
        else list(semantic_vec)
    )

    local_vec = (
        _compile_vector(raw["local"], allowed_vars={"x"}, x_map=x_map, v_map={}, t_map={}, location=f"{cid}.local")
        if raw.get("local") is not None
        else None
    )
    repair_vec = (
        _compile_vector(raw["repair"], allowed_vars={"x"}, x_map=x_map, v_map={}, t_map={}, location=f"{cid}.repair")
        if raw.get("repair") is not None
        else None
    )

    laws = [
        {
            "id": str(law["id"]),
            "test": compile_expr(
                law["test"],
                allowed_vars={"x"},
                x_map=x_map,
                v_map={},
                t_map={},
                location=f"{cid}.laws[{law.get('id')}]",
            ),
        }
        for law in raw.get("laws", [])
    ]

    modalities = [
        {
            "id": str(mod["id"]),
            "observation": _compile_vector(
                mod["observation"],
                allowed_vars={"x"},
                x_map=x_map,
                v_map={},
                t_map={},
                location=f"{cid}.modalities[{mod.get('id')}]",
            ),
        }
        for mod in raw.get("modalities", [])
    ]

    cues = [
        {
            "id": str(cue["id"]),
            "test": compile_expr(
                cue["test"],
                allowed_vars={"x"},
                x_map=x_map,
                v_map={},
                t_map={},
                location=f"{cid}.cues[{cue.get('id')}].test",
            ),
            "meaning": compile_expr(
                cue["meaning"],
                allowed_vars={"x"},
                x_map=x_map,
                v_map={},
                t_map={},
                location=f"{cid}.cues[{cue.get('id')}].meaning",
            ),
        }
        for cue in raw.get("cues", [])
    ]

    gestures = [
        {
            "id": str(g["id"]),
            "guard": compile_expr(
                g.get("guard", True),
                allowed_vars={"x"},
                x_map=x_map,
                v_map={},
                t_map={},
                location=f"{cid}.gestures[{g.get('id')}].guard",
            ),
            "next": _compile_vector(
                g["next"],
                allowed_vars={"x"},
                x_map=x_map,
                v_map={},
                t_map={},
                location=f"{cid}.gestures[{g.get('id')}].next",
            ),
        }
        for g in raw.get("gestures", [])
    ]

    view_v_maps: dict[str, dict[str, int]] = {}
    views = []
    for vw in raw.get("views", []):
        vid = str(vw["id"])
        proj = _compile_vector(
            vw["project"],
            allowed_vars={"x"},
            x_map=x_map,
            v_map={},
            t_map={},
            location=f"{cid}.views[{vid}].project",
        )
        v_names = vw.get("names", [])
        if v_names and len(v_names) != len(proj):
            raise AuditSpecError(f"{cid}.views[{vid}]: names length must match project length")
        v_map = {name: i for i, name in enumerate(v_names)}
        view_v_maps[vid] = v_map
        v_rep = (
            _compile_vector(
                vw["repair"],
                allowed_vars={"v"},
                x_map={},
                v_map=v_map,
                t_map={},
                location=f"{cid}.views[{vid}].repair",
            )
            if vw.get("repair") is not None
            else None
        )
        views.append({"id": vid, "project": proj, "repair": v_rep})

    coupled = []
    for ed in raw.get("coupled", []):
        eid = str(ed["id"])
        vid = str(ed["view"])
        v_map = view_v_maps.get(vid, {})
        t_names = ed.get("target_names", [])
        t_map = {name: i for i, name in enumerate(t_names)}
        coupled.append(
            {
                "id": eid,
                "view": vid,
                "guard": compile_expr(
                    ed.get("guard", True),
                    allowed_vars={"v"},
                    x_map={},
                    v_map=v_map,
                    t_map={},
                    location=f"{cid}.coupled[{eid}].guard",
                ),
                "request": _compile_vector(
                    ed["request"],
                    allowed_vars={"v"},
                    x_map={},
                    v_map=v_map,
                    t_map={},
                    location=f"{cid}.coupled[{eid}].request",
                ),
                "lift": _compile_vector(
                    ed["lift"],
                    allowed_vars={"x", "t"},
                    x_map=x_map,
                    v_map={},
                    t_map=t_map,
                    location=f"{cid}.coupled[{eid}].lift",
                ),
                "anchors": [
                    compile_expr(
                        anc,
                        allowed_vars={"x"},
                        x_map=x_map,
                        v_map={},
                        t_map={},
                        location=f"{cid}.coupled[{eid}].anchors[{i}]",
                    )
                    for i, anc in enumerate(ed.get("anchors", []))
                ],
            }
        )

    symmetries = [
        {
            "id": str(sym["id"]),
            "next": _compile_vector(
                sym["next"],
                allowed_vars={"x"},
                x_map=x_map,
                v_map={},
                t_map={},
                location=f"{cid}.symmetries[{sym.get('id')}].next",
            ),
        }
        for sym in raw.get("symmetries", [])
    ]

    grid_raw = raw.get("grid", default_grid if default_grid is not None else "1")
    grid_str = _to_rational_str(grid_raw, f"{cid}.grid")

    vp_raw = raw.get("viewport", default_viewport)
    viewport = (
        [_to_rational_str(vp_raw[0], f"{cid}.viewport[0]"), _to_rational_str(vp_raw[1], f"{cid}.viewport[1]")]
        if vp_raw is not None
        else None
    )

    uni_raw = raw.get("universe", default_universe)
    universe = None
    if uni_raw is not None:
        universe = [
            {
                "semantic": [_to_rational_str(v, f"{cid}.universe[{i}].semantic") for v in row["semantic"]],
                "task": [_to_rational_str(v, f"{cid}.universe[{i}].task") for v in row["task"]],
            }
            for i, row in enumerate(uni_raw)
        ]

    lowered: dict[str, Any] = {
        "schema": "q100.candidate/1",
        "id": cid,
        "contract": contract,
        "space": {
            "axes": norm_axes,
            "ambient": ambient_expr,
            "legal": legal_expr,
        },
        "universe": universe,
        "semantic": semantic_vec,
        "task": task_vec,
        "laws": laws,
        "local": local_vec,
        "repair": repair_vec,
        "observation": observation_vec,
        "geometry": geometry_vec,
        "base": base_vec,
        "grid": grid_str,
        "viewport": viewport,
        "modalities": modalities,
        "cues": cues,
        "gestures": gestures,
        "views": views,
        "coupled": coupled,
        "symmetries": symmetries,
    }
    legal = _legal_states(lowered)
    return lowered, legal


def _derive_universe_and_viewport(
    lowered_items: list[tuple[dict[str, Any], list[tuple[Fraction, ...]]]]
) -> None:
    """Populate omitted `universe` and `viewport` consistently across one candidate or a bundle."""
    # Auto-derive viewport consistently across any candidate missing viewport
    if any(c["viewport"] is None for c, _ in lowered_items):
        coords: list[Fraction] = []
        for c, legal in lowered_items:
            for pt in legal:
                coords.extend(_eval_vec(c["geometry"], pt))
        if coords:
            lo = min(coords) - Fraction(1)
            hi = max(coords) + Fraction(1)
            auto_vp = [_fmt_fraction(lo), _fmt_fraction(hi)]
        else:
            auto_vp = ["0", "1"]
        for c, _ in lowered_items:
            if c["viewport"] is None:
                c["viewport"] = list(auto_vp)

    # Auto-derive universe if omitted
    if any(c["universe"] is None for c, _ in lowered_items):
        sem_to_task: dict[tuple[Fraction, ...], tuple[Fraction, ...]] = {}
        for c, legal in lowered_items:
            if c["universe"] is not None:
                for row in c["universe"]:
                    s_key = tuple(Fraction(v) for v in row["semantic"])
                    t_val = tuple(Fraction(v) for v in row["task"])
                    if s_key in sem_to_task and sem_to_task[s_key] != t_val:
                        raise AuditSpecError(
                            f"Conflicting task values for semantic label {s_key} across candidates"
                        )
                    sem_to_task[s_key] = t_val
            else:
                for pt in legal:
                    s_key = _eval_vec(c["semantic"], pt)
                    t_val = _eval_vec(c["task"], pt)
                    if s_key in sem_to_task and sem_to_task[s_key] != t_val:
                        raise AuditSpecError(
                            f"Cannot auto-derive universe: candidate {c['id']!r} maps semantic {s_key} "
                            f"to conflicting tasks {sem_to_task[s_key]} vs {t_val}; declare 'universe' explicitly."
                        )
                    sem_to_task[s_key] = t_val
        auto_uni = [
            {
                "semantic": [_fmt_fraction(v) for v in s_key],
                "task": [_fmt_fraction(v) for v in t_val],
            }
            for s_key, t_val in sorted(sem_to_task.items())
        ]
        for c, _ in lowered_items:
            if c["universe"] is None:
                c["universe"] = auto_uni


def lower_dm_spec(raw: dict[str, Any]) -> dict[str, Any]:
    """Lower a `dm.candidate/1` or `dm.bundle/1` developer spec to canonical `q100.*` JSON."""
    schema = raw.get("schema")
    if schema == "dm.candidate/1":
        lowered, legal = _lower_single_candidate(raw)
        _derive_universe_and_viewport([(lowered, legal)])
        return lowered
    if schema == "dm.bundle/1":
        defaults = raw.get("defaults") or {}
        if not isinstance(defaults, dict):
            raise AuditSpecError("Bundle 'defaults' must be an object")
        raw_cands = raw.get("candidates")
        if not isinstance(raw_cands, list) or not raw_cands:
            raise AuditSpecError("Bundle requires a nonempty 'candidates' list")
        lowered_items: list[tuple[dict[str, Any], list[tuple[Fraction, ...]]]] = []
        for entry in raw_cands:
            if not isinstance(entry, dict):
                raise AuditSpecError("Each bundle candidate must be an object")
            merged = dict(defaults)
            merged.update(entry)
            # Shallow-merge nested `space` if both defaults and candidate provide it
            if isinstance(defaults.get("space"), dict) and isinstance(entry.get("space"), dict):
                merged_space = dict(defaults["space"])
                merged_space.update(entry["space"])
                merged["space"] = merged_space
            lowered_items.append(
                _lower_single_candidate(
                    merged,
                    default_contract=raw.get("contract"),
                    default_grid=raw.get("grid"),
                    default_viewport=raw.get("viewport"),
                    default_universe=raw.get("universe"),
                )
            )
        _derive_universe_and_viewport(lowered_items)
        lowered_cands = [c for c, _ in lowered_items]
        comparisons = raw.get("comparisons")
        if comparisons is None:
            comparisons = [[lowered_cands[0]["id"], lowered_cands[1]["id"]]] if len(lowered_cands) == 2 else []
        return {
            "schema": "q100.bundle/1",
            "candidates": lowered_cands,
            "comparisons": comparisons,
        }
    raise AuditSpecError(f"Unsupported developer schema: {schema!r}")


# ---------------------------------------------------------------------------
# Exact multivariate polynomial & semialgebraic compiler (`dm.continuous/1`, `dm.proof/1`)
# ---------------------------------------------------------------------------

Poly = dict[tuple[int, ...], Fraction]


def _poly_clean(p: Poly) -> Poly:
    return {exp: c for exp, c in p.items() if c != 0}


def _poly_const(c: Fraction, n: int) -> Poly:
    return {(0,) * n: c} if c != 0 else {}


def _poly_var(idx: int, n: int) -> Poly:
    exp = [0] * n
    exp[idx] = 1
    return {tuple(exp): Fraction(1)}


def _poly_add(a: Poly, b: Poly) -> Poly:
    out = dict(a)
    for exp, c in b.items():
        out[exp] = out.get(exp, Fraction(0)) + c
    return _poly_clean(out)


def _poly_neg(a: Poly) -> Poly:
    return {exp: -c for exp, c in a.items()}


def _poly_sub(a: Poly, b: Poly) -> Poly:
    return _poly_add(a, _poly_neg(b))


def _poly_mul(a: Poly, b: Poly) -> Poly:
    if not a or not b:
        return {}
    out: Poly = {}
    for e1, c1 in a.items():
        for e2, c2 in b.items():
            exp = tuple(x + y for x, y in zip(e1, e2))
            out[exp] = out.get(exp, Fraction(0)) + c1 * c2
    return _poly_clean(out)


def _poly_pow(a: Poly, power: int, n: int) -> Poly:
    if power < 0:
        raise AuditSpecError(f"Polynomial exponent must be a nonnegative integer, got {power}")
    res = _poly_const(Fraction(1), n)
    base = a
    k = power
    while k > 0:
        if k & 1:
            res = _poly_mul(res, base)
        k >>= 1
        if k > 0:
            base = _poly_mul(base, base)
    return res


def _poly_is_const(p: Poly, n: int) -> Fraction | None:
    if not p:
        return Fraction(0)
    zero_exp = (0,) * n
    if len(p) == 1 and zero_exp in p:
        return p[zero_exp]
    return None


def _poly_to_sparse(p: Poly) -> list[list[Any]]:
    return [[_fmt_fraction(c), *exp] for exp, c in sorted(p.items())]


def _eval_rat_ast(node: ast.AST, var_map: dict[str, int], n: int, location: str) -> tuple[Poly, Poly]:
    """Compile an arithmetic AST node into an exact rational function (num_poly, den_poly)."""
    one = _poly_const(Fraction(1), n)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool):
            raise AuditSpecError(f"{location}: boolean {node.value!r} cannot appear in polynomial expression")
        if isinstance(node.value, int):
            return _poly_const(Fraction(node.value), n), one
        raise AuditSpecError(f"{location}: unsupported constant {node.value!r} (only integers allowed)")
    if isinstance(node, ast.Name):
        if node.id not in var_map:
            raise AuditSpecError(
                f"{location}: unknown variable {node.id!r} (declared variables: {list(var_map)})"
            )
        return _poly_var(var_map[node.id], n), one
    if isinstance(node, ast.UnaryOp):
        num, den = _eval_rat_ast(node.operand, var_map, n, location)
        if isinstance(node.op, ast.UAdd):
            return num, den
        if isinstance(node.op, ast.USub):
            return _poly_neg(num), den
        raise AuditSpecError(f"{location}: unsupported unary operator {type(node.op).__name__}")
    if isinstance(node, ast.BinOp):
        n1, d1 = _eval_rat_ast(node.left, var_map, n, location)
        n2, d2 = _eval_rat_ast(node.right, var_map, n, location)
        if isinstance(node.op, ast.Add):
            return _poly_add(_poly_mul(n1, d2), _poly_mul(n2, d1)), _poly_mul(d1, d2)
        if isinstance(node.op, ast.Sub):
            return _poly_sub(_poly_mul(n1, d2), _poly_mul(n2, d1)), _poly_mul(d1, d2)
        if isinstance(node.op, ast.Mult):
            return _poly_mul(n1, n2), _poly_mul(d1, d2)
        if isinstance(node.op, ast.Div):
            if not n2:
                raise AuditSpecError(f"{location}: identically zero denominator in division")
            return _poly_mul(n1, d2), _poly_mul(d1, n2)
        if isinstance(node.op, ast.Pow):
            c2 = _poly_is_const(n2, n)
            cd2 = _poly_is_const(d2, n)
            if c2 is None or cd2 is None or cd2 == 0 or (c2 / cd2).denominator != 1:
                raise AuditSpecError(f"{location}: exponent must be a constant nonnegative integer")
            exp_int = int((c2 / cd2).numerator)
            if exp_int < 0:
                raise AuditSpecError(f"{location}: negative exponent {exp_int} not supported directly; use division")
            return _poly_pow(n1, exp_int, n), _poly_pow(d1, exp_int, n)
        raise AuditSpecError(f"{location}: unsupported binary operator {type(node.op).__name__}")
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name) and node.func.id == "q" and len(node.args) == 2 and not node.keywords:
            n1, d1 = _eval_rat_ast(node.args[0], var_map, n, location)
            n2, d2 = _eval_rat_ast(node.args[1], var_map, n, location)
            c1, c2 = _poly_is_const(n1, n), _poly_is_const(n2, n)
            if c1 is None or c2 is None or c2 == 0:
                raise AuditSpecError(f"{location}: q(num, den) requires integer constants with den != 0")
            return _poly_const(c1 / c2, n), one
        raise AuditSpecError(f"{location}: unsupported call in polynomial expression")
    raise AuditSpecError(f"{location}: unsupported polynomial AST node {type(node).__name__}")


def compile_poly_expr(expr: Any, var_names: list[str], location: str = "poly") -> list[list[Any]]:
    """Compile an exact infix string, integer, or raw sparse polynomial into canonical sparse form."""
    if isinstance(expr, list):
        return expr
    n = len(var_names)
    var_map = {name: i for i, name in enumerate(var_names)}
    if isinstance(expr, bool):
        raise AuditSpecError(f"{location}: boolean {expr!r} is not a polynomial")
    if isinstance(expr, int):
        return _poly_to_sparse(_poly_const(Fraction(expr), n))
    if isinstance(expr, str):
        s = expr.strip()
        if not s:
            raise AuditSpecError(f"{location}: empty polynomial string")
        try:
            tree = ast.parse(s, mode="eval")
        except SyntaxError as exc:
            raise AuditSpecError(f"{location}: syntax error in {expr!r}: {exc.msg}") from exc
        num, den = _eval_rat_ast(tree.body, var_map, n, location)
        c_den = _poly_is_const(den, n)
        if c_den is None or c_den == 0:
            raise AuditSpecError(f"{location}: expression {expr!r} has non-constant denominator where a polynomial is required")
        scaled = {exp: c / c_den for exp, c in num.items()}
        return _poly_to_sparse(_poly_clean(scaled))
    raise AuditSpecError(f"{location}: unsupported polynomial value {expr!r}")


def compile_rational_expr(expr: Any, var_names: list[str], location: str = "rational") -> Any:
    """Compile an infix string or scalar into a sparse polynomial or `{numerator, denominator}`."""
    if isinstance(expr, (list, dict)):
        return expr
    n = len(var_names)
    var_map = {name: i for i, name in enumerate(var_names)}
    if isinstance(expr, bool):
        raise AuditSpecError(f"{location}: boolean {expr!r} is not a rational expression")
    if isinstance(expr, int):
        return _poly_to_sparse(_poly_const(Fraction(expr), n))
    if isinstance(expr, str):
        s = expr.strip()
        try:
            tree = ast.parse(s, mode="eval")
        except SyntaxError as exc:
            raise AuditSpecError(f"{location}: syntax error in {expr!r}: {exc.msg}") from exc
        num, den = _eval_rat_ast(tree.body, var_map, n, location)
        c_den = _poly_is_const(den, n)
        if c_den is not None:
            if c_den == 0:
                raise AuditSpecError(f"{location}: zero denominator in {expr!r}")
            scaled = {exp: c / c_den for exp, c in num.items()}
            return _poly_to_sparse(_poly_clean(scaled))
        return {"numerator": _poly_to_sparse(num), "denominator": _poly_to_sparse(den)}
    raise AuditSpecError(f"{location}: unsupported rational expression {expr!r}")


def _compile_formula_ast(node: ast.AST, var_map: dict[str, int], n: int, location: str) -> Any:
    if isinstance(node, ast.Constant) and isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.Name):
        if node.id in ("true", "True"):
            return True
        if node.id in ("false", "False"):
            return False
        raise AuditSpecError(f"{location}: bare variable {node.id!r} cannot be used as a formula")
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return {"op": "not", "args": [_compile_formula_ast(node.operand, var_map, n, location)]}
    if isinstance(node, ast.BoolOp):
        op_name = "and" if isinstance(node.op, ast.And) else "or"
        return {"op": op_name, "args": [_compile_formula_ast(v, var_map, n, location) for v in node.values]}
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name) and node.func.id in ("implies", "iff") and len(node.args) == 2 and not node.keywords:
            return {
                "op": node.func.id,
                "args": [
                    _compile_formula_ast(node.args[0], var_map, n, location),
                    _compile_formula_ast(node.args[1], var_map, n, location),
                ],
            }
        raise AuditSpecError(f"{location}: unsupported formula function call")
    if isinstance(node, ast.Compare):
        op_map = {
            ast.Eq: "=",
            ast.NotEq: "!=",
            ast.Lt: "<",
            ast.LtE: "<=",
            ast.Gt: ">",
            ast.GtE: ">=",
        }
        parts: list[Any] = []
        cur_num, cur_den = _eval_rat_ast(node.left, var_map, n, location)
        cur_c = _poly_is_const(cur_den, n)
        if cur_c is None or cur_c == 0:
            raise AuditSpecError(f"{location}: formula comparisons require polynomial sides (clear denominators first)")
        cur_poly = _poly_clean({e: c / cur_c for e, c in cur_num.items()})
        for cmp_op, rhs in zip(node.ops, node.comparators):
            rel = op_map.get(type(cmp_op))
            if rel is None:
                raise AuditSpecError(f"{location}: unsupported comparison operator {type(cmp_op).__name__}")
            r_num, r_den = _eval_rat_ast(rhs, var_map, n, location)
            r_c = _poly_is_const(r_den, n)
            if r_c is None or r_c == 0:
                raise AuditSpecError(f"{location}: formula comparisons require polynomial sides (clear denominators first)")
            rhs_poly = _poly_clean({e: c / r_c for e, c in r_num.items()})
            parts.append({"op": rel, "poly": _poly_to_sparse(_poly_sub(cur_poly, rhs_poly))})
            cur_poly = rhs_poly
        return parts[0] if len(parts) == 1 else {"op": "and", "args": parts}
    raise AuditSpecError(f"{location}: unsupported formula syntax {type(node).__name__}")


def compile_formula_expr(expr: Any, var_names: list[str], location: str = "formula") -> Any:
    """Compile a semialgebraic infix formula string, bool, or raw formula dict."""
    if isinstance(expr, bool):
        return expr
    if isinstance(expr, dict):
        return expr
    if isinstance(expr, str):
        s = expr.strip()
        if not s:
            raise AuditSpecError(f"{location}: empty formula string")
        try:
            tree = ast.parse(s, mode="eval")
        except SyntaxError as exc:
            raise AuditSpecError(f"{location}: syntax error in formula {expr!r}: {exc.msg}") from exc
        var_map = {name: i for i, name in enumerate(var_names)}
        return _compile_formula_ast(tree.body, var_map, len(var_names), location)
    raise AuditSpecError(f"{location}: unsupported formula value {expr!r}")


def _compile_pw_map(spec: Any, var_names: list[str], expected_dim: int, location: str) -> Any:
    if spec is None:
        return None
    if not isinstance(spec, list) or not spec:
        raise AuditSpecError(f"{location}: piecewise map must be a nonempty list")
    # Shorthand: single unguarded vector ["u", "w"] -> [{"when": True, "value": [...]}]
    if not isinstance(spec[0], dict) or "when" not in spec[0]:
        if len(spec) != expected_dim:
            raise AuditSpecError(f"{location}: expected {expected_dim} components, got {len(spec)}")
        return [
            {
                "when": True,
                "value": [compile_rational_expr(e, var_names, f"{location}[{i}]") for i, e in enumerate(spec)],
            }
        ]
    branches = []
    for bi, br in enumerate(spec):
        if not isinstance(br, dict) or "when" not in br or "value" not in br:
            raise AuditSpecError(f"{location}[{bi}]: branch must have 'when' and 'value'")
        val = br["value"]
        if not isinstance(val, list) or len(val) != expected_dim:
            raise AuditSpecError(f"{location}[{bi}].value: expected {expected_dim} components")
        branches.append(
            {
                "when": compile_formula_expr(br["when"], var_names, f"{location}[{bi}].when"),
                "value": [compile_rational_expr(e, var_names, f"{location}[{bi}].value[{i}]") for i, e in enumerate(val)],
            }
        )
    return branches


def _lower_continuous_candidate(raw: dict[str, Any], default_contract: str | None = None) -> dict[str, Any]:
    cid = raw.get("id")
    if not isinstance(cid, str) or not cid:
        raise AuditSpecError("Continuous candidate requires nonempty string 'id'")
    variables = raw.get("variables")
    if not isinstance(variables, list) or not variables or not all(isinstance(v, str) and v for v in variables):
        raise AuditSpecError(f"Continuous candidate {cid!r}: 'variables' must be a nonempty list of names")
    n = len(variables)
    var_to_idx = {v: i for i, v in enumerate(variables)}

    ambient = compile_formula_expr(raw.get("ambient", True), variables, f"{cid}.ambient")
    legal = compile_formula_expr(raw.get("legal", True), variables, f"{cid}.legal")
    semantics = [
        compile_poly_expr(s, variables, f"{cid}.semantics[{i}]")
        for i, s in enumerate(raw.get("semantics", []))
    ]
    repair = _compile_pw_map(raw.get("repair"), variables, n, f"{cid}.repair")
    gestures = raw.get("gestures")
    if gestures is None:
        gestures = ["segment", "repair_segment"] if repair is not None else ["segment"]

    cues = [
        {
            "id": str(c["id"]),
            "predicate": compile_formula_expr(c["predicate"], variables, f"{cid}.cues[{c.get('id')}].predicate"),
            "meaning": compile_formula_expr(c.get("meaning", True), variables, f"{cid}.cues[{c.get('id')}].meaning"),
        }
        for c in raw.get("cues", [])
    ]

    views = []
    for vw in raw.get("views", []):
        vid = str(vw["id"])
        if "projection" in vw:
            v_names = vw.get("names")
            if v_names is None:
                dim = int(vw["dimension"])
                v_names = [f"v{i}" for i in range(dim)]
            else:
                dim = len(v_names)
            views.append(
                {
                    "id": vid,
                    "dimension": dim,
                    "projection": _compile_pw_map(vw["projection"], variables, dim, f"{cid}.views[{vid}].projection"),
                    "domain": compile_formula_expr(vw.get("domain", True), v_names, f"{cid}.views[{vid}].domain"),
                    "repair": _compile_pw_map(vw["repair"], v_names, dim, f"{cid}.views[{vid}].repair"),
                }
            )
        else:
            raw_coords = vw["coordinates"]
            coord_idxs: list[int] = []
            coord_names: list[str] = []
            for item in raw_coords:
                if isinstance(item, str):
                    if item not in var_to_idx:
                        raise AuditSpecError(f"{cid}.views[{vid}]: unknown coordinate variable {item!r}")
                    coord_idxs.append(var_to_idx[item])
                    coord_names.append(item)
                elif type(item) is int and 0 <= item < n:
                    coord_idxs.append(item)
                    coord_names.append(variables[item])
                else:
                    raise AuditSpecError(f"{cid}.views[{vid}]: invalid coordinate selector {item!r}")
            v_names = vw.get("names") or coord_names
            views.append(
                {
                    "id": vid,
                    "coordinates": coord_idxs,
                    "domain": compile_formula_expr(vw.get("domain", True), v_names, f"{cid}.views[{vid}].domain"),
                    "repair": _compile_pw_map(vw["repair"], v_names, len(coord_idxs), f"{cid}.views[{vid}].repair"),
                }
            )

    margins = [
        {
            "id": str(m["id"]),
            "poly": compile_poly_expr(m["poly"], variables, f"{cid}.margins[{m.get('id')}].poly"),
            "lower_bound": _to_rational_str(m["lower_bound"], f"{cid}.margins[{m.get('id')}].lower_bound"),
            "gradient_bound_squared": _to_rational_str(
                m["gradient_bound_squared"], f"{cid}.margins[{m.get('id')}].gradient_bound_squared"
            ),
            "perturbation": _to_rational_str(m["perturbation"], f"{cid}.margins[{m.get('id')}].perturbation"),
        }
        for m in raw.get("margins", [])
    ]

    out: dict[str, Any] = {
        "schema": "symbolic_candidate/1",
        "id": cid,
        "contract": str(raw.get("contract", default_contract or "default")),
        "variables": variables,
        "ambient": ambient,
        "legal": legal,
        "semantics": semantics,
        "repair": repair,
        "gestures": list(gestures),
        "search_height": int(raw.get("search_height", 2)),
        "cues": cues,
        "views": views,
        "margins": margins,
    }
    if raw.get("repair_frobenius_bound_squared") is not None:
        out["repair_frobenius_bound_squared"] = _to_rational_str(
            raw["repair_frobenius_bound_squared"], f"{cid}.repair_frobenius_bound_squared"
        )
    if raw.get("slack_infima"):
        out["slack_infima"] = [
            {
                "id": str(si["id"]),
                "poly": compile_poly_expr(si["poly"], variables, f"{cid}.slack_infima[{si.get('id')}]"),
                "exact_infimum": bool(si.get("exact_infimum", True)),
            }
            for si in raw["slack_infima"]
        ]
    if raw.get("observation_audits"):
        out["observation_audits"] = [
            {
                "id": str(oa["id"]),
                "observations": [
                    compile_poly_expr(p, variables, f"{cid}.observation_audits[{oa.get('id')}][{i}]")
                    for i, p in enumerate(oa["observations"])
                ],
            }
            for oa in raw["observation_audits"]
        ]
    if raw.get("quantizers"):
        out["quantizers"] = [
            {
                "id": str(qz["id"]),
                "pieces": [
                    {
                        "when": compile_formula_expr(pc["when"], variables, f"{cid}.quantizers[{qz.get('id')}][{i}]"),
                        "label": str(pc["label"]),
                    }
                    for i, pc in enumerate(qz["pieces"])
                ],
            }
            for qz in raw["quantizers"]
        ]
    return out


def _lower_proof_claim(raw: dict[str, Any]) -> dict[str, Any]:
    cid = raw.get("id")
    if not isinstance(cid, str) or not cid:
        raise AuditSpecError("Proof claim requires nonempty string 'id'")
    params = list(raw.get("parameters", []))
    layout = list(raw.get("layout", []))
    all_vars = params + layout
    if not all_vars:
        raise AuditSpecError(f"Proof claim {cid!r}: must declare at least one parameter or layout variable")

    claim_obj = raw.get("claim")
    if isinstance(claim_obj, dict):
        domain_raw = claim_obj.get("domain", True)
        target_raw = claim_obj["target"]
    else:
        domain_raw = raw.get("domain", True)
        target_raw = raw["target"]

    pol = raw.get("policy") or {}
    axioms = [
        {
            "id": str(ax["id"]),
            "formula": compile_formula_expr(ax["formula"], all_vars, f"{cid}.policy.axioms[{ax.get('id')}]"),
        }
        for ax in pol.get("axioms", [])
    ]
    active_axioms = pol.get("active_axioms")
    if active_axioms is None:
        active_axioms = [ax["id"] for ax in axioms]

    gram_raw = pol.get("gram") or [["1", "0"], ["0", "1"]]
    gram = [
        [compile_poly_expr(entry, all_vars, f"{cid}.policy.gram[{r}][{c}]") for c, entry in enumerate(row)]
        for r, row in enumerate(gram_raw)
    ]

    cg = pol.get("coordinate_grammar") or {}
    coord_grammar = {
        "coefficients": [_to_rational_str(v, f"{cid}.coordinate_grammar.coefficients") for v in cg.get("coefficients", ["0", "1"])],
        "constants": [_to_rational_str(v, f"{cid}.coordinate_grammar.constants") for v in cg.get("constants", ["0", "1"])],
        "max_terms": int(cg.get("max_terms", 1)),
    }
    wr = pol.get("wrappers") or {}
    wrappers = {
        "max_depth": int(wr.get("max_depth", 0)),
        "operations": list(wr.get("operations", [])),
    }

    return {
        "schema": "free_proof_synthesis/1",
        "id": cid,
        "parameters": params,
        "layout": layout,
        "claim": {
            "domain": compile_formula_expr(domain_raw, all_vars, f"{cid}.domain"),
            "target": compile_formula_expr(target_raw, all_vars, f"{cid}.target"),
        },
        "policy": {
            "axioms": axioms,
            "active_axioms": list(active_axioms),
            "gram": gram,
            "coordinate_grammar": coord_grammar,
            "observations": list(pol.get("observations", ["quadrance"])),
            "wrappers": wrappers,
        },
    }


def lower_dm_continuous(raw: dict[str, Any]) -> dict[str, Any]:
    """Lower a `dm.continuous/1` or `dm.proof/1` spec into canonical `q102.bundle/1`."""
    schema = raw.get("schema")
    defaults = raw.get("defaults") or {}
    candidates_out: list[dict[str, Any]] = []
    claims_out: list[dict[str, Any]] = []

    if schema == "dm.continuous/1":
        if "candidates" in raw:
            for entry in raw["candidates"]:
                merged = dict(defaults)
                merged.update(entry)
                candidates_out.append(_lower_continuous_candidate(merged, default_contract=raw.get("contract")))
        else:
            candidates_out.append(_lower_continuous_candidate(raw, default_contract=raw.get("contract")))
        for cl in raw.get("claims", []):
            claims_out.append(_lower_proof_claim(cl))
        comparisons = raw.get("comparisons")
        if comparisons is None:
            comparisons = (
                [[candidates_out[0]["id"], candidates_out[1]["id"]]]
                if len(candidates_out) == 2
                else []
            )
        return {
            "schema": "q102.bundle/1",
            "candidates": candidates_out,
            "claims": claims_out,
            "comparisons": comparisons,
            "algebra": [],
        }

    if schema == "dm.proof/1":
        if "claims" in raw:
            for entry in raw["claims"]:
                merged = dict(defaults)
                merged.update(entry)
                if isinstance(defaults.get("policy"), dict) and isinstance(entry.get("policy"), dict):
                    mp = dict(defaults["policy"])
                    mp.update(entry["policy"])
                    merged["policy"] = mp
                claims_out.append(_lower_proof_claim(merged))
        else:
            claims_out.append(_lower_proof_claim(raw))
        return {
            "schema": "q102.bundle/1",
            "candidates": [],
            "claims": claims_out,
            "comparisons": [],
            "algebra": [],
        }

    raise AuditSpecError(f"Unsupported continuous/proof schema: {schema!r}")


# These engines all emit one certificate and accept a separate checker invocation.
CERTIFICATE_ROUTES = frozenset({
    "continuous_carrier_discovery",
    "continuous_task_charts",
    "cross_stage_composition",
    "parametric_families",
    "stochastic_robustness",
    "dynamic_proof_repair",
    "lemmatized_proofs_repair",
})


def is_reading_brief(value):
    return (isinstance(value, dict) and {"subject", "window", "tasks", "profiles"} <= value.keys()
            and isinstance(value["subject"], dict) and value["subject"].get("schema") == "q110.spec.v1")


def detect_kind(raw: Any) -> str:
    """Auto-detect the input specification family."""
    if not isinstance(raw, dict):
        raise AuditSpecError("Top-level JSON document must be an object")
    if is_reading_brief(raw):
        return "carrier_readings"
    schema = raw.get("schema")
    if schema in ("dm.candidate/1", "dm.bundle/1"):
        return "dm_candidate"
    if schema in ("dm.continuous/1", "dm.proof/1"):
        return "dm_continuous"
    if schema in ("q100.candidate/1", "q100.bundle/1"):
        return "q100_candidate"
    if schema == "q101.spec/1":
        return "multipoint_carrier_discovery"
    if schema == "q102.bundle/1":
        return "symbolic_auditor"
    if schema in ("q103.finite/1", "q103.pl/1", "q103.affine/1"):
        return "interactive_repair"
    if raw.get("version") == "Q104/1":
        return "multistep_visual_proofs"
    if schema == "q105.spec/1":
        return "algebraic_carrier_discovery"
    if schema == "q106.spec/1":
        return "compositional_carriers"
    if raw.get("version") == "Q107/1" or raw.get("mode") == "incidence_countermodel":
        return "guarded_3d_proofs"
    if raw.get("schema_version") == 1 and all(
        k in raw for k in ("subject", "tasks", "families", "profiles")
    ):
        return "task_carrier_synthesis"
    if (
        raw.get("version") == 1
        and isinstance(raw.get("variables"), list)
        and isinstance(raw.get("legal"), dict)
        and isinstance(raw.get("requests"), list)
    ):
        return "nonlinear_repair"
    if schema == "q97.spec/1" or (
        "elements" in raw and "operations" in raw and "relations" in raw and "equations" in raw
    ):
        return "carrier_discovery"
    if "family" in raw and "construction" in raw and "claim" in raw and "observations" in raw:
        return "free_visual_proofs"
    if "sorts" in raw:
        return "multisorted_pipeline"
    if schema == "q110.spec.v1":
        return "continuous_carrier_discovery"
    if schema == "q115-v1":
        return "dynamic_proof_repair"
    if raw.get("version") == 1:
        if {"domain", "tasks", "profiles", "variables"} <= raw.keys():
            return "continuous_task_charts"
        if {"subject", "proof", "interaction", "media"} <= raw.keys():
            return "cross_stage_composition"
        if "claims" in raw and set(raw) <= {"version", "start", "claims", "comparisons"}:
            return "parametric_families"
        if {"system", "geometry", "law_catalogs"} & raw.keys():
            return "stochastic_robustness"
    if schema is None and raw.get("kind") in (
        "proof", "convex_repair", "curve", "topology", "chart", "semialgebraic"
    ):
        return "lemmatized_proofs_repair"
    raise AuditSpecError(
        "Unrecognized input schema. Expected one of: "
        "`dm.candidate/1`, `dm.bundle/1`, `dm.continuous/1`, `dm.proof/1`, "
        "fixed-candidate, interactive-repair, visual-proof, guarded/3D-proof, "
        "carrier-discovery, task-conditioned-carrier, nonlinear-repair, "
        "multi-sorted finite structure, continuous chart/carrier, cross-stage composition, "
        "parametric family, stochastic, or proof-repair specifications."
    )


def _audit_candidate_doc(
    lowered_doc: dict[str, Any],
    *,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        in_file = tmp_dir / "lowered_input.json"
        rep_file = tmp_dir / "audit_report.json"
        in_file.write_text(json.dumps(lowered_doc, sort_keys=True, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        eng_proc = subprocess.run(
            [sys.executable, str(CANDIDATE_AUDITOR_DIR / "engine.py"), str(in_file), str(rep_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        if eng_proc.returncode != 0:
            raise RuntimeError(f"candidate_auditor engine failed: {(eng_proc.stderr or eng_proc.stdout).strip()}")

        chk_proc = subprocess.run(
            [sys.executable, "-I", str(CANDIDATE_AUDITOR_DIR / "checker.py"), str(in_file), str(rep_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        verified = chk_proc.returncode == 0
        try:
            checker_out = json.loads(chk_proc.stdout) if chk_proc.stdout.strip() else {"raw": chk_proc.stderr.strip()}
        except json.JSONDecodeError:
            checker_out = {"raw": (chk_proc.stdout + "\n" + chk_proc.stderr).strip()}

        report = json.loads(rep_file.read_text(encoding="utf-8"))
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "lowered_input.json").write_text(in_file.read_text(encoding="utf-8"), encoding="utf-8")
            (out_dir / "audit_report.json").write_text(rep_file.read_text(encoding="utf-8"), encoding="utf-8")

        return {
            "route": "fixed_candidate_auditor",
            "verified": verified,
            "checker": checker_out,
            "report": report,
        }


def _audit_visual_proof(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        cert_file = tmp_dir / "certificate.json"
        eng_proc = subprocess.run(
            [sys.executable, str(FREE_VISUAL_PROOFS_DIR / "engine.py"), str(input_path.resolve()), "-o", str(cert_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        if eng_proc.returncode == 2 and not cert_file.exists():
            info = json.loads(eng_proc.stdout) if eng_proc.stdout.strip() else {"status": "INCONCLUSIVE"}
            return {
                "route": "free_visual_proofs",
                "verified": False,
                "checker": info,
                "report": info,
            }
        if eng_proc.returncode != 0 or not cert_file.exists():
            raise RuntimeError(f"free_visual_proofs engine failed: {(eng_proc.stderr or eng_proc.stdout).strip()}")

        chk_proc = subprocess.run(
            [sys.executable, "-I", str(FREE_VISUAL_PROOFS_DIR / "checker.py"), str(cert_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        verified = chk_proc.returncode == 0
        checker_out = json.loads(chk_proc.stdout) if chk_proc.stdout.strip() else {"raw": chk_proc.stderr.strip()}
        cert = json.loads(cert_file.read_text(encoding="utf-8"))
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "certificate.json").write_text(cert_file.read_text(encoding="utf-8"), encoding="utf-8")

        return {
            "route": "free_visual_proofs",
            "verified": verified,
            "checker": checker_out,
            "report": cert,
        }


def _audit_carrier_discovery(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        cert_file = tmp_dir / "certificate.json"
        eng_proc = subprocess.run(
            [sys.executable, str(CARRIER_DISCOVERY_DIR / "engine.py"), str(input_path.resolve())],
            capture_output=True,
            text=True,
            check=False,
        )
        if eng_proc.returncode != 0:
            raise RuntimeError(f"carrier_discovery engine failed: {(eng_proc.stderr or eng_proc.stdout).strip()}")
        cert_file.write_text(eng_proc.stdout, encoding="utf-8")

        chk_proc = subprocess.run(
            [
                sys.executable,
                "-I",
                str(CARRIER_DISCOVERY_DIR / "checker.py"),
                str(cert_file),
                "--spec",
                str(input_path.resolve()),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        verified = chk_proc.returncode == 0
        checker_out = json.loads(chk_proc.stdout) if chk_proc.stdout.strip() else {"raw": chk_proc.stderr.strip()}
        cert = json.loads(eng_proc.stdout)
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "certificate.json").write_text(eng_proc.stdout, encoding="utf-8")

        return {
            "route": "carrier_discovery",
            "verified": verified,
            "checker": checker_out,
            "report": cert,
        }


def _audit_multipoint_carrier_discovery(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        cert_file = tmp_dir / "certificate.json"
        eng_proc = subprocess.run(
            [sys.executable, "-I", str(MULTIPOINT_CARRIER_DIR / "engine.py"), str(input_path.resolve())],
            capture_output=True,
            text=True,
            check=False,
        )
        if eng_proc.returncode != 0:
            raise RuntimeError(f"multipoint_carrier_discovery engine failed: {(eng_proc.stderr or eng_proc.stdout).strip()}")
        cert_file.write_text(eng_proc.stdout, encoding="utf-8")

        chk_proc = subprocess.run(
            [
                sys.executable,
                "-I",
                str(MULTIPOINT_CARRIER_DIR / "checker.py"),
                str(input_path.resolve()),
                str(cert_file),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        verified = chk_proc.returncode == 0
        checker_out = json.loads(chk_proc.stdout) if chk_proc.stdout.strip() else {"raw": chk_proc.stderr.strip()}
        cert = json.loads(eng_proc.stdout)
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "certificate.json").write_text(eng_proc.stdout, encoding="utf-8")

        return {
            "route": "multipoint_carrier_discovery",
            "verified": verified,
            "checker": checker_out,
            "report": cert,
        }


def _audit_symbolic_auditor(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        cert_file = tmp_dir / "certificate.json"
        eng_proc = subprocess.run(
            [sys.executable, "-I", str(SYMBOLIC_AUDITOR_DIR / "engine.py"), str(input_path.resolve()), "-o", str(cert_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        if eng_proc.returncode == 2 and not cert_file.exists():
            info = json.loads(eng_proc.stdout) if eng_proc.stdout.strip() else {"status": "INCONCLUSIVE"}
            return {
                "route": "symbolic_auditor",
                "verified": False,
                "checker": info,
                "report": info,
            }
        if eng_proc.returncode != 0 or not cert_file.exists():
            raise RuntimeError(f"symbolic_auditor engine failed: {(eng_proc.stderr or eng_proc.stdout).strip()}")

        chk_proc = subprocess.run(
            [sys.executable, "-I", str(SYMBOLIC_AUDITOR_DIR / "checker.py"), str(cert_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        verified = chk_proc.returncode == 0
        checker_out = json.loads(chk_proc.stdout) if chk_proc.stdout.strip() else {"raw": chk_proc.stderr.strip()}
        cert = json.loads(cert_file.read_text(encoding="utf-8"))
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "certificate.json").write_text(cert_file.read_text(encoding="utf-8"), encoding="utf-8")

        return {
            "route": "symbolic_auditor",
            "verified": verified,
            "checker": checker_out,
            "report": cert,
        }


def _audit_symbolic_doc(lowered_doc: dict[str, Any], *, out_dir: Path | None = None) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        in_file = tmp_dir / "lowered_symbolic.json"
        in_file.write_text(json.dumps(lowered_doc, sort_keys=True, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        res = _audit_symbolic_auditor(in_file, out_dir=out_dir)
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "lowered_input.json").write_text(in_file.read_text(encoding="utf-8"), encoding="utf-8")
        return res


def _audit_interactive_repair(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        rep_file = tmp_dir / "repair_report.json"
        eng_proc = subprocess.run(
            [sys.executable, "-B", str(INTERACTIVE_REPAIR_DIR / "engine.py"), str(input_path.resolve()), str(rep_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        if eng_proc.returncode != 0 or not rep_file.exists():
            raise RuntimeError(f"interactive_repair engine failed: {(eng_proc.stderr or eng_proc.stdout).strip()}")

        chk_proc = subprocess.run(
            [sys.executable, "-B", str(INTERACTIVE_REPAIR_DIR / "checker.py"), str(input_path.resolve()), str(rep_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        verified = chk_proc.returncode == 0
        checker_out = {"status": (chk_proc.stdout or chk_proc.stderr).strip()}
        report = json.loads(rep_file.read_text(encoding="utf-8"))
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "repair_report.json").write_text(rep_file.read_text(encoding="utf-8"), encoding="utf-8")

        return {
            "route": "interactive_repair",
            "verified": verified,
            "checker": checker_out,
            "report": report,
        }


def _audit_multistep_visual_proofs(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        cert_file = tmp_dir / "proof_cert.json"
        eng_proc = subprocess.run(
            [sys.executable, "-B", str(MULTISTEP_PROOFS_DIR / "engine.py"), str(input_path.resolve()), "-o", str(cert_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        if eng_proc.returncode not in (0, 3) or not cert_file.exists():
            raise RuntimeError(f"multistep_visual_proofs engine failed: {(eng_proc.stderr or eng_proc.stdout).strip()}")

        chk_proc = subprocess.run(
            [sys.executable, "-B", str(MULTISTEP_PROOFS_DIR / "checker.py"), str(cert_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        cert = json.loads(cert_file.read_text(encoding="utf-8"))
        try:
            checker_out = json.loads(chk_proc.stdout) if chk_proc.stdout.strip() else {"raw": chk_proc.stderr.strip()}
        except json.JSONDecodeError:
            checker_out = {"raw": (chk_proc.stdout + "\n" + chk_proc.stderr).strip()}
        verified = chk_proc.returncode == 0 and cert.get("status") != "INCONCLUSIVE"
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "proof_cert.json").write_text(cert_file.read_text(encoding="utf-8"), encoding="utf-8")

        return {
            "route": "multistep_visual_proofs",
            "verified": verified,
            "checker": checker_out,
            "report": cert,
        }


def _audit_algebraic_carrier_discovery(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        cert_file = tmp_dir / "carrier_cert.json"
        eng_proc = subprocess.run(
            [sys.executable, "-B", str(ALGEBRAIC_CARRIER_DIR / "engine.py"), str(input_path.resolve())],
            capture_output=True,
            text=True,
            check=False,
        )
        if eng_proc.returncode != 0:
            raise RuntimeError(f"algebraic_carrier_discovery engine failed: {(eng_proc.stderr or eng_proc.stdout).strip()}")
        cert_file.write_text(eng_proc.stdout, encoding="utf-8")

        chk_proc = subprocess.run(
            [sys.executable, "-B", str(ALGEBRAIC_CARRIER_DIR / "checker.py"), str(input_path.resolve()), str(cert_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        verified = chk_proc.returncode == 0
        try:
            checker_out = json.loads(chk_proc.stdout) if chk_proc.stdout.strip() else {"raw": chk_proc.stderr.strip()}
        except json.JSONDecodeError:
            checker_out = {"raw": (chk_proc.stdout + "\n" + chk_proc.stderr).strip()}
        cert = json.loads(eng_proc.stdout)
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "carrier_cert.json").write_text(eng_proc.stdout, encoding="utf-8")

        return {
            "route": "algebraic_carrier_discovery",
            "verified": verified,
            "checker": checker_out,
            "report": cert,
        }


def _audit_compositional_carriers(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        cert_file = tmp_dir / "compositional_cert.json"
        eng_proc = subprocess.run(
            [sys.executable, "-B", str(COMPOSITIONAL_CARRIERS_DIR / "engine.py"), str(input_path.resolve())],
            cwd=COMPOSITIONAL_CARRIERS_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        if eng_proc.returncode != 0:
            raise RuntimeError(f"compositional_carriers engine failed: {(eng_proc.stderr or eng_proc.stdout).strip()}")
        cert_file.write_text(eng_proc.stdout, encoding="utf-8")

        chk_proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(COMPOSITIONAL_CARRIERS_DIR / "checker.py"),
                str(input_path.resolve()),
                str(cert_file),
            ],
            cwd=COMPOSITIONAL_CARRIERS_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        verified = chk_proc.returncode == 0
        try:
            checker_out = json.loads(chk_proc.stdout) if chk_proc.stdout.strip() else {"raw": chk_proc.stderr.strip()}
        except json.JSONDecodeError:
            checker_out = {"raw": (chk_proc.stdout + "\n" + chk_proc.stderr).strip()}
        cert = json.loads(eng_proc.stdout)
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "compositional_cert.json").write_text(eng_proc.stdout, encoding="utf-8")
        return {
            "route": "compositional_carriers",
            "verified": verified,
            "checker": checker_out,
            "report": cert,
        }


def _audit_guarded_3d_proofs(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        cert_file = tmp_dir / "guarded_proof_cert.json"
        eng_proc = subprocess.run(
            [sys.executable, "-B", str(GUARDED_3D_PROOFS_DIR / "engine.py"), str(input_path.resolve()), "-o", str(cert_file)],
            cwd=GUARDED_3D_PROOFS_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        if not cert_file.exists():
            raise RuntimeError(f"guarded_3d_proofs engine failed: {(eng_proc.stderr or eng_proc.stdout).strip()}")

        chk_proc = subprocess.run(
            [sys.executable, "-B", str(GUARDED_3D_PROOFS_DIR / "checker.py"), str(cert_file)],
            cwd=GUARDED_3D_PROOFS_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        cert = json.loads(cert_file.read_text(encoding="utf-8"))
        chk_txt = (chk_proc.stdout or chk_proc.stderr).strip()
        verified = chk_proc.returncode == 0 and cert.get("status") != "INCONCLUSIVE"
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "guarded_proof_cert.json").write_text(cert_file.read_text(encoding="utf-8"), encoding="utf-8")
        return {
            "route": "guarded_3d_proofs",
            "verified": verified,
            "checker": {"status": chk_txt},
            "report": cert,
        }


def _audit_task_carrier_synthesis(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        res_file = tmp_dir / "task_carrier_result.json"
        eng_proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(TASK_CARRIER_DIR / "engine.py"),
                str(input_path.resolve()),
                "--output",
                str(res_file),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if eng_proc.returncode != 0 or not res_file.exists():
            raise RuntimeError(f"task_carrier_synthesis engine failed: {(eng_proc.stderr or eng_proc.stdout).strip()}")

        chk_proc = subprocess.run(
            [sys.executable, "-I", str(TASK_CARRIER_DIR / "checker.py"), str(input_path.resolve()), str(res_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        verified = chk_proc.returncode == 0
        chk_raw = (chk_proc.stdout or chk_proc.stderr).strip()
        checker_out: dict[str, Any] = {"raw": chk_raw}
        if chk_raw.startswith("VERIFIED "):
            try:
                checker_out = json.loads(chk_raw[len("VERIFIED ") :])
                checker_out["verified"] = True
            except json.JSONDecodeError:
                pass
        report = json.loads(res_file.read_text(encoding="utf-8"))
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "task_carrier_result.json").write_text(res_file.read_text(encoding="utf-8"), encoding="utf-8")
        return {
            "route": "task_carrier_synthesis",
            "verified": verified,
            "checker": checker_out,
            "report": report,
        }


def _audit_nonlinear_repair(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        res_file = tmp_dir / "nonlinear_repair_result.json"
        eng_proc = subprocess.run(
            [sys.executable, "-B", str(NONLINEAR_REPAIR_DIR / "engine.py"), str(input_path.resolve()), "-o", str(res_file)],
            cwd=NONLINEAR_REPAIR_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        if eng_proc.returncode != 0 or not res_file.exists():
            raise RuntimeError(f"nonlinear_repair engine failed: {(eng_proc.stderr or eng_proc.stdout).strip()}")

        chk_proc = subprocess.run(
            [sys.executable, "-I", str(NONLINEAR_REPAIR_DIR / "checker.py"), str(input_path.resolve()), str(res_file)],
            capture_output=True,
            text=True,
            check=False,
        )
        try:
            checker_out = json.loads(chk_proc.stdout) if chk_proc.stdout.strip() else {"raw": chk_proc.stderr.strip()}
        except json.JSONDecodeError:
            checker_out = {"raw": (chk_proc.stdout + "\n" + chk_proc.stderr).strip()}
        report = json.loads(res_file.read_text(encoding="utf-8"))
        verified = chk_proc.returncode == 0 and bool(checker_out.get("ok", False))
        if out_dir is not None:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "nonlinear_repair_result.json").write_text(res_file.read_text(encoding="utf-8"), encoding="utf-8")
        return {
            "route": "nonlinear_repair",
            "verified": verified,
            "checker": checker_out,
            "report": report,
        }


def _audit_certificate(route: str, input_path: Path, out_dir: Path | None) -> dict[str, Any]:
    engine_dir = ENGINES_DIR / route
    source = input_path.resolve()
    with tempfile.TemporaryDirectory() as temporary:
        certificate = Path(temporary) / "certificate.json"
        producer = subprocess.run(
            [sys.executable, "-B", str(engine_dir / "engine.py"), str(source), "--output", str(certificate)],
            capture_output=True, text=True,
        )
        if not certificate.is_file():
            raise AuditSpecError(f"{route}: {(producer.stderr or producer.stdout).strip()}")
        report = json.loads(certificate.read_text(encoding="utf-8"))
        detail = report.get("result")
        reason = report.get("reason") or (detail.get("reason") if isinstance(detail, dict) else None)
        if report.get("status") == "INVALID_INPUT":
            raise AuditSpecError(f"{route}: {reason or 'invalid input'}")
        # The dynamic repair engine returns 2 for a bounded inconclusive result as well as invalid input.
        inconclusive = route == "dynamic_proof_repair" and report.get("status") == "INCONCLUSIVE"
        if producer.returncode and not (producer.returncode == 2 and inconclusive):
            raise AuditSpecError(f"{route}: {(producer.stderr or producer.stdout).strip() or report.get('status')}")

        # The multi-module checker takes its request separately from the certificate.
        if route == "lemmatized_proofs_repair":
            checker_cmd = [sys.executable, "-I", "-B", str(engine_dir / "checker.py"),
                           str(certificate), "--request", str(source)]
        else:
            checker_cmd = [sys.executable, "-I", "-B", str(engine_dir / "checker.py"),
                           str(source), str(certificate)]
        check = subprocess.run(checker_cmd, capture_output=True, text=True)
        feedback = (check.stdout or check.stderr).strip()
        try:
            checked = json.loads(feedback)
        except json.JSONDecodeError:
            checked = {"message": feedback}

        if out_dir is not None and check.returncode == 0:
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / f"{route}_result.json").write_bytes(certificate.read_bytes())
        return {"route": route, "verified": check.returncode == 0, "report": report, "checker": checked}


def _audit_multisorted_pipeline(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    if str(TOOLS_DIR) not in sys.path:
        sys.path.insert(0, str(TOOLS_DIR))
    import pipeline  # noqa: E402

    rep = pipeline.run_pipeline(input_path, engine_name="compositional", out_dir=out_dir, verify=True)
    return {
        "route": "multisorted_pipeline",
        "verified": bool(rep["verified"]),
        "checker": {"summary": rep["checker_summary"]},
        "report": rep,
    }


def run_audit(input_path: Path, *, out_dir: Path | None = None) -> dict[str, Any]:
    """Auto-detect input format, run exact engine, and check mathematical results."""
    raw = load_exact_json(input_path)
    kind = detect_kind(raw)
    if kind == "carrier_readings":
        from design import run_design
        # Other audit routes accept an existing directory. Keep each design
        # bundle together so repeated runs cannot mix independent certificates.
        destination = out_dir
        if out_dir is not None and out_dir.is_dir():
            destination = Path(tempfile.mkdtemp(prefix="carrier-readings-", dir=out_dir)) / "bundle"
        try:
            design = run_design(input_path, destination)
        except (ValueError, TypeError, KeyError) as exc:
            raise AuditSpecError(str(exc)) from exc
        if out_dir is not None:
            (out_dir / "carrier_readings_result.json").write_text(
                json.dumps(design, indent=2) + "\n", encoding="utf-8")
        return {"route": kind, "verified": design["verified"], "report": design,
                "checker": {"artifacts": design["artifacts"]}}
    if kind in CERTIFICATE_ROUTES:
        return _audit_certificate(kind, input_path, out_dir)
    if kind == "dm_candidate":
        lowered = lower_dm_spec(raw)
        return _audit_candidate_doc(lowered, out_dir=out_dir)
    if kind == "dm_continuous":
        lowered = lower_dm_continuous(raw)
        return _audit_symbolic_doc(lowered, out_dir=out_dir)
    if kind == "q100_candidate":
        return _audit_candidate_doc(raw, out_dir=out_dir)
    if kind == "multipoint_carrier_discovery":
        return _audit_multipoint_carrier_discovery(input_path, out_dir=out_dir)
    if kind == "symbolic_auditor":
        return _audit_symbolic_auditor(input_path, out_dir=out_dir)
    if kind == "interactive_repair":
        return _audit_interactive_repair(input_path, out_dir=out_dir)
    if kind == "multistep_visual_proofs":
        return _audit_multistep_visual_proofs(input_path, out_dir=out_dir)
    if kind == "algebraic_carrier_discovery":
        return _audit_algebraic_carrier_discovery(input_path, out_dir=out_dir)
    if kind == "compositional_carriers":
        return _audit_compositional_carriers(input_path, out_dir=out_dir)
    if kind == "guarded_3d_proofs":
        return _audit_guarded_3d_proofs(input_path, out_dir=out_dir)
    if kind == "task_carrier_synthesis":
        return _audit_task_carrier_synthesis(input_path, out_dir=out_dir)
    if kind == "nonlinear_repair":
        return _audit_nonlinear_repair(input_path, out_dir=out_dir)
    if kind == "free_visual_proofs":
        return _audit_visual_proof(input_path, out_dir=out_dir)
    if kind == "carrier_discovery":
        return _audit_carrier_discovery(input_path, out_dir=out_dir)
    if kind == "multisorted_pipeline":
        return _audit_multisorted_pipeline(input_path, out_dir=out_dir)
    raise AuditSpecError(f"Unhandled kind: {kind!r}")


def format_summary(result: dict[str, Any]) -> str:
    """Render a concise, human-readable developer diagnostic summary."""
    lines: list[str] = []
    status = "CHECKED (exact arithmetic)" if result["verified"] else "UNCHECKED / INCONCLUSIVE"
    lines.append(f"=== Diagrammatic Maximalism Audit [{result['route']}] ===")
    lines.append(f"Status:       {status}")

    route = result["route"]
    rep = result["report"]

    if route == "carrier_readings":
        from design import format_design
        lines.append(format_design(rep))
    elif route in CERTIFICATE_ROUTES:
        verdict = rep.get("status")
        if verdict is not None:
            lines.append(f"Engine verdict: {verdict}")
        if route == "continuous_carrier_discovery":
            lines.append(f"Carriers: {len(rep.get('carriers', []))}; obstructions: {len(rep.get('obstructions', []))}")
        elif route == "continuous_task_charts":
            for frontier in rep.get("frontiers", []):
                lines.append(f"{frontier['task']} ({frontier['profile']}): {frontier['candidates']}")
        elif route == "cross_stage_composition":
            joint = rep.get("joint", {})
            lines.append(f"Jointly feasible candidates: {joint.get('feasible', [])}")
            lines.append(f"Feasible frontier: {joint.get('feasible_frontier', [])}")
        elif route == "parametric_families":
            for claim in rep.get("claims", []):
                details = claim["result"]
                lines.append(f"{claim['id']}: {details.get('status', 'see certificate')}"
                             + (f" at n={details['least_failure']}" if details.get("least_failure") is not None else ""))
        elif route == "stochastic_robustness":
            lines.append("Checked sections: " + ", ".join(key for key in rep if key != "version"))
        detail = rep.get("result")
        reason = rep.get("reason") or (detail.get("reason") if isinstance(detail, dict) else None)
        if reason:
            lines.append(f"Reason: {reason}")
        if not result["verified"]:
            lines.append(f"Checker: {result['checker']}")
        lines.append("Use --json for the full result or --out DIR to save the checked certificate.")

    elif route == "fixed_candidate_auditor":
        for audit in rep.get("audits", []):
            cid = audit["id"]
            st = audit["states"]
            cov = audit["coverage"]
            laws = audit["laws"]
            part = laws["partition"]
            cond = audit["conditioning"]
            ep = audit["epistemic"]
            coup = audit["coupling"]
            qual = audit["quality"]

            lines.append("")
            lines.append(f"--- Candidate: {cid} ---")
            lines.append(
                f"States:       {len(st['ambient'])} ambient, {len(st['legal'])} legal "
                f"| coverage: {'exact' if cov['exact'] else ('sound' if cov['sound'] else 'INVALID')}"
            )
            lines.append(
                f"Laws (A/L/E/U): A={part['A']}  L={part['L']}  E={part['E']}  U={part['U']} "
                f"| table_free={laws['table_free']}"
            )
            e_counts = {k: len(ep["partitions"][k]) for k in ("E0", "E1", "E2", "E3")}
            seps = [k for k, v in ep["separators"].items() if v is not None]
            lines.append(
                f"Epistemic:    E0={e_counts['E0']}  E1={e_counts['E1']}  E2={e_counts['E2']}  E3={e_counts['E3']} classes"
                + (f"  (strict separations: {', '.join(seps)})" if seps else "  (all regimes coincide)")
            )
            lines.append(
                f"Conditioning: task_radius={cond['task_radius']['value']}  "
                f"grid_margin={cond['grid_margin']['value']}  "
                f"drag_clearance={cond['drag_clearance']['value']}  "
                f"voronoi_margin={cond['voronoi_margin']['value']}  "
                f"viewport_ok={qual['viewport_ok']}"
            )

            ambient_pts = st["ambient"]

            def _pt(idx: int) -> str:
                if 0 <= idx < len(ambient_pts):
                    return f"#{idx}({', '.join(ambient_pts[idx])})"
                return f"#{idx}"

            # Collect actionable defects
            defects: list[str] = []
            if not cov["sound"]:
                defects.append(
                    f"Coverage failure: missing={cov['missing']} unknown={[ _pt(i) for i in cov['unknown'] ]} wrong_task={[ _pt(i) for i in cov['wrong_task'] ]}"
                )
            if laws["lookup_paths"]:
                defects.append(f"Table-cheat lookup path(s): {laws['lookup_paths']}")
            if part["U"]:
                defects.append(f"Unsupported law(s) (tier U): {part['U']}")
            for cue in audit["cues"]:
                if cue["warrant_bad"] or cue["meaning_not_semantic"]:
                    ref_txt = ""
                    if cue["refutations"]:
                        r0 = cue["refutations"][0]
                        ref_txt = (
                            f" | shortest drag refutation: {_pt(r0['start'])} "
                            f"--{r0['word']}--> {_pt(r0['end'])}"
                        )
                    defects.append(
                        f"Unwarranted cue {cue['id']!r}: bad_states={[_pt(i) for i in cue['warrant_bad']]}"
                        + (f" non_semantic_pairs={cue['meaning_not_semantic']}" if cue["meaning_not_semantic"] else "")
                        + ref_txt
                    )
                if not cue["observable"]:
                    pairs_fmt = [[_pt(a), _pt(b)] for a, b in cue["observation_bad_pairs"][:4]]
                    defects.append(f"Unobservable cue {cue['id']!r}: indistinguishable pairs={pairs_fmt}")
            if ep["illegal_moves"]:
                m0 = ep["illegal_moves"][0]
                defects.append(
                    f"Illegal gesture transition(s): {len(ep['illegal_moves'])} "
                    f"(first: {_pt(m0['state'])} --{m0['command']}--> ({', '.join(m0['target'])}))"
                )
            for vw in coup["views"]:
                if vw["status"] == "fail":
                    f0 = vw["first"]
                    cex = (
                        f"{_pt(f0['state'])}: pi(R(x))={f0['left']} != r(pi(x))={f0['right']}"
                        if isinstance(f0, dict)
                        else str(f0)
                    )
                    defects.append(
                        f"Non-commuting view repair {vw['id']!r}: {len(vw['bad'])} failing ambient state(s), "
                        f"least counterexample: {cex}"
                    )
            if coup["lens_failures"]:
                defects.append(f"Lens law failure(s): {len(coup['lens_failures'])} (first: {coup['lens_failures'][0]})")
            if coup["equivariance_failures"]:
                defects.append(
                    f"Lift equivariance failure(s): {len(coup['equivariance_failures'])} (first: {coup['equivariance_failures'][0]})"
                )
            for mod in audit["modalities"]:
                if not mod["adequate"]:
                    pairs_fmt = [[_pt(a), _pt(b)] for a, b in mod["bad_pairs"][:4]]
                    defects.append(f"Inadequate modality {mod['id']!r}: task-distinct collision pairs={pairs_fmt}")
            if cond["viewport_bad"]:
                defects.append(f"Viewport violation at legal state(s): {[_pt(i) for i in cond['viewport_bad']]}")

            if defects:
                lines.append(f"Defects ({len(defects)}):")
                for d in defects:
                    lines.append(f"  - {d}")
            else:
                lines.append("Defects (0):  None detected under the declared contract.")

        if rep.get("comparisons"):
            lines.append("")
            lines.append("--- Candidate Comparisons (21-axis exact Pareto) ---")
            for cmp_rec in rep["comparisons"]:
                lines.append(f"{cmp_rec['left']} vs {cmp_rec['right']}: {cmp_rec['verdict']}")
                if cmp_rec["verdict"] == "unavailable":
                    lines.append(f"  reasons: {cmp_rec['reasons']}")
                else:
                    if cmp_rec.get("left_advantages"):
                        lines.append(f"  {cmp_rec['left']} advantages:  {cmp_rec['left_advantages']}")
                    if cmp_rec.get("right_advantages"):
                        lines.append(f"  {cmp_rec['right']} advantages: {cmp_rec['right_advantages']}")
                    if cmp_rec.get("incomparable_coordinates"):
                        lines.append(f"  incomparable axes: {cmp_rec['incomparable_coordinates']}")

    elif route == "free_visual_proofs":
        chk = result["checker"]
        lines.append(f"Name:         {chk.get('name', rep.get('spec', {}).get('name', 'unnamed'))}")
        lines.append(f"Verdict:      {chk.get('verdict', chk.get('status'))}")
        if "all_inclusion_minimal_supports" in chk:
            lines.append(f"Min supports: {chk['all_inclusion_minimal_supports']}")
            lines.append(
                f"Stratification: {chk.get('canonical_cells')} canonical cells, "
                f"min_strata={chk.get('minimum_connected_strata')}, "
                f"min_profile_classes={chk.get('minimum_profile_classes')}"
            )
        if "tainted_constructor_count" in chk:
            lines.append(f"Post-hoc taint: {chk['tainted_constructor_count']} tainted constructor(s)")
        if "reason" in chk:
            lines.append(f"Detail:       {chk['reason']}")

    elif route == "carrier_discovery":
        chk = result["checker"]
        lines.append(
            f"Discovery:    {chk.get('observations')} table-free observations, "
            f"{chk.get('pareto_points')} Pareto-optimal carrier(s)"
        )
        for prof, pdata in rep.get("profiles", {}).items():
            status_p = pdata.get("status")
            extra = ""
            if status_p == "impossible" and pdata.get("obstruction"):
                extra = f" (obstruction: {pdata['obstruction'].get('kind')})"
            lines.append(f"  profile {prof:10s}: {status_p}{extra}")
        if rep.get("pareto"):
            lines.append("Pareto frontier (cost = [affine, euclidean, wiring]):")
            for pt in rep["pareto"][:5]:
                lines.append(f"  - cost={pt['cost']} observations={pt['observation_ids']} absorbed={pt['absorption']}")

    elif route == "multipoint_carrier_discovery":
        chk = result["checker"]
        profs = rep.get("profiles", [])
        realized = [p["key"] for p in profs if p.get("status") == "realized"]
        lines.append(
            f"Profiles:     {len(realized)}/{len(profs)} realized | "
            f"Pareto frontier: {chk.get('frontier', rep.get('frontier', []))}"
        )
        ua = rep.get("universal_affine") or {}
        if "dimension" in ua:
            lines.append(f"Univ. affine: dim={ua['dimension']} (collapsed={ua.get('collapsed')})")
        for p in profs:
            if p.get("key") in set(rep.get("frontier", [])):
                lines.append(f"  - {p['key']:20s} cost={p.get('cost')} absorbed={p.get('absorbed')}")

    elif route == "symbolic_auditor":
        chk = result["checker"]
        res = rep.get("result") or {}
        lines.append(
            f"Summary:      audits={chk.get('audits')} proofs={chk.get('proofs')} "
            f"comparisons={chk.get('comparisons')} queries={chk.get('queries')}"
        )
        for cand in res.get("audits", []):
            qual = cand.get("quality") or {}
            dim = qual.get("ambient_dimension")
            rep_info = cand.get("repair") or {}
            lines.append("")
            lines.append(f"--- Continuous Candidate: {cand.get('id')} (dim={dim}) ---")
            amb_ne = cand.get("ambient_nonempty")
            leg_ne = cand.get("legal_nonempty")
            amb_ok = amb_ne.get("exists") if isinstance(amb_ne, dict) else amb_ne
            leg_ok = leg_ne.get("exists") if isinstance(leg_ne, dict) else leg_ne
            lines.append(
                f"Domain:       ambient_nonempty={amb_ok} "
                f"legal_nonempty={leg_ok} "
                f"| table_free={cand.get('table_free')} "
                f"| repair_valid={rep_info.get('valid')}"
            )
            defects: list[str] = []
            if rep_info.get("available") and not rep_info.get("valid"):
                defects.append(f"Invalid continuous repair: maps_to_legal={rep_info.get('maps_to_legal', {}).get('holds')}, fixes_legal={rep_info.get('fixes_legal', {}).get('holds')}")
            for cue in cand.get("cues", []):
                w = cue.get("warrant") or {}
                u = cue.get("universal_on_legal") or {}
                rstat = cue.get("reachability_status")
                drag = cue.get("drag")
                if not w.get("holds", True):
                    cex = (w.get("counterexample") or {}).get("sample")
                    drag_txt = (
                        f" | drag refutation ({drag['kind']}): {drag['start']} -> {drag['end']}"
                        if isinstance(drag, dict)
                        else ""
                    )
                    defects.append(f"Unwarranted continuous cue {cue['id']!r}: counterexample={cex}{drag_txt}")
                elif not u.get("holds", True):
                    drag_txt = (
                        f" ({drag['kind']}: {drag['start']} -> {drag['end']})"
                        if isinstance(drag, dict)
                        else ""
                    )
                    lines.append(f"  cue {cue['id']!r}: warranted, non-universal [{rstat}]{drag_txt}")
                else:
                    lines.append(f"  cue {cue['id']!r}: universal & warranted")
            for vw in cand.get("views", []):
                if vw.get("commutes") is False:
                    wt = vw.get("witness")
                    if isinstance(wt, dict) and wt.get("state") is not None:
                        defects.append(
                            f"Non-commuting continuous view {vw['id']!r}: "
                            f"state={wt.get('state')} pi(R(x))={wt.get('left')} != r(pi(x))={wt.get('right')}"
                        )
                    else:
                        cex = ((vw.get("proof") or {}).get("counterexample") or {}).get("sample")
                        defects.append(f"Non-commuting continuous view {vw['id']!r}: CAD counterexample={cex}")
                else:
                    lines.append(f"  view {vw['id']!r}: {vw.get('status')}")
            for mg in cand.get("margins", []):
                if not mg.get("quantization_safe"):
                    defects.append(
                        f"Margin {mg['id']!r} not quantization-safe: lower_bound={mg.get('lower_bound')} "
                        f"zero_infimum={mg.get('zero_infimum_certified')}"
                    )
                else:
                    lines.append(
                        f"  margin {mg['id']!r}: quantization_safe=True (lower_bound={mg.get('lower_bound')}, "
                        f"safe_radius_sq>={mg.get('safe_radius_squared_lower_bound')})"
                    )
            for qz in cand.get("quantizers", []):
                ok_q = qz.get("adequate", qz.get("collision_free"))
                if ok_q is False:
                    defects.append(f"Quantizer {qz['id']!r}: task collision detected")
                else:
                    lines.append(f"  quantizer {qz['id']!r}: ok={ok_q}")
            if defects:
                lines.append(f"Defects ({len(defects)}):")
                for d in defects:
                    lines.append(f"  - {d}")
            else:
                lines.append("Defects (0):  None detected across the continuous domain.")

        for pr in res.get("proofs", []):
            lines.append("")
            lines.append(f"--- Premise-Driven Visual Proof: {pr.get('id')} ---")
            lines.append(f"Verdict:      {pr.get('status')}")
            lines.append(f"Min supports: {pr.get('minimal_supports')}")
            cons = pr.get("construction")
            if isinstance(cons, dict) and cons.get("program"):
                lines.append(f"Construction: {json.dumps(cons['program'], sort_keys=True)}")
            cex = pr.get("counterexample")
            if isinstance(cex, dict) and cex.get("sample") is not None:
                lines.append(f"Counterexample: sample={cex.get('sample')} (dim={cex.get('dimension')})")

        if res.get("comparisons"):
            lines.append("")
            lines.append("--- Continuous Candidate Comparisons (7-axis exact Pareto) ---")
            for cmp_rec in res.get("comparisons", []):
                lines.append(f"{cmp_rec.get('left')} vs {cmp_rec.get('right')}: {cmp_rec.get('verdict')}")
                if cmp_rec.get("left_advantages"):
                    lines.append(f"  {cmp_rec['left']} advantages:  {cmp_rec['left_advantages']}")
                if cmp_rec.get("right_advantages"):
                    lines.append(f"  {cmp_rec['right']} advantages: {cmp_rec['right_advantages']}")

    elif route == "interactive_repair":
        schema = rep.get("schema", "")
        lines.append(f"Regime:       {schema}")
        if "status" in rep:
            lines.append(f"Status:       {rep['status']}")
        if "frontier" in rep and isinstance(rep["frontier"], list):
            lines.append(f"Frontier:     {len(rep['frontier'])} Pareto-optimal repair/design(s)")
        if rep.get("obstructions"):
            obs = rep["obstructions"]
            if isinstance(obs, list):
                lines.append(f"Obstructions: {[o.get('kind', o) if isinstance(o, dict) else o for o in obs]}")
            else:
                lines.append(f"Obstructions: {obs}")
        if "grid_margin" in rep and isinstance(rep["grid_margin"], dict):
            lines.append(
                f"Affine opt:   grid_margin={rep['grid_margin'].get('value')} (attained={rep['grid_margin'].get('attained')})  "
                f"task_radius={rep.get('task_radius', {}).get('value')} (attained={rep.get('task_radius', {}).get('attained')})"
            )

    elif route == "multistep_visual_proofs":
        lines.append(f"Verdict:      {rep.get('status')}")
        if rep.get("depth") is not None:
            lines.append(f"DAG depth:    {rep.get('depth')}")
        sup = rep.get("minimal_supports") or rep.get("supports")
        if isinstance(sup, dict):
            lines.append(f"Supports:     {sup}")
        elif sup is not None:
            lines.append(f"Min supports: {sup}")
        if rep.get("counterexample") is not None:
            lines.append(f"Counterexample: {rep['counterexample']}")

    elif route == "algebraic_carrier_discovery":
        struct = rep.get("structure") or {}
        fams = rep.get("families") or {}
        all_cands: dict[str, dict[str, Any]] = {}
        total_obs = 0
        for fam, fdata in fams.items():
            for idx, c in enumerate(fdata.get("candidates") or []):
                all_cands[f"{fam}:{idx}"] = c
            total_obs += len(fdata.get("obstructions") or [])
        frontier_ids = rep.get("frontier") or []
        lines.append(
            f"Size:         |A|={struct.get('n')}  SI factors={len(struct.get('factors') or [])}  "
            f"candidates={len(all_cands)}  frontier={len(frontier_ids)}"
        )
        for fid in frontier_ids:
            c = all_cands.get(fid, {})
            lines.append(
                f"  - {fid:14s} family={c.get('family')} dim={c.get('dimension')} "
                f"cost={c.get('cost')} absorbed={len(c.get('absorbed') or [])}"
            )
        if total_obs:
            lines.append(f"Obstructions: {total_obs} family/field obstruction(s)")

    elif route == "compositional_carriers":
        cands = rep.get("joint_candidates") or rep.get("candidates") or []
        front = rep.get("frontier") or []
        obs = rep.get("coupling_obstructions") or rep.get("obstructions") or []
        lines.append(
            f"Compositional: {len(cands)} joint candidate(s), {len(front)} Pareto frontier witness(es), "
            f"{len(obs)} coupling obstruction(s)"
        )
        for fid in front[:5]:
            if isinstance(fid, dict):
                lines.append(f"  - cost={fid.get('cost')} id={fid.get('id')}")
            else:
                lines.append(f"  - frontier witness: {fid}")

    elif route == "guarded_3d_proofs":
        lines.append(f"Verdict:      {rep.get('status')}")
        cover = rep.get("cover") or rep.get("proof") or {}
        if isinstance(cover, dict) and cover.get("branches"):
            lines.append(f"Branches:     {len(cover['branches'])}")
        if rep.get("supports") is not None:
            sup = rep["supports"]
            if isinstance(sup, dict) and "minimal" in sup:
                lines.append(f"Min supports: {sup['minimal']}")
            else:
                lines.append(f"Supports:     {sup}")
        if rep.get("obstruction") is not None:
            lines.append(f"Obstruction:  {rep['obstruction'].get('kind', rep['obstruction']) if isinstance(rep['obstruction'], dict) else rep['obstruction']}")

    elif route == "task_carrier_synthesis":
        chk = result["checker"]
        lines.append(
            f"Summary:      quotients={chk.get('quotients', len(rep.get('quotients') or []))}  "
            f"candidates={chk.get('candidates', len(rep.get('candidates') or []))}  "
            f"linked={chk.get('links', len(rep.get('linked_views') or []))}  "
            f"obstructions={chk.get('obstructions', len(rep.get('obstructions') or []))}"
        )
        if rep.get("modality_flips"):
            lines.append(f"Modality flips: {len(rep['modality_flips'])}")
        if rep.get("linked_dominance"):
            lines.append(f"Linked dominance witnesses: {len(rep['linked_dominance'])}")

    elif route == "nonlinear_repair":
        chk = result["checker"]
        lines.append(f"Verdict:      {rep.get('status')}")
        lines.append(
            f"Certificates: {chk.get('verified_certificates', len(rep.get('certificates') or []))} verified  |  "
            f"Plans: {chk.get('verified_plans', len(rep.get('plans') or []))}  |  "
            f"Frontier: {len(rep.get('frontier') or [])}"
        )
        if rep.get("decisions"):
            lines.append(f"Decisions:    {rep['decisions']}")

    elif route == "multisorted_pipeline":
        lines.append(
            f"Scenes:       {rep['scene_count']} synthesized, "
            f"{rep['qualifying_d2_well_posed_count']} qualifying & D2 well-posed"
        )
        lines.append(f"Pareto IDs:   {rep['joint_pareto_scene_ids']}")
        for sc in rep["scenes"]:
            ga = sc["geometry_audit"]
            ab = sc["absorption"]
            lines.append(
                f"  - scene {sc['scene_id']} ({sc['carrier']}): "
                f"absorbed={ab['absorbed_law_set']}  "
                f"d2_well_posed={ga['d2_well_posed']}  "
                f"precond_margin_sq={ga.get('preconditioned_margin_sq')}"
            )

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit a fixed interactive diagram candidate, visual proof, or opaque finite structure."
    )
    parser.add_argument("input", type=Path, help="Path to specification JSON file.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit full verified JSON output.")
    parser.add_argument("--out", type=Path, default=None, help="Optional directory to write lowered input and verified report.")
    args = parser.parse_args(argv)
    try:
        result = run_audit(args.input, out_dir=args.out)
    except (AuditSpecError, RuntimeError, OSError, json.JSONDecodeError) as exc:
        sys.stderr.write(f"audit error: {exc}\n")
        return 2
    if args.as_json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(format_summary(result))
    return 0 if result["verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
