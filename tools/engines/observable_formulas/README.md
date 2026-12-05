# Derive observations for a quantified reading

Give a first-order question, an authorized prior, the class of native models and the available way of accessing a specimen. The compiler finds observations that suffice to decide the question across the class, and reachable guards that imply each possible conclusion. A guard is a conjunction of signed observations. The reader obtains native evidence for those observations using the specified access. Without a sufficient guard it can return compatible models with different answers.

From the repository root run

```sh
python3 tools/dm.py run observable_formulas build examples/spanning_coordinates.json /tmp/span-guards.json --html /tmp/span-guards.html
python3 tools/dm.py check observable_formulas examples/spanning_coordinates.json /tmp/span-guards.json
python3 tools/dm.py run observable_formulas read /tmp/span-guards.json examples/native_V2.json --output /tmp/plane-observation.json
python3 tools/dm.py run observable_formulas read /tmp/span-guards.json examples/native_V3.json --output /tmp/space-observation.json
```

The two named vectors are independent in both inputs. Whether every vector is in their span depends on the ambient space. The compiler derives the decisive observation, existence of a direction outside the named span. A complete coordinate basis supports the positive spanning judgment in the plane and an independent vector witnesses failure in dimension three. Inspect the receipts in the output file to see which steps the native reader took.

```sh
python3 tools/dm.py run observable_formulas build examples/atom_set_stream.json /tmp/atom-guards.json
python3 tools/dm.py run observable_formulas read /tmp/atom-guards.json examples/native_B4_a_split.json
python3 tools/dm.py run observable_formulas read /tmp/atom-guards.json examples/native_B4_a_split.json --samples examples/samples_B4_proper_part.json
```

An empty prefix leaves the atom question unresolved. The supplied extra native set witnesses a nontrivial split of the named block and settles the negative reading. An unfinished stream alone cannot certify that all ambient elements have been examined. The `atom_complete_elements.json` input authorizes a different access contract.

**Sources and assumptions.** `powerset` means all subsets of a finite universe; an optional exact universe size restricts the intended class. `vector` with a prime field parameter means all finite-dimensional spaces over that field. The native access is independent of the structural specification. The fixture implements the declared facility. The reading is conditional on the declared prior being true on that specimen. The prior must have separate authority. For powersets the compiler counts membership regions up to thresholds derived from the quantifier rank. For vectors it computes linear relations and capped dimensions outside the named span. The shared recursive step extends a selected tuple by one element and considers all realizable extension types. A new structural class needs a proof that the extension types are realizable in every model of their parent type and native implementations for the available observations. The finite enumeration and minimum feature search may be large. [Mathematical review and checks](../../../archive/docs/research/addressed/Q166-round-02.md)
