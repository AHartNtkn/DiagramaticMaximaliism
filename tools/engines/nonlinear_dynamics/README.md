# Derive views from nonlinear equations

Specify equations, parameter assumptions, domain and queries in one of the [symbolic input families](q60/specs/). Supported inference rules cover planar flows, convex functions, algebraic curves and distributions. Their witnesses can give invariants and phase information, conjugate and support views, or curve and distribution data. The certificate includes the primitive derivation trace.

For the absolute-value function the dual variable has a bounded admissible interval. The example asks for the conjugate, support envelope and equality information. An `uncertified` diagnostic identifies an unsupported derivation and supplies its partial trace. It leaves the original question open. [Python dependency](q60/requirements.txt)

Run from the repository root.

```sh
d=tools/engines/nonlinear_dynamics/q60
python3 "$d/synthesize.py" "$d/specs/convex_abs.json" --out /tmp/dm-conjugate.json
python3 "$d/checker.py" "$d/specs/convex_abs.json" /tmp/dm-conjugate.json
```
