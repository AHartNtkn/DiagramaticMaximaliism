# Independent symbolic inquiry: source A

## Result and scope

The first conjecture was false: `compose(a07,a07)` is `a10`, not `a00`. Its alternatives were complete lawful assignments of the twelve native identifiers to even permutations of four letters. After that one discriminating cell, seven further cells determined both complete left multiplication functions for `a01` and `a03`. These functions reach every native identifier and, by associativity, determine all 144 composition cells and all twelve inverse cells. The final result is an exact construction of the entire native algebra from **32 charged cells**, including the same 24 initial cells given to the graphical investigator. No private native table, figure, other investigator's result, or other ledger was read.

The reconstructed algebra admits coordinates

\[
(v,i)\in\{0,1\}^2\times\mathbb Z/3\mathbb Z,
\qquad
(v,i)(w,j)=(v+R^i w,i+j),
\]

where the vector sum is coordinatewise modulo two and

\[
R(\alpha,\beta)=(\beta,\alpha+\beta).
\]

`A_verify.py` proves the reconstruction by exact finite checks on the recorded cells and the two generator functions. It does not query the source. The permutation description conventionally called \(A_4\) is verified as an equivalent construction, rather than assumed from its name.

## Information and chronology

Only the comparison contract and public schema, access program, README, and commitments were read before the gate. The exact initial request array was then copied from the permitted `designer-a/requests_initial.json` to `A_requests_initial.json`. It requested six inverses, twelve cells in the identity's composition row, and the first six cells in the `a01` row. All 24 requests were charged to role `symbolic_a`; their literal results are in `A_initial.jsonl`.

The first mathematical reorganization was to write \(e=a00\), \(x=a01\), \(t=a03\), and juxtaposition for `compose`. The initial cells gave

\[
x^2=a02,\quad x^3=e,\quad t^2=e,\quad xt=a06,
\quad a04=tx^2,\quad a08=xtx^2.
\]

Consequently `a08` is an involution distinct from both `e` and `t`. The function \(L_x(y)=xy\) divides the twelve identifiers into four cycles of length three. Initial data supplied a complete first cycle and prefixes of the other three. This was a symbolic partition of a finite set, not a drawing.

A recalled candidate family was then introduced: even permutations of four letters. This recognition is prior mathematical knowledge, not an empirical discovery or a consequence claimed from the initial cells. `A_candidates.py` explicitly constructs the twelve permutations, checks closure, identity, inverses, and all 1,728 associativity triples, and enumerates four assignments consistent with every initial record. No group-classification theorem is used. The log does not claim that these four assignments exhaust every group satisfying the initial cells.

The **first substantive conjecture** was that `a07 = x*a05` is self-inverse. This would make it the third nonidentity involution suggested by the two already deduced. The conjecture was provisional: among the four lawful candidate assignments, two give `a07*a07 = a00`, one gives `a11`, and one gives `a10`. The alternatives differ in a fixed native identifier's algebraic property, while their unlabelled groups are isomorphic. They are not presented as distinct abstract group types.

All four complete assignments, their law checks, the proposed test, and the prediction were written to `A_prediction01.json` before any additional source request. Its SHA-256 seal is `0b9018f7eed5f9a1ad97cc4111ff8a7a193c7ad886388491d9b437d1c273da07`. The first test was the uninspected cell

\[
a07\,a07\stackrel{?}=e.
\]

The result, recorded in `A_test01.jsonl`, was `a10`. The conjecture was rejected; the second of the four candidate assignments survived this test. The failed conjecture is preserved without revision.

A second sealed prediction, `A_prediction02.json`, proposed seven generator cells. All seven predictions were confirmed in `A_generators.jsonl`. These cells were chosen to complete the two generator functions by using their known orders; they were not seven arbitrary spot checks of an assumed table.

## Exact reconstruction proof

The declared laws imply cancellation: if \(ab=ac\), left multiplication by the inverse of \(a\) gives \(b=c\). They also imply uniqueness of inverses: if \(ba=e=ac\), then \(b=b(ac)=(ba)c=c\). Therefore taking inverses twice returns the original element, and \((ab)^{-1}=b^{-1}a^{-1}\), since direct multiplication verifies both required inverse equations.

These elementary consequences justify \(a04=(xt)^{-1}=tx^2\), using the inspected inverse of `a04`. Since \(t^2=e\), they also give \(t\,a04=x^2\). Associativity gives \(L_{ab}=L_a\circ L_b\). Thus \(L_x^3\) is the identity and \(L_t^2\) is the identity. Their nonidentity elements have no fixed points, by cancellation.

The three queried products `x*a06`, `x*a07`, and `x*a08`, together with the initial prefixes, determine

\[
L_x=(a00\ a01\ a02)
     (a03\ a06\ a09)
     (a04\ a08\ a10)
     (a05\ a07\ a11).
\]

Here a parenthesized list specifies a function: each identifier maps to the next and the final identifier maps to the first. It denotes neither a stored record nor an equality of identifiers.

The four queried products `t*a01`, `t*a06`, `t*a07`, and `t*a08`, together with the inverse deductions, determine

\[
L_t=(a00\ a03)
     (a01\ a05)
     (a02\ a04)
     (a06\ a10)
     (a07\ a09)
     (a08\ a11).
\]

Every identifier has a word in \(x,t\), evaluated using these two proved functions:

| Native identifier | Word |
|---|---|
| a00 | e |
| a01 | x |
| a02 | xx |
| a03 | t |
| a04 | txx |
| a05 | tx |
| a06 | xt |
| a07 | xtx |
| a08 | xtxx |
| a09 | xxt |
| a10 | txt |
| a11 | xxtx |

For a word \(a=s_1\cdots s_k\), associativity gives

\[
ab=L_{s_1}\bigl(L_{s_2}(\cdots L_{s_k}(b)\cdots)\bigr).
\]

This determines each native composition entry from the proved generator functions. The word for `a00` is empty and acts as the identity. Every native inverse is the unique identifier whose products with the given identifier in both orders equal `a00`. This proves that the reconstruction is forced by the 32 records and the declared laws; it is stronger than agreement of a proposed model with a sample.

## Coordinate construction and generalization boundary

The derived products prove that

\[
V=\{a00,a03,a08,a11\}
\]

is closed under composition. Its three nonidentity members square to the identity, and `a03*a08 = a08*a03 = a11`. Assign them respectively the vectors \((0,0),(1,0),(0,1),(1,1)\). Conjugation by \(x\) cycles `a03`, `a08`, and `a11`, acting on these vectors by \(R\). In particular \(R^3\) is the identity and \(R\) preserves vector addition. These claims can be checked directly from the reconstructed operations, as `A_verify.py` does.

Every native identifier has exactly one expression \(v x^i\), with \(v\in V\) and \(i\in\{0,1,2\}\):

| Native identifier | Vector v | Exponent i |
|---|---|---:|
| a00 | (0,0) | 0 |
| a01 | (0,0) | 1 |
| a02 | (0,0) | 2 |
| a03 | (1,0) | 0 |
| a04 | (1,0) | 2 |
| a05 | (1,0) | 1 |
| a06 | (0,1) | 1 |
| a07 | (0,1) | 2 |
| a08 | (0,1) | 0 |
| a09 | (1,1) | 2 |
| a10 | (1,1) | 1 |
| a11 | (1,1) | 0 |

Now

\[
(vx^i)(wx^j)=v(x^iwx^{-i})x^{i+j}
            =(v+R^iw)x^{i+j},
\]

which proves the advertised product rule. The inverse rule is

\[
(v,i)^{-1}=(R^{-i}v,-i).
\]

This construction explains all observed and unobserved products. It also locates the boundary of a simpler coordinatewise-addition rule: the first vector must be added to a rotated second vector. Setting \(R\) to the identity gives another lawful twelve-element group, but it would be commutative and would contradict `x*t = a06` and `t*x = a05`. Thus the group laws and cardinality alone do not justify the source's specific rule. The exact generator observations establish the required action.

## Checks, costs, and files

The source cost is 24 initial cells + 1 first test + 7 generator cells = **32 / 128**, with no repeated requests and 96 cells unused. The final inference determines 144 composition cells and 12 inverse cells. It does not read those unqueried cells from the private table.

`A_verify.py` reuses only the charged records. It verifies both seals, all 32 records, reachability of all twelve identifiers, all 1,728 associativity triples of the inferred operation, all 144 coordinate product equations, and all 144 product equations for the recalled permutation model. `A_candidates.py` supplies the independent, explicit admissibility checks for the first alternatives. No native query is performed by either verifier. Invention effort is unmeasured; no elapsed-time or human-performance conclusion is claimed.

Run from any directory:

```sh
python /workspace/scratch/9c08d122ac26/q184v3/symbolic/A_candidates.py
python /workspace/scratch/9c08d122ac26/q184v3/symbolic/A_verify.py
```

`A_derived_operations.json` supplies the complete exact operation tables, generator functions, words, and coordinates. `A_check_report.json` supplies the machine-readable checks and source-cell cost. The initial and additional request arrays, their literal JSONL results, the two sealed predictions, their SHA-256 files, and `events.jsonl` preserve the inquiry chronology.
