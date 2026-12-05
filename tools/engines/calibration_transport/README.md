# Transfer a calibration between drawings

A native reading can be the same in two media even when their instruments respond differently. Start with a registered drawing, a law connecting physical samples to the instrument, and observations actually obtained. Pull the sampling points back through the two renderings. A conclusion transfers if every admissible instrument still consistent with the observations supports it.

From the repository root run

```sh
python3 tools/dm.py run calibration_transport examples/exposures.json /tmp/transferred.json --html /tmp/transferred.html
python3 tools/dm.py check calibration_transport examples/exposures.json /tmp/transferred.json
python3 tools/dm.py run calibration_transport examples/history.json /tmp/history-reading.json --html /tmp/history-reading.html
python3 tools/dm.py check calibration_transport examples/history.json /tmp/history-reading.json
```

**Apply a physical law to different pixel shapes.** The exposures format supplies pixel coordinates (optionally with rational radiance), sample coordinates, groups of tap offsets sharing an unknown bounded gain, and a threshold. The self tap has unit gain. An observation is either a raw rational signal or the bit indicating that the signal is at least the threshold. Provide a target sample and any available binary calibration trials. The compiler derives each signal from the actual pixels. It finds a minimum worst-case number of equally priced extra trials to identify the target bit, or exhibits two instrument settings giving opposite target readings after the same complete trial transcript. The drawing shows the occupied sites and registered sample; use the numeric inputs for radiance. Search enumerates vertices of bounded rational gain regions and can grow exponentially.

In the example the raw source reading fixes the sum of the west and east gains to one. The target square samples only the east gain. A widened stroke yields the decisive reading. Remove that trial: a west-gain reading of one still permits east gains on both sides of the comparator decision, because equality returns one. Moving the target registration can make the existing evidence sufficient without another trial.

**Compare complete native histories.** Two successive rows of binary swaps determine which panel endpoints have changed. The wire drawing records the two stages. The area drawing records initial-stage and endpoint bits. The history format takes the native bits, the task, and whichever comparator readings are available from the prepared source coupon. Its instrument has the fixed tap geometry, calibrated first gains and nine residual gain settings in the worked construction. At thirteen panels, a positive D reading selects thin wires at 132.3 ticks for exact endpoints. Changing the task to `hull` makes a thirteen-column compact grid sufficient at 98.3 ticks before common preparation. The builder reads the selected rendering under every surviving gain and checks the native result. It can instead show the source trial needed to proceed. A direct grid trial has the same acquisition price in the worked setup.

Physical registration, common radiance, and the response law are warranted inputs. An unmeasured gain specific to the second medium can defeat the transfer even with the same instrument. The figures and observations here use exact simulated instruments. [Proof, raw drawings, and independent controls](../../../archive/docs/research/addressed/Q168-round-02.md)
