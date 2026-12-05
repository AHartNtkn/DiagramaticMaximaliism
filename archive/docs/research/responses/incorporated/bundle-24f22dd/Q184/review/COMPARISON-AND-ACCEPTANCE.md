# Comparison, accounting, and acceptance for a designer-led handoff

This section concerns a design procedure whose operator performs mathematical
invention. It does not posit an autonomous engine that enumerates every
possible inquiry or derives a unique best idea. Its claims must be checked
against the actual worked handoff.

## What the handoff must establish

The native source is the input. The inquiry, explanation, and geometrical
correspondence are outputs. For each final offer, preserve a chain of public,
checkable mathematical work:

1. Literal native declarations and the evaluator or faithful transcription.
2. Native experiments or deductions made before the offer was selected.
3. Each new expression, distinction, construction or lemma introduced by
   the designer, and the evidence that motivated it.
4. The resulting precise inquiry and a reason to offer it under a frozen
   general interest principle.
5. The drawing construction, legend and reading operation.
6. A native prediction, construction, distinction or justification recovered
   through the drawing, checked independently in the source.

The log records computations, definitions, decisions and proofs; it is not a
claim to expose the designer's complete private mental process. A later
reconstruction must be labeled as such rather than presented as a timestamped
record of earlier decisions.

The crucial novelty is relative to the supplied method and its installed
subject-specific helpers. An empty helper inventory alone is insufficient.
The completed derivation must show that the decisive predicate and visual
correspondence were introduced during the handoff, rather than supplied by
the source adapter or by an undocumented question/figure pairing. If prior
mathematical recognition contributed the key idea, attribute that contribution
to the designer. Proving the resulting statement does not erase the work of
having thought to state it.

A runnable program that reproduces the construction after the designer's
definitions have been installed is valuable evidence of repeatability. It
does not show that the program itself invented those definitions. The report
must distinguish the frozen design instructions, the designer's application,
and the executable reconstruction of the resulting proposal.

## Criterion for a figure to do mathematical work

Let `N` be the native cases relevant to the proposed inquiry, `A` its possible
answers, `D : N → V` the explicitly defined map to visible configurations, and
`q : N → A` the native answer function. A claimed reading supplies an explicit
procedure `r : V → A` and proves, for the asserted scope,

`r(D(n)) = q(n)`.

The procedure must use the declared visible relations and stay within the
stated reader resources. Its correctness may be proved mathematically or
checked on the entire finite scope; a sample establishes only a tested case
or a conjecture with an explicit test.

This equation is a verification obligation, not a device for manufacturing
interest: the separate inquiry derivation and interest argument are still
required. Nor may `r` read a hidden answer field or an external lookup table
whose preparation is omitted. A visible label that simply states the answer
does not, by itself, provide the proposed mathematical reason.

The map `D` need not preserve every native distinction. It must preserve those
needed for the promised reading. If two native cases have identical visible
configurations but different answers, no deterministic reader of that
configuration alone can answer the inquiry on both cases. This gives a
concrete feedback test: add a justified distinction, restrict or revise the
inquiry, or reject the figure. Conversely, merely avoiding such collisions
does not establish a cheap reading; the actual decoder and its resource cost
must still be supplied.

At least one fresh result must derive a useful compound reading not already
specified in the frozen primitive list. The proof must connect that new
reading to native mathematics. Combining a few segments into a familiar
picture without giving its native interpretation is insufficient.

## Comparison with symbolic exploration

Ordinary symbolic exploration can generate the same expressions, definitions,
proofs and native consequences. It may also suggest a drawing. The new
procedure is therefore not established by asserting that symbolic work is
incapable of the discovery.

Use a complete symbolic route as the comparison: show its native definitions,
derivation and a way to recover the same consequence from its written
relations. Give it the same initial source, mathematical premises, operation
budget and available prior ideas. If the comparison reuses a lemma discovered
in the worked handoff, charge its derivation to the common preparation prefix;
do not give that lemma to either route as free input.

A retrospective comparison of completed routes can establish their mathematical
equivalence and recorded resource differences. Without a separate controlled
trial, it cannot establish how an unaided designer would have behaved, how
long discovery would have taken, or which route a person would prefer.

An unrestricted symbolic program can store a drawing as data and emulate a
specified reader. Consequently no universal native-query advantage follows
merely from using a diagram. The defensible positive result is that the
derived figure supplies a specified, usable mathematical reading and that its
construction was itself derived from the native investigation.

## Comparison with choosing the question first

A staged route solves this task when it actually derives a worthwhile inquiry
from the native source and then derives an effective drawing for it. Giving
the staged route the inquiry at the outset would omit the central cost; it
would not test the requested handoff.

The objective need not be a global optimum over all conceivable inquiries.
For a constructive existential claim, it suffices to derive an inquiry that
meets a stated interest principle and then construct an admissible drawing
with a proved reading for it. Its success is demonstrated by those two
witnesses. It does not require a theorem that every interesting inquiry has
such a drawing.

If the report optimizes over a finite set `Q` of inquiries actually generated
during the handoff, write `D_B(q)` for the admissible drawings at reader bound
`B`, and `W(q,d)` for the declared preference. Then exact staged selection and
joint selection satisfy

`max { W(q,d) | q ∈ Q, d ∈ D_B(q) }
 = max { max { W(q,d) | d ∈ D_B(q) } | q ∈ Q }`.

An empty inner set has a formal bottom score. If all scores are bottom, return
no admissible offer. This identity applies after the inquiries have been
derived; it is not a discovery theorem and cannot replace their derivation.

A native-only ranking is sufficient when drawing feasibility is independent
of the inquiry and the optimal drawing adjustment is constant across
inquiries. More generally, exact graphical envelopes permit correct staging.
For a particular worked handoff, a simpler constructive reason may suffice:
the independently justified inquiry already has the explicit admitted drawing
that is supplied with the result.

If graphical availability changes the inquiry, preserve the actual rejected
and revised offers and the constraint responsible. If it does not, report a
successful staged design. There is no requirement to manufacture a failure
of staged reasoning.

## Cost accounting

All routes receive the same native source and the same available premises.
The account should distinguish the following work rather than converting
unlike operations into an unsupported scalar time:

| Stage | Evidence or charge |
|---|---|
| Source choice | Who selected the subject and what that choice supplied |
| Translation | Literal fields, generic serialization, and every added mathematical feature |
| Exploration | Ordered native evaluations/deductions, repeats, caches and discarded probes |
| Inquiry formation | Definitions and explanatory choices invented by the designer |
| Mathematics | Proofs, counterexamples, imported premises and independent checks |
| Correspondence design | Proposed semantic maps, failed maps, preservation laws and corrections |
| Drawing preparation | Coordinates or construction recipe, computations, marks and layout work |
| Convention | Legend, added mathematical/geometric meanings and required reader instruction |
| Recovery | Declared reading operations, output construction and any parsing/index work |
| Clarification | Information asked of the user and the decision it resolves |

Where code executes a stage, record native-call counts, finite enumeration
work or complete phase timings with their environment. Where mathematical
invention is not quantitatively measured, mark its effort as unmeasured, not
zero. A comparison containing such unknown costs cannot support a total-speed
claim. Counts of definitions or lines of proof are inspectable descriptions,
not automatic measures of intellectual difficulty.

An idea reused by several figures can be charged once to common preparation
and then explicitly reused. A figure recovered from a prepared index must
include the cost of preparing that index. A native question that names the
discovered feature must include the work that produced that feature, unless
it is explicitly supplied as an external premise to both alternatives.

## Alternatives and clarification

The general interest principles can justify several incompatible offers.
For each, provide the actual drawing, legend, native consequence and reason
for using it. State the resource or purpose that prevents simultaneously
adopting them in the proposed setting. Do not manufacture incompatibility
merely by presenting two different pictures that can be used together.

Only then ask a concrete clarification whose possible answers select among
the completed offers. The clarification supplies a relevant priority; it
does not ask the user to invent the missing mathematical inquiry. If no such
priority is given, retain the alternatives rather than invent a preference.

## Acceptance checklist for the first two subjects

- Both native sources were received under the frozen admissibility contract.
- No desired question, explanatory target or intended visual correspondence
  reached the applying designer through source metadata or instructions.
- The adapter's added mathematics is completely attributed.
- Actual native work precedes and motivates each proposed inquiry.
- At least one decisive question family was not an installed task macro.
- At least one effective new compound graphical reading is derived and proved.
- Reader-only material precedes disclosure of the native consequence.
- Independent checks establish the asserted specimen/class/conjecture scope.
- The second subject or changed law yields a substantially different justified
  inquiry or arrangement using the same protocol.
- Comparators derive their questions and figures instead of receiving either
  central invention for free.
- Every unresolved material purpose has its own finished figure and a useful
  clarification, when such a purpose conflict actually arises.
- The report attributes the designer's inventions and makes no unsupported
  autonomous-creativity, human-salience, or universal-success claim.
