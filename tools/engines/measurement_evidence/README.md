# Read order and threshold evidence on noisy marks

A designer has named measurements in the unit interval and wants a reader to compare two of them after loading the display. Exact positions of close measurements may collapse to the same site. This engine constructs marks that preserve their order in a declared fixed-address device. A finite menu of signed-gap thresholds can be declared before loading.

For a gap $x_j-x_i>t$, the loader needs the order of $x_i+t$ and $x_j$. It generates every named measurement plus each public threshold, including zero, then counts the number of **distinct** generated values below each term. These dense ranks recover equality and strict order even with ties. Each rank is a reusable mathematical witness. The methods author supplies this choice of witness, the allowed query forms and the uniform rank-field policy.

## Run a threshold experiment

The example has values $11/32,11/32,17/32,24/32$ and threshold $13/32$. Each lane stores one dot at an integer site between 0 and 7; an inspection can report a site one step to either side. The allowed code sites are 0, 3 and 6. Two base-three digits per rank suffice for the eight generated terms. Acquisition pays for each inspected lane and each page opening. [Example source and trials](examples/calibration.json)

```sh
python3 tools/dm.py run measurement_evidence examples/calibration.json /tmp/measurements.json --svg /tmp/ranks.svg
python3 tools/dm.py check measurement_evidence examples/calibration.json /tmp/measurements.json
```

The SVG illustrates page zero; add `--page 1` for page one. The mathematical guarantee uses the idealized device below. The example gap is exactly the threshold. The first trial reads four digits across two pages and recovers rank 2 for both $x_0+13/32$ and $x_3$. The gap is therefore **not strictly above** the threshold. The positive rank for $x_3$ also proves that measurement 3 is not minimal: here zero is the least shift, so a minimum original measurement would have rank zero. This further answer requires no new inspection. Changing only the last measurement to $8/32$ leaves the gap verdict false and makes measurement 3 minimal. Changing it to $25/32$ makes the gap verdict true.

![Public addressed lanes for the first two shifted terms. The dots encode one digit per lane.](examples/calibration.svg)

## Supply a new subject and ask a late question

- `source` is a nonempty array of exact rational values in $[0,1]$ written as integers or fraction strings. Names are zero-based array positions. `thresholds` is an optional finite array of rational offsets, with zero included implicitly.
- `device` gives nonnegative integer `width` and `error`, and positive integer `lanes` per page and `pages` available. At fixed addresses the only varying datum is an integer site. The reader may acquire any integer within the closed error interval around that site. Errors can be correlated or adversarial.
- `trials` is optional. Each trial names a `query` and can specify `options` including integer `read_budget`, `view_budget`, and a bounded integer or cyclic list `noise` for simulation. `full_witness: true` requests all digits of the target rank fields even if the answer is already certain. Each trial's `reuse` array asks more questions of the observations already acquired. Neither synthesis nor loading sees the trials.
- Questions include `{"kind":"compare","i":0,"j":1}`, returning −1, 0 or 1; `{"kind":"gap_gt","i":0,"j":1,"t":"1/4"}`; and `{"kind":"minimum","i":0}`. With zero as the only offset, `{"kind":"count_between","i":0,"j":1}` counts distinct original values strictly between the endpoints. An undeclared threshold or a count with other offsets yields `unsupported`.

To try a new question using only paid evidence, create a JSON document containing precisely `public`, `query` and `observations` from the output, substituting your new query. The reader accepts neither exact source values nor nominal scene sites.

```sh
python3 -I tools/engines/measurement_evidence/fields.py read < reader-input.json
```

## Interpret the guarantees

For width $W$ and error $e$, spacing positions by $2e+1$ yields $K=1+\lfloor W/(2e+1)\rfloor$ reliable symbols per lane. Each block of $2e+1$ consecutive sites has a common possible observation. This bounds arbitrary multi-lane codes by $K^R$ reliable states in $R$ lanes, and the product of the separated sites attains the bound. If there are $M$ generated terms, the uniform constructor uses $d=\lceil\log_K M\rceil$ digits per term for $K\ge2$, or zero digits when $M=1$. When all $Md$ lanes fit, any supported two-field question is definite after at most $2d$ inspections with enough paid page openings. Loading requires exact addition and sorting. Replacing the source requires reloading. The reader materializes candidate ranks consistent with its observed digits.

`definite` means the reported evidence implies the answer for every genuine compatible source. `unknown` can arise from missing observations or from the reader ignoring dependencies between rank fields. `inconsistent` reports a detected violation of the reading convention. `budget_exceeded` and `no_uniform_code` describe the chosen independent rank fields. For example, three names have thirteen possible weak orders. Two four-symbol lanes can store a joint index of those orders, while this program allocates three lanes. This alternative trades local rank access for decoding an entire order. [Proof, testing and comparison](../../../archive/docs/research/addressed/Q131.md)
