# Q197 deliverables

## Use the result

- `Q197-resolved.md`: complete construction, proofs, costs, alternatives, changed-source example, cycle accounting, and evidence boundaries.
- `Q197-reader.html`: standalone offline discovery encounter. It shows three observations, accepts a dictionary and new predictions, and reveals values and proof only after submission.
- `Q197-figure.png` and `Q197-figure.svg`: exact static records of the three observations, with no native numeric labels.
- `Q197-baselines.md`: complete matched discovery, reflection, symbolic, labelled, and direct-instruction treatments and answer keys.

For an unassisted attempt, open only the reader page first. It is a learning exercise rather than a security boundary; inspecting the source or the other files reveals the answers.

## Reproduce mathematical checks

Use Python 3.10 or newer. These checks use only the standard library:

```bash
python3 Q197-verify.py --materials Q197-synthesis.json --output Q197-verification.json
python3 Q197-symbolic.py --output Q197-symbolic-verification.json
```

The first verifies the dictionary counts, all 15 possible pair-query locations and their subsets through size three, the native-label/gcd-observation Pareto frontier, all 36 gcd/lcm/divisibility pairs, the mirror and concise cyclic-row permutation, the divisor-of-6 ambiguity and anchor, cycle controls through eight states, and the synthesized drawing data. The second certifies the minimum arithmetic formula within its explicitly bounded grammar.

## Rebuild the figure and lesson

Matplotlib is required for rendering:

```bash
python3 Q197-build.py
```

The builder derives the order and joins from the native gcd table, checks distributivity, derives join-irreducibles and chain coordinates, searches for a shortest identifying lesson against all 720 bijections, and renders the static figure. It cross-checks the result against `Q197-materials.json`.

`Q197-synthesis.json` records the generated coordinates, native values, and lesson search. `Q197-materials.json` records the reader-facing instruction, test questions, and comparison messages. The two verification JSON files contain the completed finite checks. No generated result is evidence of human acquisition.

The reader page's JavaScript syntax and embedded points, values, observations, questions, and instruction were checked against the verified materials. A browser execution test was unavailable because the runtime had no installed browser binary. The static mathematical figure was rendered and visually inspected. This limitation concerns page execution testing, not the mathematical proofs or the completed exhaustive checks.
