# Derive an experiment across two accounts, or introduce an unfamiliar diagram

## What do the accounts retain about an action sequence?

Give each account by its own finite states and total operations, or by finite possible worlds and deterministic nondisturbing measurements. Start with identity and generate the effects of sequences. For actions, an effect gives the final state for every starting state. For measurements, an effect partitions the worlds that the accumulated observations can distinguish. Composition means performing the next action or refining the partition by a further reading. Local names do not identify events across accounts.

One defensible aim is to preserve as many distinctions between compositional effects as both sides allow. Enumerate quotients of the two effect monoids and all isomorphisms between equally large quotients. Keep every maximum correspondence compatible with any declared native grounding. The resulting common classes may identify effects that have different consequences in either source. Search for a word and a place to stop such that the common account says the rest can be dropped, but the native experiments answer differently. If a common step has several native realizations, keep one consistent choice per letter throughout a trial and retain all possible verdicts.

For example, compare private forward rotations on four and six positions. Both preserve the parity of a step count. Their largest common quotient has two elements, since a common cyclic quotient must have order dividing both four and six. Taking four steps leaves every starting position unchanged on the first dial and moves every starting position on the second. A search through length three cannot expose this difference. To draw the experiment from the [native rotations](../../tools/comparison_figures/rotations.json), run from the repository root:

```sh
method=archive/docs/research/responses/incorporated/bundle-28d9e1b/Q196
python3 "$method/engine.py" tools/comparison_figures/rotations.json --bound 4 --out /tmp/rotation-effects.json
python3 "$method/checker.py" /tmp/rotation-effects.json
python3 "$method/render.py" /tmp/rotation-effects.json --out /tmp/rotation-figure
```

Open `/tmp/rotation-figure/comparisons.html`. In each column a ring shows the native effect at the stopping point and a disk shows the effect after the full word. Read whether they land on the same native node before revealing the source answer. Equal row positions record agreement in the common quotient. They do not identify the two native states. The generator chooses the bridge, compared words and markings; the aim, unit-cost account, sequencing semantics and ring/disk layout are supplied. A failed bounded search can coexist with a longer separating experiment. When both quotient maps are isomorphisms, the equality verdict agrees for every jointly interpretable experiment of this form. Physical calibration, time costs or numerical output values may call for entirely different comparisons. [More interactive accounts](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q196/figures/comparisons.html) · [Mathematical construction](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q196/Q196-resolution.md)

## How much must a reader see to identify a convention?

Suppose a reader knows a finite set of native values and its meet operation. They encounter one dot for each value and can tell which two dots were selected and which dot the operation returned. They may compare positions, but initially no coordinate has a promised native meaning. For one proposed assignment of names to dots, calculate what each possible pair demonstration would reveal. Keep all competing bijections consistent with the visible result. Choose a smallest set of demonstrations leaving only the intended dictionary. The count prices demonstrations once the meaning of selection, return, meet and any native anchors is shared.

Try the [unlabelled six-dot lesson](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q197/Q197-reader.html). Download the HTML and open it locally. The three demonstrations leave 288, then 28, then one of 720 possible dictionaries. The reader can now identify a dot that never appeared in any demonstration and predict a least common multiple without having seen that operation performed. Bijections transported along any rearrangement of the dots yield the same demonstration counts. The *advantage of the arrangement* comes afterward: on the derived grid the meet and join are coordinatewise minimum and maximum. Whether that fact makes actual people faster or the convention more intuitive is unmeasured.

To build a lesson for a different finite meet/join table, use the [generator](../../tools/comparison_figures/operation_lesson.py). Its input gives `elements` as distinct names and `meet` and `join` as square tables of zero-based element indices in that order. It derives the join-irreducible elements and covers them by a smallest family of chains. The lengths of their prefixes below a native value give its coordinates. The program verifies the two coordinatewise operation laws before drawing, and searches all candidate dictionaries for a shortest fixed set of meet observations. The public implementation supports one to six values on at most two axes. Equivalent axis or point choices can yield different figures with the same mathematical guarantees.

```sh
python3 tools/comparison_figures/operation_lesson.py tools/comparison_figures/divisors.json /tmp/divisor-lesson.svg
```

Give the reader the native subject, the rings/return convention and the generated figure. Keep the printed answer key separate. For a five-value chain, every adjacent pair in the true order must be demonstrated to identify its names: interchanging adjacent ranks changes only their mutual comparison. Four observations suffice. In a four-element diamond, exchanging the two middle values preserves every meet, so even observing all pairs leaves their *names* ambiguous. Add `--anchor NAME` to supply a named dot if identification is required. Pure meet and join predictions can survive that ambiguity. A reader who already knows a positional formula may prefer direct instruction; the number of demonstrations sufficient to identify a dictionary is a different cost. [Proofs, baselines and assumptions](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q197/Q197-resolved.md)

## Which groups can each account serve?

Two accounts can share a consequential question even if their native operations differ. A staffing service needs **some** legal assignment that serves an entire named group. A telemetry service must recover **every** possible active payload from the received outputs and the active channel list. Ask whether each service can make its own promise to the *same group*. Partial installation records may leave the correspondence between people and channels unresolved. Retain every consistent installation, derive the feasible groups in each, and combine installations only when the relevant decisions agree. A concrete assignment or an indistinguishable pair of payloads can justify different answers on the same row.

For the [three-client source](../../tools/comparison_figures/request-guarantees.json), run from the repository root with Python 3:

```sh
method=archive/docs/research/responses/incorporated/bundle-7d371e0/Q196
python3 "$method/derive.py" --input tools/comparison_figures/request-guarantees.json --out /tmp/admission.json
python3 "$method/checker.py" /tmp/admission.json
python3 tools/comparison_figures/guarantee_rows.py /tmp/admission.json /tmp/admission.html
```

Open `/tmp/admission.html` and read across row **A, B**. Only worker X can serve either, so staffing refuses. Two of the receiver channels have identical signatures (1,0), while the remaining channel has signature (0,1). Look at the possible installations. If C uses the distinct channel, A and B collide and the receiver cannot recover both bits. If C uses either other channel, the two requested signatures are independent. One single-client test of C with a known bit of 1 settles this row. Two tests are required in the worst case to settle all rows. These are possible measurements, without presumed outcomes. With receiver equations `"L": ["u","w"], "R": ["v","w"]`, even the third channel has a distinct signature. Every pair is now recoverable under all six installations. The one-column telemetry result needs no test.

The finite procedure chooses surviving installations, policy classes, separating requests and minimum adaptive test cost given native adapters and the meaning of the joint service question. A designer must justify which native guarantee to compare and which installation evidence is legitimate. The worked design includes a stronger alternative using ordinary native assignments and receiver readouts and a control in which the appropriate comparison is raw or transformed quantity. [Four-client reader and evidence](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q196/Q196-reader.html) · [Choice of comparison basis](../../archive/docs/research/responses/incorporated/bundle-7d371e0/Q196/designer-derivation.md)
