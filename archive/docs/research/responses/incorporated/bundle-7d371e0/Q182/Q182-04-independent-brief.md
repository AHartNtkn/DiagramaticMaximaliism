# Independent native brief for Q182 round 04

The procedure `Q182-04-procedure.md` was read and its SHA-256 verified as `3ef14c1831ad9b5f3fef1d164ed5c06b85cd07d54db9d200c8495fc23aa443bb` before this brief was specified. The procedure was known. This is not a blinded historical experiment.

No symbolic proof, target arrangement, graphical correspondence, decomposition into independent obligations, or expected answer is supplied below.

## Native source

There are four request labels R = {a,b,c,d} and four token labels T = {0,1,2,3}. An input is a complete Boolean table A indexed by R × T. Write A(r,t)=1 when token t is permitted for request r.

For I ⊆ R define N_A(I) = {t ∈ T : there exists r ∈ I with A(r,t)=1}. This is a set computed from the given table; repeated use of a token label counts once.

The legal-input predicate H(A) is:

    for every I ⊆ R, |N_A(I)| ≥ |I|.

The target is:

    for every A satisfying H(A), there exists f : R → T
    such that A(r,f(r))=1 for every r,
    and f(r) ≠ f(s) whenever r ≠ s.

The four values f(a), f(b), f(c), f(d) are one simultaneous choice. Each may depend on the entire table A. A value chosen for one request is the same value wherever that request is referred to.

Native evidence is the complete sixteen-entry Boolean table together with exact finite evaluation of the displayed predicates. The input class consists of all such tables satisfying H, not merely the examples below. The source is not supplied as a graph or a drawing.

## Illustrated input

Column order is 0,1,2,3; row order is a,b,c,d.

    A0 = [ [1,1,0,0],
           [1,1,0,0],
           [1,0,1,0],
           [0,1,0,1] ]

## Unfamiliar input for reader transfer

    A1 = [ [1,1,0,0],
           [0,1,1,0],
           [0,0,1,1],
           [1,0,0,0] ]

The reader should obtain all four values of f from the supplied table and the invented construction. A successful verdict by itself does not discharge this task.

## Hypothesis and observation controls

First retain the identical illustrated input A0 but replace H with H2:

    for every I ⊆ R with |I| ≤ 2, |N_A(I)| ≥ |I|.

Reassess the same universal target over that changed legal class.

The following input is also supplied for comparing H and H2:

    B = [ [1,1,0,0],
          [1,1,0,0],
          [1,1,0,0],
          [0,0,1,1] ]

One proposed simplified observation reports only the four row sums, the four column sums, and whether every set of at most two requests can be assigned distinct permitted tokens. Analyze whether that observation is sufficient for the needed inference and construction. The complete tables remain available for repairing an insufficient observation.

A second proposed observation reports only |T|, each row sum, and the cardinality of every intersection of two rows' permitted-token sets. For this observation, additionally compare:

    C = [ [1,1,0,0],
          [1,0,1,0],
          [1,0,0,1],
          [1,1,0,0] ]

    D = [ [1,1,0,0],
          [1,0,1,0],
          [0,1,1,0],
          [1,1,0,0] ]

## Dependency control

Keep the original predicate H and the same native target for completed tables. Change the permitted dependence of the choices: the rows arrive in the fixed order a,b,c,d. The value f(r) must be chosen when row r arrives; it may depend on that row and all earlier rows, and it cannot later be revised. The complete final table is promised to satisfy H.

In exact terms, seek functions g_a(A_a), g_b(A_a,A_b), g_c(A_a,A_b,A_c), g_d(A_a,A_b,A_c,A_d) whose four outputs meet the target for every legal completed table. These are one strategy over the class, not separate choices made after observing each complete table.

The following two complete tables are supplied as additional inputs for checking that dependence requirement:

    E0 = [ [1,1,0,0],
           [1,0,0,0],
           [0,0,1,0],
           [0,0,0,1] ]

    E1 = [ [1,1,0,0],
           [0,1,0,0],
           [0,0,1,0],
           [0,0,0,1] ]

## Boundaries and optional extension

The required claim is the complete four-request/four-token finite class above. Any claimed extension to arbitrary finite equally sized R and T must be proved uniformly; testing more sizes is not a proof of that extension. Empty sets, duplicate rows, unused tokens, and partially completed choices should be handled or explicitly located in the construction's invariant if the extension is developed.
