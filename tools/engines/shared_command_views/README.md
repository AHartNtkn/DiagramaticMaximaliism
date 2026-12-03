# Find a shared view of two command models

Two instruments offer the same named commands. Which of their states could agree on a display that respects every command? Enter each instrument’s transition table in its own row order. The engine derives common target models, keeps alternative pairs of maps together, and tests how a proposed match constrains the rest.

[Open the interactive explorer](explorer.html) in a browser to edit tables, select a target, follow a command on both sides, retain or undo a pair, and transfer a comparison mark between panels. Download the HTML and open it locally when the repository host shows its source. The browser enumerates finite witnesses and compiles its codebook from their partner sets. Use moderate tables there. The Python command also recognizes a structural class with a compact representation.

## Try the two dials

Each dial has four locally named positions and three commands, `hour`, `minute` and `set`. With no anchor, the left position `ivory` can match either `reed` or `ash`. The proposed anchor `amber ↔ ash` preserves one of the two alignments. Now `ivory ↔ reed` is forced. Trying to retain `ivory ↔ ash` returns the conflicting anchor. The pair `ivory ↔ elm` would already fail before anchoring because of `set`. [Raw tables and trial](examples/dials.json)

![One-bit codes before selecting amber and ash, and two-bit codes after that selection. Equal codes identify possible pairs within each panel.](examples/dials.svg)

Run from the repository root with Python 3.10 or later. The public launcher resolves relative input names inside the engine directory. Use absolute paths for your own files.

```sh
python3 tools/dm.py run shared_command_views examples/dials.json --out /tmp/shared-views.json --svg /tmp/shared-views.svg
python3 tools/dm.py check shared_command_views examples/dials.json /tmp/shared-views.json
python3 tools/dm.py test shared_command_views
```

The checker reports two finest witnesses and one maximal target type. In the JSON, `selection.retained_count` is one witness class while `literal_count` is two pairs of maps into a fixed labelled target. Simultaneously renaming the target states preserves what the two maps let you compare. The two counts keep that distinction visible.

## Supply a model and a selection

Start with only `left` and `right`. Each object has a nonempty `states` list of distinct local strings and a `commands` object mapping each shared name to an array. Its entry at row i is the zero-based local row reached after applying that command. Both sides must supply exactly the same command names. An empty command alphabet is permitted. Labels may coincide across sides without implying agreement.

First run discovery, then choose a `target_type` ID from that run on those same tables with the same method. The ordering of IDs can differ between the browser, Python methods, and reordered presentations. Put `pairs` in the order you want to try them. An accepted pair must agree in both maps of at least one remaining witness. A refused pair leaves the retained witnesses available. Each item of `queries` is a read-only test after all attempts. In either list each item is a pair of local strings, left first. `list_partners` takes a list of left names and returns their possible right partners. Set `list_forced_pairs` to true to request the whole forced relation.

`--out FILE` saves the report. By default the command prints JSON. `--svg FILE` renders the type summary for plain discovery or the selected comparison for a trial. In affine mode a selected type displays the local marks before and after its first accepted pair. In exact mode it shows possible and forced partners of each left row. In the browser paste the two models and make selections with the controls.

## What is discovered

A witness consists of two surjective maps into a common target commuting with every named command, up to simultaneous target isomorphism. Its blocks partition the disjoint union of the two row sets. Every block meets both sides. Two rows in the same block must take each command to the same successor block. A **finest witness** admits no strict refinement that preserves its maps. A **maximal target type** receives no surjection from a strictly larger common target. A finest witness can have a nonmaximal target when its particular maps fail to factor through a larger one.

* `--method exact` enumerates all mixed command-stable partitions, groups isomorphic targets, and supplies both maps for each witness. Resource use can grow combinatorially even when the input tables are small.
* The default `--method auto` first looks for equally sized tables with a shared named basis of translations acting regularly on a prime-field vector space, with every remaining command affine in the independently reconstructed charts. It computes finest witnesses as kernels and relative phases, and reports the types those witnesses use. Larger kernels can be explored with `target_kernel`, a list of spanning coordinate vectors in this run’s chart. Use this in place of `target_type`. A missing affine certificate selects the general exact method. `--method affine` requires the certificate.
* The checker independently searches quotient congruences and propagates maps from generating rows. For structural inputs it closes each cross-pair containing the first left row under the raw commands to recover all finest witnessed partitions. The common translations reach every row, so every feasible witness contains one of these mixed closures. It checks refinement, type surjections, retained witnesses, comparisons and the claimed message width. On small inputs, `--cross-check` additionally compares the structural method with exhaustive mixed partitions, or the exact fallback with fixed-target maps and, for a single permutation, cycle assignments.

The designer supplies the commands, the intended interpretation of agreement via a common quotient, and any pair they choose to retain. The engine derives the target, witness alternatives and possible or forced comparisons within that interpretation. It does not rank which target the designer should use.

## What the bits measure

Fix a target and the selections already accepted. In a deterministic one-way comparison the left reader privately chooses a row and sends one fixed-width binary message. The right reader knows its own row. With public tables, selections and preprocessing, the sharp message length is ⌈log₂ h⌉ bits, where h is the number of distinct right-partner sets of left rows. Two different sets have a separating right row. One code per distinct set suffices. In the dials, h increases from two to four after the anchor, so the mark grows from one bit to two. The structural branch tests equality of packed coset codes. The general browser codebook tests membership of a received code in the right row’s accepted codes.

The communication count is per fresh comparison after preparation. Discovery, coordinate construction, codebook storage, local inspection, listing all partners and rendering the diagram have separate costs. Running the Python CLI again rebuilds discovery. A browser selection can trigger a new codebook. These counts give no measurement of human response time. [Mathematical result and controls](../../../archive/docs/research/addressed/Q137.md)
