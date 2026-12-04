# Work on one mathematical subject

Use a subject record when you want to return to the same mathematics, inspect several proposed views, or find out what a change does to an earlier conclusion. Start from one of the supported native inputs. An input can specify the purpose, or leave the choice open. The record keeps the supplied source, named claims about it, their evidence, the checked figures and any capabilities you want to track.

## Open a subject before choosing a task

```sh
python3 tools/dm.py subject open tools/engines/action_views/examples/register.json /tmp/register-study --need actual-history
python3 tools/dm.py subject show /tmp/register-study
```

Open the printed `index.html` to inspect the reader's choices and their evidence. In this register, seeing `01` go to `10` still leaves two possible effects. Trying the same two effects on `10` produces `00` and `01`. A different question is what happens if the actual last command is undone. The empty word and two turns have the same effect and different histories. Keeping a stream or a reference to its prefix would make that undo meaningful. The source gives commands and states, and the procedure illustrates uses a designer might choose.

## Revise the source, purpose or display

```sh
python3 tools/dm.py subject open tools/examples/briefs/auxiliary-witnesses.json /tmp/relation-study
python3 tools/dm.py subject refresh /tmp/relation-study --resolution 3
python3 tools/dm.py subject show /tmp/relation-study --json
```

At two SVG units the six-state relation can be read from either wire layout or the matrix. At three units the wire strokes fall below the threshold. The checked witness family still represents the same source relation, and the matrix still establishes all fifteen pairs. To change the relation or its witness task, pass `--source edited-brief.json` on refresh. The record gives changed pairs in the names of the original states. Compare the mathematical representation and the actual rendering under the same task. [Layout choices and their effect on evidence](../docs/domain-problems/witness-layouts.md)

| Mathematical input | What the record lets the designer inspect |
| --- | --- |
| An ordered Boolean dependency graph or linear calculation modulo three, with a gate workload | Switch named vertices, inspect endpoint answers and replay a native path or coefficient calculation under a changed source. [Intervention brief](examples/briefs/source-interventions.json) · [Transfer diagram](engines/source_interventions/README.md) |
| A native finite command table | Complete effects, individual images, compatible histories, and a choice of reading. [Action source](engines/action_views/examples/register.json) |
| A finite symmetric irreflexive relation | A direct adjacency view and shared witnesses. Compare deciding a relation with exhibiting a common mark. Use a design brief to select the purpose, or a native relation to see alternatives. [Relation source](examples/briefs/auxiliary-witnesses.json) |
| A supported polynomial model, window, task and reader | A global chart, source-coordinate decoders and collision witnesses. On the calibration curve, narrowing the setting window to [0, 1/2] excludes both old witness states. The chart survives. The comparison of recovering the setting from the loss becomes inconclusive in the polynomial decoder search. [Calibration brief](examples/briefs/calibration.json) · [Chart assumptions](../docs/domain-problems/carrier-readings.md) |
| Effective relative luminance and an ordinary-text contrast requirement | Which foreground intervals pass the original ratio and which disappear when the background changes. [Contrast workflow](../docs/domain-problems/text-contrast.md) |
| Text consisting of ASCII letters and Regional Indicators | Select a cluster, locate its boundaries in the source, and compare the derived state diagram with a direct parity reader. [Unicode example, conformance scope and costs](grapheme_trial/README.md) |

## Check the same interventions on a changed source

The relay brief asks whether a request can be delivered after disabling the north relay and then the south relay. Open it, add a direct dependency from request to collector, and replay the same interventions and endpoints.

```sh
python3 tools/dm.py subject open tools/examples/briefs/source-interventions.json /tmp/relay-study
python3 - <<'PYTHON'
import json
from pathlib import Path

brief = json.loads(Path("tools/examples/briefs/source-interventions.json").read_text())
brief["source"]["edges"].append([0, 3, 1])
Path("/tmp/relay-bypass.json").write_text(json.dumps(brief))
PYTHON
python3 tools/dm.py subject refresh /tmp/relay-study --source /tmp/relay-bypass.json
```

With both relays disabled, the original source loses delivery. The changed source exhibits the native path request → collector → delivered. The revision card names the gates, compares the answers and links the evidence. The diagram also accepts other legal interventions and endpoint choices. For linear calculations the record gives the coefficient modulo three and can show how the named intermediate values account for cancellation. Changing the algebra, the named query or the requested evidence changes the comparison contract. [Input format, evidence and costs](engines/source_interventions/README.md)

## Read the result

A **covered** claim has evidence for the question written on its card, including when the answer to a feasibility question is negative. A **partial** claim has an unresolved condition. A **missing** claim identifies a required resource or supported construction that is absent. A **choice** asks the designer to select a purpose or trade-off. Inspect the claim's detail and evidence before using its status to support another design.

Use `--need CLAIM_ID` on open or refresh to follow a named claim. Use a phrase for an additional requirement that the current method does not assess. The record keeps that phrase **unassessed** until it is bound to a supported claim. Supplying `--need` again replaces the list, and `--clear-needs` clears it. A tracked requirement records the designer's interest. To change the mathematical task itself, revise the source brief.

Each completed run contains `source.json`, `record.json`, an offline `index.html` and a `views/` directory with the evidence. `show` reopens the latest completed run, including after the directory has moved. `refresh` uses its saved input unless you pass a revised file. A failed refresh leaves the previous run available. A concurrent refresh may ask to be retried against the completed result. The methods in the table define which dependencies they can recheck. Other native inputs and combinations still require their own mathematical interpretation. [Library by design decision](library.md)
