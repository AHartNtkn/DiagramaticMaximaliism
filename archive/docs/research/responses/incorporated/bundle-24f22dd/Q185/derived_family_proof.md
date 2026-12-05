# A constructive family theorem extracted after the Q185-R2 blind trial

**Status:** `post_trial_derived_family = true`; `blind_invention_success = false`.

This theorem and `derived_family.py` were written after the blind designers had
finished and the recorded selector had chosen their outputs. They were not
resources supplied to the frozen proposer. They give future users a proved
constructor for a recognizable native family. They do not establish that the
bounded learned proposer always discovers this constructor, or any figure, for
every member of that family.

The closed-law construction is the selected donor output: three filled triangles
and the perimeter of their outer triangle. The strict-law construction is the
selected changed-donor output: four closed half-square triangles. The program
uses precisely their coordinates and primitive kinds, renaming owners according
to the input order. `derived/demo_checks.json` checks this provenance against the
selected submitted scenes and records unchanged hashes of the protected files.

## 1. Native condition and its recognition

Let \(D\) be a domain and let \(P_0,P_1,P_2,P_3\) be four predicates on it. For a
selected index set \(S\subseteq\{0,1,2,3\}\), the native question is

\[
F(S)\iff \exists d\in D\;\bigwedge_{i\in S}P_i(d).
\]

Assume exactly these five existential facts:

\[
F(\{0,1,2,3\}\setminus\{j\})=\mathsf{true}\quad(j=0,1,2,3),
\qquad F(\{0,1,2,3\})=\mathsf{false}.
\tag{1}
\]

The condition is recognizable by four triple queries and one full-family query.
No choice of medium, coordinates, or visual relation appears in it. If the
queries return witnesses, take a witness \(w_j\) for the triple omitting \(j\).
Otherwise a finite-domain implementation searches the domain to find one.

For every \(i,j\),

\[
P_i(w_j)\iff i\ne j.
\tag{2}
\]

For \(i\ne j\), this follows from the query that produced \(w_j\). If
\(P_j(w_j)\) also held, \(w_j\) would satisfy the full family, contrary to (1).
The four witnesses are distinct: for \(j\ne k\), \(w_j\) violates \(P_j\) and
\(w_k\) satisfies \(P_j\).

Every proper selected family is satisfiable. Choose any omitted index \(j\);
then (2) makes \(w_j\) a witness for all selected predicates. Thus

\[
F(S)\iff S\ne\{0,1,2,3\}.
\tag{3}
\]

This also covers the empty family: any \(w_j\) proves that \(D\) is nonempty.
The frozen verifier admits the fifteen nonempty families; the derived native
certificate additionally checks the empty-family convention.

The mathematical theorem applies to any domain with (1) and the four witnesses.
The executable accepts the frozen `Native` packet language and its existing
bounds: one to four variables, at most sixteen assignments, and exactly four
predicate IDs for this constructor. These implementation bounds are not changed.

## 2. Closed-law construction: a triangular fan and a perimeter

Use the four reference points

\[
p_0=(0,0),\quad p_1=(4,0),\quad p_2=(2,4),\quad p_3=(2,1).
\]

Let \(\Delta=\operatorname{conv}\{p_0,p_1,p_2\}\). Its fourth reference point
\(p_3\) is strictly interior because its barycentric coordinates relative to
\((p_0,p_1,p_2)\) are

\[
\delta=(3/8,3/8,1/4),
\]

whose entries are positive and sum to one. Construct the owned regions

\[
\begin{aligned}
G_0&=\operatorname{conv}\{p_1,p_2,p_3\},\\
G_1&=\operatorname{conv}\{p_0,p_2,p_3\},\\
G_2&=\operatorname{conv}\{p_0,p_1,p_3\},\\
G_3&=[p_0,p_1]\cup[p_1,p_2]\cup[p_2,p_0]=\partial\Delta.
\end{aligned}
\tag{4}
\]

The first three marks are filled closed triangles. The fourth is the union of
three closed segments; its triangular interior is not drawn as part of that
owned region. The reader tests whether the selected regions have a common
point:

\[
R_{\mathrm{closed}}(S)\iff
\dim\bigcap_{i\in S}G_i\ge0,
\]

with dimension \(-1\) for the empty set.

### Reference-point incidence

For every \(i,j\),

\[
p_j\in G_i\iff i\ne j.
\tag{5}
\]

For \(i\le2\), all three listed vertices in (4) belong to \(G_i\). The omitted
outer vertex \(p_i\) cannot belong: it is an extreme vertex of \(\Delta\), and
the other two outer vertices together with the strictly interior point do not
have it as a convex combination. For \(i=3\), each outer vertex is on the
perimeter, whereas the strictly interior point \(p_3\) is not.

### The full intersection is empty

Here is an algebraic verification that does not rely on a visual impression of
the fan. A point \(x\in\Delta\) has unique barycentric coordinates
\(\lambda_0,\lambda_1,\lambda_2\ge0\), summing to one. For \(i\le2\),

\[
x\in G_i
\iff
\frac{\lambda_i}{\delta_i}
\le\frac{\lambda_j}{\delta_j}\quad\text{for every }j\in\{0,1,2\}.
\tag{6}
\]

To prove the forward implication, write \(x=t p_3+u p_j+v p_k\), where
\(\{j,k\}=\{0,1,2\}\setminus\{i\}\), the coefficients are nonnegative, and
\(t+u+v=1\). Then \(\lambda_i=t\delta_i\), while
\(\lambda_j\ge t\delta_j\) and \(\lambda_k\ge t\delta_k\).

Conversely, put \(t=\lambda_i/\delta_i\). Equation (6) gives
\(u=\lambda_j-t\delta_j\ge0\) and
\(v=\lambda_k-t\delta_k\ge0\). Their sum with \(t\) is one, giving the
required convex combination. In particular \(t\le1\).

If \(x\) belongs to all three filled triangles, every ratio in (6) is minimal,
so all three ratios are equal. Their \(\delta\)-weighted average is one;
therefore every ratio is one and \(x=p_3\). Consequently

\[
G_0\cap G_1\cap G_2=\{p_3\},
\qquad
\bigcap_{i=0}^3G_i=\varnothing.
\tag{7}
\]

For any proper \(S\), an omitted \(j\) gives a common point \(p_j\) by (5).
Equations (3), (5), and (7) prove

\[
F(S)\iff R_{\mathrm{closed}}(S).
\tag{8}
\]

## 3. Strict-law construction: four half-square triangles

Use the square corners

\[
p_0=(1,1),\quad p_1=(-1,1),\quad
p_2=(-1,-1),\quad p_3=(1,-1),\quad o=(0,0),
\]

and construct

\[
T_i=\operatorname{conv}\{p_j:j\ne i\}.
\tag{9}
\]

Each native predicate owns one filled closed triangle. The reader now requires
a positive-dimensional common intersection:

\[
R_{\mathrm{strict}}(S)\iff
\dim\bigcap_{i\in S}T_i>0.
\]

For every \(i,j\), \(p_j\in T_i\iff i\ne j\). Three of the square corners
are the triangle's listed vertices. The fourth violates its diagonal half-plane
inequality and is excluded. Every triangle also includes the origin. Within the
square their exact inequalities are

| Owner | Additional half-plane inequality |
|---|---|
| \(P_0\) | \(x+y\le0\) |
| \(P_1\) | \(y-x\le0\) |
| \(P_2\) | \(x+y\ge0\) |
| \(P_3\) | \(y-x\ge0\) |

If \(S\) is proper and \(j\notin S\), both \(o\) and \(p_j\) belong to
every selected triangle. Convexity gives their entire nondegenerate segment
\([o,p_j]\) in the common intersection, which therefore has dimension at least
one.

If all four triangles are selected, the opposite inequalities force
\(x+y=0\) and \(y-x=0\). Hence the full common intersection is exactly
\(\{o\}\), whose dimension is zero. Thus

\[
F(S)\iff R_{\mathrm{strict}}(S).
\tag{10}
\]

The origin does not denote a native assignment. Its role is a geometric point
that survives all four intersections but fails the positive-dimensional test.

## 4. Native witness extraction from either drawing

The accompanying certificate associates \(p_j\) with the derived native witness
\(w_j\). It proves the exact incidence identity

\[
p_j\text{ belongs to the mark owned by }P_i
\iff P_i(w_j)
\iff i\ne j.
\tag{11}
\]

When the geometric reader returns true, inspect the four specified reference
points and choose one that belongs to every selected mark. Such a point exists
by the preceding proofs. Return its associated \(w_j\). Equation (11) proves
that this assignment satisfies every selected native predicate.

For the closed drawing, the reference points are the three outer vertices and
the interior vertex where the three filled triangles meet. For the strict
drawing, they are the four square corners. These coordinates and the witness
table are supplied in the proof certificate. No native-assignment decorations
are added to the scenes; the frozen primary scene budget remains unchanged.

The interpretation preserves existence of a witness for every selected family.
It does not identify every geometric point with a native assignment, nor does
it assert that the four canonical witnesses exhaust all native assignments.
The complete native truth table is separately recorded in each certificate.

## 5. Why these readers respect their donor laws

For finitely many closed real intervals, their common intersection is nonempty
exactly when the largest lower endpoint does not exceed the smallest upper
endpoint. As horizontal segments, this is exactly dimension at least zero.

For finitely many strict real bounds, simultaneous feasibility requires the
largest lower endpoint to be strictly smaller than the smallest upper endpoint.
The displayed closed endpoint segments then have a positive-length common
segment, exactly dimension greater than zero. A common endpoint alone is
insufficient. The strict drawing preserves that distinction by allowing one
common point while rejecting the full native family.

These source arguments establish the respective readers on the full admitted
interval semantics. The program additionally runs the unchanged frozen verifier,
including its 1,465 committed donor observations. The mathematical family proof
above supplies the target warrant; donor compatibility alone would not do so.

## 6. Executable scope, outputs, and negative condition test

Run either constructor on a new finite native packet:

```bash
python3 derived_family.py target/public/primary.json --law closed --out derived/primary_closed
python3 derived_family.py target/public/primary.json --law strict --out derived/primary_strict
```

Each accepted run writes the complete scene, exact SVG, native certificate, and
frozen-verifier receipt. The receipt checks all fifteen nonempty native subsets
and all sixty-four ordered selections, including readings recovered from the
exported SVG. The certificate records all native assignments, the five condition
queries, four derived witnesses, every reference-point incidence, every query's
exact common geometry, and the extracted native witness when one exists.

The source title is presentation metadata. If a mathematically valid `Native`
packet lacks a title, the constructor adds only a title in a new export copy;
its certificate records that normalization. It never changes the source packet.

To reproduce both committed-primary runs, check equality with the selected
blind output coordinates, and test rejection of the committed changed packet:

```bash
python3 derived_family.py --demo
```

The changed packet makes the full native family satisfiable. It therefore fails
condition (1) and is rejected under both laws **before any derived figure is
drawn**. The rejection certificate gives an actual full-family witness. Copying
either constructor's figure to that input would incorrectly reject its full
query; the native recognition step prevents that false analogy.

The demonstration records that frozen resources, trial files, and the author's
commitment were unchanged. Every derived result is explicitly tagged
`post_trial_derived_family=true` and `blind_invention_success=false`.

This is a constructive reach theorem for future use of the extracted
constructor. It is separate from the evidence that the earlier, bounded learned
procedure invented the two particular trial constructions.
