# Recover laws from a proposed geometric medium

Give a case describing a substrate, a table of operations, or a family of candidate coordinate or pane systems. The case selects a defined inverse problem. Examples include recognizing a Latin Alexander table, testing a submodular base-polytope criterion, and finding the smallest cover of specified laws by admissible panes. Each record identifies the native operations, surviving laws, recovered parameters or failure witnesses required by its case.

Use the [specification collection](examples/specifications.json) as the format reference. The verifier recomputes the exact records and can bind them to the original inputs. This procedure supports the listed finite and symbolic classes. The guarantees depend on the declared interface. Some unrestricted embedding questions are undecidable.

For the forward question, [the built-in finite checks](q56_verify.py) exercise laws of particular wire, array, order and other representations. Run them separately from the inverse verifier.

Run from the repository root.

```sh
d=tools/engines/law_absorption
python3 "$d/q56_verify.py"
python3 "$d/Q67-verifier.py" analyze "$d/examples/specifications.json" > /tmp/dm-absorption.json
python3 "$d/Q67-verifier.py" verify /tmp/dm-absorption.json --specifications "$d/examples/specifications.json"
```
