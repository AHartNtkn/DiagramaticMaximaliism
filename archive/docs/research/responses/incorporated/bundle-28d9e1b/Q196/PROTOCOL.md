# Frozen discovery contract — Q196

The access contracts are finite deterministic actions on a finite state set, or finite exact nondisturbing measurements on a finite world set. Each input has its own native vocabulary. Every supplied primitive costs one use. Source adapters must preserve their exact native meanings. Primitive aliases are retained but effect duplicates are removed for mathematical search.

For actions, enumerate the closure of the primitive transformations under left-to-right composition, including identity, using exact extensional equality. For measurements, evaluate all native readouts, take their equality partitions, and close those partitions under common refinement, including the indiscrete partition. This derives a finite monoid of effects separately on each side. No primitive correspondence is supplied.

Comparison policy: compare sequential effect composition; maximize the number of distinguishable common effects. Enumerate all congruences and all isomorphisms between same-size quotient monoids. Retain every witnessed common quotient of maximum cardinality. This policy is fixed before inspecting the probe outcomes. A one-element maximum is reported as a vacuous compositional alignment.

Probe grammar: a word of at most four letters and one proper prefix (including empty). A letter is a common quotient class admitting a supplied primitive lift on both sides. For each side, choose one primitive lift per distinct letter and reuse it on repeated appearances. A probe is eligible only if the word and prefix have equal quotient effects. Its native answer is whether their effects are equal. Evaluate all consistent lift assignments. Record the complete answer set, never a probability without a measure. A native no-answer must include a distinguishing input state or pair of worlds.

Search length in increasing order. For each retained bridge, report every shortest probe whose native answer sets differ. Do not claim a longer search was exhausted after stopping at a first successful length. If none exists up to the bound, report bounded absence; if the bridge is an isomorphism on both sides, prove that every effect-equality probe agrees at all lengths.

Keep every maximum bridge and any conditions on named readings. Any unconditional statement about aligned names must hold over the entire bridge family. Summaries may count probe outcomes or quantify over all bridges. Arbitrary canonical numbering may affect file order but never select a semantic alignment.

Visual contract: show a common prefix/continuation route, both source lifts, and one of the three exact native answer statuses: always equal, always different, or choice-dependent. Show native evidence only after the reader predicts. A target shape denotes a common quotient class; its shape never asserts identity of native effects in that fibre. Display every bridge or a justified orbit summary. Marks are compiled from the computed result table; no donor figure is supplied.

Scope: this is structural comparison of finite sequential effects, unless independent grounding additionally identifies physical procedures/outcomes. The method does not infer physical meaning from unlabeled tables. Costs include native extraction, congruence/bridge search, residual-probe search, certificates, rendering, and reading. Prepared symbolic baselines receive the same derived mathematics.

Transfer test: after this contract is saved, an independent collaborator may supply a new pair of native descriptions with at most eight derived effects each, no dictionary, no target quotient, no probe, and no proposed drawing. The producer must run this unchanged algorithm. This is a within-session transfer test, not a preregistered human experiment.
