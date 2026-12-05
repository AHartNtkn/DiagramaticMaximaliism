# Q178 — complete resolution and reproduction

Start with `Q178-resolution.md` for the proofs and scope. Open `Q178-explorer.html` in a browser for the self-contained interactive reader. No server, account, network request or external JavaScript package is used by the explorer.

## Reproduce the mathematical examples

Python 3.10 or later, standard library only:

```sh
python3 q178_verify.py
```

This regenerates `verification.json`. It derives native support families, tracks the specified selection histories, enumerates authorized primitive deletion scripts, and checks the finite safety and quotient algorithms against separate oracles.

## Check the current explorer source

Node.js, no external packages:

```sh
node q178_engine_verify.cjs
node q178_ui_verify.cjs
```

The first checker loads the JavaScript from the adjacent HTML and exercises its native mathematics and state transitions. The second exercises the actual button handlers in a minimal DOM harness. These checks do not claim browser-layout or accessibility certification. The delivered static figures were visually inspected.

## Use the reader

### Graph control

1. Open the graph tab and select the support `{u, v, w, z}`.
2. Optionally apply the membership obligation for `u` or `w`.
3. Delete edge `{u, v}` using its native deletion button.
4. Inspect the exact continuation family and the membership table.
5. For an intervention, choose one exact support, preview its internal-edge erasure, inspect or reorder the primitive script, then execute that displayed script.

The source effect is written next to the action. The family is never silently reduced to its first displayed member. An ended selection remains ended until a fresh selection is made.

The unfamiliar graph and the history counterexample are available as presets. Editable JSON accepts other finite graphs with up to eight vertices.

### Equation control

1. Open the equation tab and select `{a, b}`.
2. Replace row `b` by `x + y = 1` with the provided native operation.
3. Inspect the two derived explanations and their exact native memberships.
4. With rows `a,b` protected and budget two, derive repairs.
5. Compare deletion sets `{c,d}` and `{c,e}`, whose resulting assignments differ in `z`.
6. Enable the final requirement that every solution has `z = 0` to retain only `{c,e}`. Execute a displayed, explicitly chosen primitive order.

The report and Python verifier also prove and check the separate obligation that native row `d` remain present throughout a script. That obligation and the explorer's semantic final requirement have the same result on this example, but are not identified in general. A verified successful repair is displayed as `Resolved`, with no current inconsistency witness.

Editable JSON accepts other systems with up to eight row IDs and six binary variables. Row IDs remain distinct even when equations are equal.

## Figures

The PNG files are readable previews; the SVG files retain exact vector text and drawing elements. To regenerate all three pairs from the verified trace data, use Python with Matplotlib installed:

```sh
python3 make_figures.py
```

## Scope

The report proves a terminating construction for finite support-task briefs with native-use predicates, finite task memory, exact native acts, authority and resource bounds, and sequential response semantics. It also proves the information and symmetry obstructions when a purpose or choice is not determined.

The executable implements the support/continuation/deletion fragment, the generic finite safety kernel, and the labelled behavioral quotient, with complete concrete graph and equation examples. It is not a natural-language intention inferencer or a claim that arbitrary infinite native programs admit exact automatic intervention synthesis.

`Q178-request-01.md` is the original request. `MANIFEST.json` records SHA-256 hashes for the delivered files, excluding the manifest itself and the ZIP container.

