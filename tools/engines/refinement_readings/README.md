# Refine a reading on one selected specimen

A specimen has fixed rational affine laws. You may buy progressively narrower interval readings of specified linear probes. Ask for the sign of a form, a native member of a finite family whose form is positive, or the first such member in a supplied order. The compiler derives how the probes bear on the task. Each panel records the selected specimen, the bounds the observations warrant, and the next probe or stopping evidence.

From the repository root, run

```sh
python3 tools/dm.py run refinement_readings examples/sum.json examples/specimen.json /tmp/refinement.json --html /tmp/refinement.html
python3 tools/dm.py check refinement_readings examples/sum.json /tmp/refinement.json
```

Open the HTML. For the supplied specimen the sum panel tightens the sum probe three times. Its final interval is [1/16, 3/16], which certifies a positive sum. Substitute `examples/difference.json` in both commands. The same specimen and instruments now call for information about the two components. Use `--limit 0` on the build to see what the initial observations warrant. A preview can stop with the reading unresolved.

The source file supplies the native linear laws, task, probe rows, prices and a stable specimen identifier. The fixture simulates a lawful source. Only the probe service sees its hidden coordinates. A service may instead implement `read(probe_id, level)` and return a nested rational interval of width at most 2⁻ˡᵉᵛᵉˡ for that same specimen. The checker replays reported intervals without consulting the fixture.

The resulting intervals are sharp for jointly consistent reports on the affine laws. An invisible null direction gives an explicit access obstruction for an unpromised sign. An observable strict sign away from zero eventually has finite evidence. At zero, even arbitrarily narrow intervals can still allow both signs. Selecting the first positive form may require ruling out an earlier exact zero. A promised positive witness can be easier to find. The prices rank immediate guaranteed decreases of a width bound. Sequences of individually unhelpful cheap observations can beat that choice in total cost.

[Mathematical analysis and checks](../../../archive/docs/research/addressed/Q161.md)
