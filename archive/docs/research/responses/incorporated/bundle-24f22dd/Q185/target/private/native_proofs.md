# Independent native proofs

These proofs concern only the two committed systems of affine equations.
They do not specify a depiction or an interpretation of visible features.

## Primary full system

The four left-hand sides sum to

\[
(x_0+x_1)+(x_1+x_2)+(x_2+x_3)+(x_3+x_0)
=2(x_0+x_1+x_2+x_3)=0
\]

in \(\mathbb F_2\). The four right-hand sides sum to one. If all four
equations held, adding equalities would therefore give \(0=1\), which is
false in \(\mathbb F_2\). There is no simultaneous satisfying assignment.

## Every proper subfamily

Every subfamily of three equations has an explicit satisfying assignment:

| Omitted equation | \((x_0,x_1,x_2,x_3)\) |
|---|---|
| C0 | \((0,1,1,1)\) |
| C1 | \((0,0,1,1)\) |
| C2 | \((0,0,0,1)\) |
| C3 | \((0,0,0,0)\) |

Substitution verifies each row. In each row the omitted equation is false,
and the other three are true. Every proper subfamily of the four equations
is a subset of at least one of these four triples, so the corresponding
assignment satisfies that subfamily. In particular, all pairs and all
triples are satisfiable, while the full system is not.

For a subfamily of \(k<4\) equations, the selected equalities or inequalities
between neighboring bits form disjoint paths and isolated variables. Choose
one bit freely per path or isolated variable; each equation then determines
the next bit along its path. There are \(4-k\) independent choices, hence
exactly \(2^{4-k}\) satisfying assignments. The independent checker also
enumerates all sixteen assignments and verifies each of these counts.

Each individual predicate has eight satisfying assignments. The four
native truth sets are distinct: the table gives, for every predicate, an
assignment that falsifies that predicate and satisfies the other three.

## Changed constant

After C3 is changed to \(x_3+x_0=0\), the all-zero assignment satisfies all
four equations. The first three equations require
\(x_0=x_1=x_2=x_3\). Both possible common bit values satisfy the changed
fourth equation. Thus the full solution set is exactly
\(\{(0,0,0,0),(1,1,1,1)\}\).

Every proper subfamily remains satisfiable, with the same count
\(2^{4-k}\) for a subfamily of size \(k<4\). Therefore the change of one
native constant changes exactly one of the fifteen Boolean feasibility
answers: the query selecting all four equations. It changes neither any
single-predicate satisfiability answer nor any pairwise or triple answer.

## Independent executable verification

`check_native.py` checks the public packets against the stated equations and
then evaluates all assignments directly. Its Boolean-bit evaluation and
its integer-modulo-two evaluation must agree on every row. It evaluates all
fifteen nonempty subfamilies for each packet and checks the explicit
three-equation witnesses above. It imports no reusable-method module.

The script is executable with Python's standard library. Its committed
output is `native_checks.json`.
