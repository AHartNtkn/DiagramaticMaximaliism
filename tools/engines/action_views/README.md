# Derive related views from a table of actions

Give the states of an object and the effect of each native command on every state. What else could a designer depict? A command history has an effect on every possible starting state. Observing its outputs on only a few states can merge several effects. Several different pairs of an effect and an output can also have the same set of possible starts. The engine constructs these members and their correspondences from the command tables.

## Follow a selection across views

The example is a two-bit register. One command exchanges its bits, and another clears the first bit. A designer interested in the source subset `{10,11}` can ask which combinations of effect and output pick out exactly these two initial states.

Run from the repository root with Python 3.10 or later.

```sh
python3 tools/dm.py run action_views examples/register.json /tmp/register.json
python3 tools/dm.py check action_views examples/register.json /tmp/register.json
d=tools/engines/action_views
python3 "$d/selection.py" "$d/examples/register.json" /tmp/register.json --members 10 11 --svg /tmp/register-fibre.svg
python3 "$d/render.py" "$d/examples/register.json" /tmp/register.json /tmp/register-views.md
```

![The two effects picking out the same initial subset send it to different outputs.](examples/register-fibre.svg)

The dark segments are the four compatible execution records. In one panel both selected states go to `01`. In the other they both go to `10`. Guessing an arbitrary pairing between the two effects and the two outputs would also admit two impossible pairings. The program keeps the joint rows when applying a selection. Add `--start 11` to keep one initial state or `--output-state 10` to narrow the output. Supply `--history turn turn` instead of a membership query to retain the two actual commands. Its effect is the identity, as is that of the empty history, but undoing it returns the prefix `turn`. Without the history, each effect record gives only one *possible* shortest word realizing it.

## Use your own source

Supply a JSON object with exactly `states` and `commands`. The states are distinct nonempty strings. Each command has a distinct nonempty `name` and a total `table` of zero-based output-state indices in the order of the input states. A subject must have at least one state. An empty command list produces just the identity effect. Use an absolute source path with `dm.py` for an external input. [Register source](examples/register.json)

* **Effects and profiles.** A history determines a function on the source states. For each nonempty set of initial states, an observation profile records the corresponding tuple of outputs. A translation is a function precisely when every effect giving the same source observation also gives the same target observation. Otherwise the report gives all possible targets and a pair of separating effects.
* **Subsets, partitions and witnesses.** The inverse image of an output is a subset of initial states; equal nonempty subsets form one member even when their effects or outputs differ. Empty inverse images have null entries. A kernel partition groups states with equal outputs of an effect. The report and Markdown renderer show the joint incidences among these different kinds of objects. A table and a set of arrows depict the same effect.
* **Construction policy.** The engine supplies these type constructors, the table and arrow depictions, and the relational reading of a selection. It enumerates the resulting kinds. Exhaustion can be expensive: there are up to $n^n$ effects on $n$ states, $2^n-1$ profiles and a correspondence for every ordered pair of profiles. The checker tests the actual word for each effect, closure under every command, composition, all profile/fibre/kernel results and the joint executions. Closure and word witnesses prove the meaning for arbitrary finite histories. Literal source names and display indices do not settle a choice between symmetry-related views.

## Decide which information to cache

Given a set of separate histories, compare workloads that ask for composition on a named starting state or for undo of an actual last command. All plans keep the original streams. The menu contains scanning, caching entire effects, caching last-command/prefix references, caching both in one scan, packing both into one record, and materializing all answers with a specific builder.

```sh
d=tools/engines/action_views
python3 "$d/compare.py" "$d/examples/register.json" "$d/examples/histories.json" --compositions 2 --undos 2
```

Supply at least two nonempty command lists. The reader chooses ordered distinct history IDs uniformly for composition, a history uniformly for undo, and starting states uniformly. The unit tariff charges one to locate a stream or cache entry, retain an input selection, advance one command while maintaining an effect row and stream metadata, load/write one cache field, apply an effect to a state, or select the exact prefix. A full effect fits in one cell on the device for this fixed source size. Storing an undo record takes two cells. This tariff prices a prefix reference into retained input; a printed prefix would require further work. The program reports additional stored cells separately from the total of build and expected reading costs. It assumes immutable streams, no source seeking, and no extra synthesis fee or human-time model.

For the three supplied histories, two queries of each kind cost 82 units by scanning, 86 with effects alone, 101 with undo alone and 72 with a shared pass for both. Packing the same fields in one summary ties at 72. Construction accounts for 42 units of that total. A concrete complete answer-table implementation costs 158. For these noninvertible source commands the separate all-builders lower bound is only 50, so this example does not rule out a better unimplemented answer-table builder. A composition-heavy workload can instead prefer only the effect cache. [History streams](examples/histories.json) · [Derivation, bounds and checked controls](../../../archive/docs/research/addressed/Q128.md)
