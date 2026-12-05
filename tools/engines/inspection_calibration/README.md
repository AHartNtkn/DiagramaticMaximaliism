# Choose a calibration by the reading it changes

Two layouts may preserve exactly the same mathematical information while producing different measurements. Use a known pattern to discriminate between instrument settings only when the answer affects which layout to deploy.

From the repository root run

```sh
python3 tools/dm.py run inspection_calibration examples/line.json /tmp/line-layout.json --html /tmp/line-layout.html
python3 tools/dm.py check inspection_calibration examples/line.json /tmp/line-layout.json
python3 tools/dm.py run inspection_calibration examples/cross.json /tmp/cross-layout.json --html /tmp/cross-layout.html
python3 tools/dm.py check inspection_calibration examples/cross.json /tmp/cross-layout.json
```

**Line instrument.** Give the number of registered glyphs, the task (exact subset or integer hull) and the observed comparator bits. The instrument has central gain 1, nearest gains a and b, with 0 ≤ b ≤ a < ½, threshold ½ and zero influence beyond distance two. The negative center report on the pattern 1101 at positions −2, −1, 0, 1 establishes 2a+b < ½. Leave out the four-neighbor report to obtain the next trial. A positive center reading on 11011 means that a run of five possible glyphs can turn a native zero into an apparent one. Every layout with runs of length at most four then supports exact subset readback. For nine glyphs the minimum span is eleven. Changing the task to the integer hull makes the compact layout optimal because filling such an interior hole leaves the extremes intact. The span calculation assumes positive movement cost and a registered full scan. Gains are stationary throughout calibration and use.

**Finite alternatives.** Give a list of candidate layouts, their full-scan costs and finitely many possible instruments. The planar example interprets integer gains by squared distance between registered centers; each instrument returns a threshold bit. The procedure enumerates legal subsets, derives actual report collisions, and determines the least-cost exact layouts separately for each instrument. It searches all permitted single-site calibration readings on known payloads and returns a tree minimizing the worst-case number of equally priced trials until a common optimal decision exists. A site in the five-point cross with four lit neighbors distinguishes the two settings. Setting `calibrate` to `false` on that layout leaves the spaced layout available but prevents determining which layout is optimal. The obstruction names the indistinguishable settings.

The finite search can be exponential in both glyph count and number of candidate instruments. Its trial planner can consume other finite deterministic channels once their permitted trials, predicted responses and optimal actions have been justified. Stating a channel family and knowing the registration and deployment conditions are substantive inputs. The supplied runs are software instrument readings. Claims about people require observations of people performing the native task.

[Proof, costs and independent checks](../../../archive/docs/research/addressed/Q168.md)
