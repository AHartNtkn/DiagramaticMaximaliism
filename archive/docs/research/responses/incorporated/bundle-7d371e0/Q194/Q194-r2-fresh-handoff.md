# Q194 round 2 — Fresh design assignment with the proposed answer withheld

## Purpose and evidence status

Apply the correction-driven design procedure below to the exact native system L. The packet supplies its laws, the old sketch's entire data, a prior graphical language, and one grounded correction. It does not supply the intended new predicate, the competing explanations you should formulate, a discriminating test target, or a replacement glyph.

This is an assignment for a new designer, not a worked solution or an empirical result. **Human observations: zero.** The quoted response is a constructed example. Any additional responses used to complete a branch must be recorded as either actual observations or explicit conditional assumptions.

For a first application, use this packet and the declared general resources only. Record your initial explanations, test, and graphical proposal before consulting existing worked solutions or verification outputs.

### Provenance

The native source was supplied to this packet's author by another designer after the general procedure had been fixed. The author also received a suggested graphical convention during an earlier verification exercise. That convention and the worked result are withheld from this packet. This packet therefore enables a later independent application; its assembly is not evidence of blind graphical invention by its author.

## 1. Native system L

There are four registers, numbered 1 through 4. Each register has value 0 or 1. A native state is a string `x1x2x3x4`, with register 1 on the left.

The initial state is `0000`. The complete state domain is the sixteen four-bit strings. The following are all the native commands. Each command sets the entire state to the listed result, regardless of the preceding state.

| Command identifier | Result after the command, for every input state |
|---|---|
| `reset` | `0000` |
| `load_12` | `1100` |
| `load_13` | `1010` |
| `load_14` | `1001` |
| `load_23` | `0110` |
| `load_24` | `0101` |
| `load_34` | `0011` |

Command identifiers are names. The command table, not an analogy suggested by those names, gives their semantics. A finite sequence executes its commands from left to right. Stopping after any command, or before the first command, is permitted. There are no other commands, hidden effects, observations, probabilities, or timing assumptions.

A physical or simulated encounter can display all four register values after each command. A command can be repeated. `reset` makes repeated tests attainable from the stated initial state.

## 2. The old sketch and all of its data

The old sketch permits two kinds of native lookup:

1. For one selected register, which values appear in some completed execution from `0000`?
2. For two selected registers, which ordered value pairs appear in some completed execution from `0000`?

The register order in a two-register lookup is the numerical order printed in the first column. These are its complete lookup tables:

| Selected register or registers | Recorded completed values |
|---|---|
| 1 | `0`, `1` |
| 2 | `0`, `1` |
| 3 | `0`, `1` |
| 4 | `0`, `1` |
| 1, 2 | `00`, `01`, `10`, `11` |
| 1, 3 | `00`, `01`, `10`, `11` |
| 1, 4 | `00`, `01`, `10`, `11` |
| 2, 3 | `00`, `01`, `10`, `11` |
| 2, 4 | `00`, `01`, `10`, `11` |
| 3, 4 | `00`, `01`, `10`, `11` |

A concrete old drawing has four numbered register marks and a line for each register pair. The unary mark is annotated with its two values. Each pair line is annotated with its four ordered pairs. The positions and line routing have no further native meaning. Reordering these marks or changing their colors does not change the ten recorded tables.

The sketch does not presently depict the effect of composing commands. It does not claim that compatible lookup answers for several register selections can necessarily be realized by one completed execution.

## 3. A graphical language available from a prior application

A previous application added parity junctions. That language is available as a prior resource here; its adequacy for L is not supplied.

A parity junction has a finite set of incident Boolean-value ports and a required output value 0 or 1. Reading the junction means adding the incident values modulo two and comparing with the required value. A reader may propagate a forced value when all but one incident values are given. Repeated register labels refer to the same Boolean value. Several junctions impose all of their equations together. Auxiliary Boolean-value marks may be introduced, with acceptance meaning that some assignment to those marks satisfies every displayed junction.

The prior four-register check has one junction with required value 0 and incident ports 1, 2, 3, 4. Its existing reading accepts `1111`.

You may test this language, change its arrangement, or attempt to extend it. You must establish what its readings mean on L. A prior success on another native system is not evidence that the same inference is valid here.

## 4. Literal constructed correction

The person selects the desired register pattern `1111`. They perform:

| Stage | Action just performed | Displayed register state |
|---|---|---|
| Initial | `reset` | `0000` |
| First | `load_12` | `1100` |
| Second | `load_34` | `0011` |

They point to registers 1 and 2 at the final stage and say:

> The second selection turned these off. This does not leave all four on, although the existing check passes that target.

Retain three separate facts:

- The native table verifies the displayed execution.
- The indicated final register values disagree with the selected target.
- The person objects to using the existing check as support for the attempted completion.

The correction does not state a new formula, explain all reachable settings, or prescribe a mark. One failed execution is not an exhaustive native impossibility proof. Your interpretation of the correction must be recorded separately from the correction itself.

## 5. Conditional contact channel

The person can inspect explicit register values and perform native commands. They need not name a mathematical class, supply a global task, or choose a graphic type.

A permitted encounter presents one or two **concrete native episodes**, each with an initial state justified by a displayed prefix, a finite command sequence, and the resulting states. It may also present a selected target or one proposed graphical inference. The person may:

- select a stage and register whose displayed value is relevant to their objection;
- demonstrate a legal command or short command sequence;
- accept or reject using the displayed episode to justify the particular proposed consequence;
- indicate that a mark suggests a false identity or update;
- answer that they cannot inspect the evidence, do not know, or regard the proposal as a different concern.

The native part of an answer is checked against the command table. The relevance part is not inferred from that mathematical check.

For a conditional completed branch, assume that decisive relevance judgments about understood episodes are accurate and stable during the agreed finite encounter. Do not assume that every question receives a decisive answer. Record any effective restatement or change of medium needed to obtain one. An uncertain or inaccessible answer does not eliminate an interpretation.

If no actual participant is available, the new designer may specify a concrete reply and construct the corresponding branch. Such replies must be labeled **constructed**, and the final claim must remain conditional on them. Do not convert the supplied correction into an unstated oracle for every possible target or diagram.

The contact count must include the initial correction, each additional episode or comparison, and any proposed-rule confirmation. Count native calculations separately from participant judgments.

## 6. General resources

You may use finite sets, Boolean operations, arithmetic, relation composition, complete finite execution search, ordinary proofs, and finite linear algebra. You may inspect the native command table and derive facts from it.

You may draw labels, points, strokes, junctions, regions, and movable labeled marks. These are construction resources, not an already interpreted replacement design. If you assign a new meaning or legal action to a mark, state that interpretation and justify its relationship to native states or executions.

Knowledge of existing mathematics and drawings is available to the designer. Record any substantive idea imported from that knowledge. Do not describe an imported convention as something the person's correction supplied.

## 7. Procedure to apply

### A. Locate the lost distinction

Specify the old sketch's reading relation. Determine exactly which parts of the correction can and cannot be expressed using its existing lookup tables and parity conventions. If you claim that a rearrangement of the old data cannot suffice, prove the claim under that declared reading relation.

### B. Formulate competing explanations

Propose at least two native explanations of the correction that fit the evidence already supplied and would justify different graphical decisions. They may concern different legitimate uses, or competing mathematical interpretations of the sketch's failure. State which kind of competition you mean.

Keep their predicted consequences explicit. Do not treat a failed prediction of a native effect as merely a different preference. Conversely, do not use a correct native effect to establish that it matters to the person without a relevance judgment.

### C. Derive a discriminator

Use the native laws to construct a small episode, comparison, or mathematical check on which the explanations differ. Explain why it is attainable and which reply or computed result would favor each account. Compare its cost with a cheaper question or repetition of the initial attempt.

Record any remaining ambiguity. If available contact cannot select an interpretation, either retain it visibly in the proposed figure or identify an attainable further encounter that would change the graphical decision.

### D. Construct a new graphical reading or action

After the discriminator, derive what must be depicted. Supply the actual replacement figure and its legend. Explain every new visible entity, incidence, state distinction, and permitted manipulation. State whether two marks denote distinct native records, equal values, or an explicitly defined quotient.

The person is not to be asked to invent the missing mark, name a preferred formal task, or select a finished replacement from an answer-bearing catalogue. The designer must document how the evidence and mathematical work lead to the new convention.

### E. Prove and test the native correspondence

Give a native criterion for each advertised reading. If the figure supports an action, prove that performing that graphical action has the advertised native effect. If it supports a membership or impossibility test, prove both acceptance and rejection directions within the stated scope.

Apply the figure to at least two targets or command sequences not used in the initial correction. Choose and justify those tests yourself. Include a plausible rival interpretation under which a reader would get a different answer, and check which answer the native laws support.

If you claim exactness on all reachable states or commands, give a coverage argument. Completing every old lookup is not such an argument for a newly introduced reading.

### F. Account for the invention and hand it off

Separate the contribution of the native model, the person's correction, the discriminator, the designer's mathematical interpretation, and the new graphical convention.

Compare with asking directly for a task, collecting every original lookup answer, and having a knowledgeable mathematician redraw L without the correction. Give those alternatives the same native data and general resources. State all preparation and encounter costs rather than claiming an unmeasured efficiency advantage.

Provide enough information for another designer to reproduce the proposal without guessing the correction's intended meaning. Include the exact native input, episodes and replies, surviving ambiguity, semantic definitions, construction instructions, proof, and complete verification code if code was used.

## 8. Completion conditions

A completed submission must include:

1. A proved limit of the old reading vocabulary on this source.
2. Two grounded explanations and a justified discriminator.
3. A complete replacement figure with a newly justified reading or action.
4. A proof of its stated native correspondence and fresh readback tests.
5. Explicit response assumptions, contact accounting, ambiguity handling, and provenance.

A drawing whose marks merely encode an unexamined answer table does not complete the assignment. A proof about diagrams does not establish that actual people recognize or prefer those diagrams. Any such empirical claim needs observations appropriate to it.
