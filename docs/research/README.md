# Diagrammatic maximalism research

The project asks when mathematical structure, proof identity and transformation can be realized by geometry. A wiring diagram of a permutation is one motivating example. Joining wires computes composition, and other views of the same permutation can expose different operations. The programme seeks general theorems explaining when such presentations exist, how they combine and where their limits lie.

## Highest priorities

Ranked by how much a resolution would change the next mathematical decision. The full frontier below can proceed in parallel.

1. **When do two views of the same permutation earn their place?** Wiring exposes order, while a cycle layout exposes component membership. If each view admits a query the other cannot express, the project gains a worked criterion for when combining faithful views adds expressive power. If one view already expresses both benchmark queries, the next comparison needs a stronger witness of complementarity. This bears directly on why a domain should have several diagrammatic languages. [Q11-request-01](open/Q11-request-01.md)
2. **How much proof identity survives imposing a unit and cut equations?** Exact proof identity already fails the unit law for the specified classical cuts. If the quotient identifies the one-copy and two-copy proofs, any geometry meant to distinguish those proofs must change its composition or its equations. If they remain distinct, a separating model supplies an invariant for evaluating candidate geometries. Classifying all copy counts measures the loss across the family. [Q05-request-02](open/Q05-request-02.md)
3. **Can geometric fidelity be decided for every input passing the intersection check?** The existing sufficient test certifies some four-dimensional presentations and leaves others undecided. A complete algorithm would let the project determine exactly which presentations in this class preserve strict cell equality. An undecidability proof would direct the search toward smaller decidable families and certificates for individual cases. [Q02-request-04](open/Q02-request-04.md)

## Current frontier

Each request below can be assigned immediately and independently. Q02 concerns a specific four-dimensional comparison. All other requests can proceed with the definitions and examples in their own files. Each asks for a mathematical result or a precise match to published work. Literature-wide novelty is unverified.

| Request | Current mathematical obligation |
| --- | --- |
| [Q02-request-04](open/Q02-request-04.md) | Decide comparison exactly for the entire class passing the intersection check. |
| [Q05-request-02](open/Q05-request-02.md) | Which proof identities does imposing units and cut equations force? |
| [Q07-request-01](open/Q07-request-01.md) | Does unique factorization extend from finite group actions to aperiodic monoid actions? |
| [Q08-request-02](open/Q08-request-02.md) | Which finite graphical reductions handle a group-labelled nonlinear quotient? |
| [Q11-request-01](open/Q11-request-01.md) | Which permutation predicates can wiring and cycle views each express? |
| [Q06-request-01](open/Q06-request-01.md) | Does incidence gluing realize dependent substitution and context extension? |
| [Q09-request-01](open/Q09-request-01.md) | Exactly when does an incidence diagram preserve a relational quotient? |
| [Q12-request-01](open/Q12-request-01.md) | Do continuous adjacent swaps identify precisely the independent rewrites? |

## Recent decisions

| Assignment | Decision |
| --- | --- |
| [Q02](addressed/Q02.md) | A decidable sufficient condition gives the fixed-boundary comparison through dimension four, and strict inequality is proved for the full obstruction. |
| [Q01](addressed/Q01.md) | A single graph predicate distinguishes the specified wire and list presentations and classifies the finite-category tables. |
| [Q05](addressed/Q05.md) | Every selection of ordinary cut reducts fails a unit law for the prescribed proof identity. |
| [Q08](addressed/Q08.md) | The assigned monoid quotients have canonical reduced split-then-sum forms. |

## Deferred proposals

These IDs preserve the initial agenda. The final column records what would justify a new assignment.

| ID | Proposal | Reason or reopening condition |
| --- | --- | --- |
| [Q03](deferred/Q03.md) | Minimum geometric dimension | Q01 fixes a graph test. A numerical dimension bound still needs a cross-dimensional encoding model specifying admissible subdivisions, labels and uniform resource bounds. Q02 does not supply that model. |
| [Q04](deferred/Q04.md) | Proofs without syntax | The certificate question is settled. Q05-request-02 measures the cost of changing proof equality in one calculus. A cross-logic classification still requires a common class of correctness tests and compositions. |
| [Q10](deferred/Q10.md) | Finite bases of realizations | A generating-family theorem needs a universe of views and operations on views. Q11 tests expressiveness of two fixed views; it does not yet define generation of new views. |

## Responses and decisions

Send the request filename with a reply or add the reply to the [pending inbox](responses/pending/). Reviewed replies and supporting files are listed in the [incorporated archive](responses/incorporated/). Each follow-up gets a new numbered filename under the same question ID. The [request history](archive/README.md) links each round to its responses, decision and successor. Completed questions and their conclusions appear in [addressed research](addressed/README.md).

The [original conversation](../InitialDump/FirstConvo.md) includes the project philosophy, an earlier catalogue of 26 domain-level tasks, and the 12 original proposals reviewed here.
