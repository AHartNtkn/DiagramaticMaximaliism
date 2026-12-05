# Q189, request 03 · Inventing a compositional intermediate type

## Result

The previous response found factors on existing native fields. This response
constructs a new type even when every proper native-field projection is full.
Its values are distinct transformations of native values, its multiplication
is composition of those transformations, and its graphical interpretation is
computed as an exact finite permutation action.

The construction applies to a recognizable class of finite four-place laws.
It discovers which cuts admit a deterministic join, derives the intermediate
values without choosing a native origin, and proves what arbitrary public
reuse can express. It also distinguishes three different counts: native
assignments, assignments of actual new typed values, and assignments of
representatives used to define those values. The distinction is necessary for
the native assignment-count operation in the independent brief.

The source, method, public author kit, independent designer, author handoffs,
complete programs and executed checks are supplied in Q189R3-evidence.

## 1. Starting information and the method's actual scope

Let \(X\) be a finite nonempty set of named native values, of cardinality \(q\).
The input is a relation \(R\subseteq X^4\), given by all its allowed rows. The
native constructors are fresh copies of \(R\), explicit equality of field
identities, renaming, and existential hiding. An independent native range is
therefore already specified:

\[
\mathcal N_R=
\{\text{relations on named \(X\)-fields defined by finite conjunctions of
copies of \(R\) and equality, followed by hiding}\}.
\]

The native count of an authored expression counts assignments to its actual
field names, including hidden names. Repeated references to one field denote
one assigned value. Two different fields required to agree still receive
equal values; that equation does not introduce an extra choice.

Observing a supplied native value is allowed. Adding a singleton constraint
for an arbitrarily selected value is a different constructor and is not
provided. In particular, there is no distinguished point of \(X\).

The method uses general finite constructions: products, functions, equality of
functions, equivalence relations and quotients, composition and inversion of
bijections, and actions on coset sets. Its physical resources are readable
typed references and editable strand diagrams. These are genuine commitments:
the procedure searches for a finite transport interpretation and for a
faithful permutation display. It does not search every mathematical concept
or every physical notation.

No intermediate alphabet, cut, group operation, native point, subgroup,
strand count, input/output orientation or candidate factor list is supplied.

### 1.1 A native condition that can be checked before the intermediary exists

Try all 24 orderings of the four field roles. In an ordering
\(H(x,y,z,w)\), check that every triple \(x,y,z\) has exactly one permitted
\(w\), denoted \(h(x,y,z)\). Check the identities

\[
h(x,y,y)=x,\qquad h(y,y,x)=x,
\tag{1}
\]

\[
h(h(x,y,z),u,v)=h(x,y,h(z,u,v)).
\tag{2}
\]

These are equalities between native completions, checked directly from the
input rows. A nonempty ternary structure satisfying (1)–(2) is a heap.
The name identifies the verified native structure; it does not supply an
intermediate group or an origin. All passing orientations are returned.

If none passes, the specialization declines to assert a transport
decomposition. The original four-place rule remains a complete notation for
the original native range, using fresh copies and explicit agreements.
Failure of this recognizer is not an impossibility theorem against every
intermediary.

The implementation returns a concrete native failure for each rejected
orientation: conflicting outputs, a missing completion, a failed identity,
or a failed instance of (2). If all orientations fail, it produces an exact
native-stamp kit with the original rows, equality, weighted promotion and
reuse. It grants no transport or free-value constructor. The supplied
two-value nonheap fixture has eight rows; two copies produce sixteen native
assignments and four public tuples of weights 6, 2, 5 and 3. Its full allowed
table is printed in the fallback figure. This is an executed whole-rule
language, not an unfinished decomposition.

Heap theory and its relationship with groups and torsors are established
mathematics; see [Bertram and Kinyon, *Associative Geometries I*](https://arxiv.org/abs/1005.3192).
The contribution here is the effective discovery, typed public interpretation,
cut test, count analysis and authoring demonstration for this request.

### 1.2 Why existing-field projections cannot solve this case

For any temporary choice \(o\in X\), equations (1)–(2) give a group operation
\(x*_o y=h(x,o,y)\), identity \(o\), and inverse \(h(o,x,o)\).
Associativity is (2), and the identity/inverse laws follow from (1)–(2).
In these temporary coordinates,

\[
h(x,y,z)=x*_o y^{-1}*_o z.
\tag{3}
\]

Consequently any three coordinates in \(H(x,y,z,w)\) uniquely determine the
fourth. Every proper projection of the four-place relation is full.
Conjoining any collection of those proper projections imposes no restriction,
whereas \(H\) has \(q^3\) of the \(q^4\) assignments when \(q>1\).

The temporary \(o\) proves this fact. It is not a new native constant or a
selected point required by the discovery construction below.

## 2. Discover the cut before choosing its graphical interface

For each of the three unordered partitions of the four roles into two pairs,
make the bipartite relation \(E\subseteq A\times B\), where each vertex is a
native assignment to one pair.

Ask whether there are total deterministic signatures
\(\alpha:A\to I,\ \beta:B\to I\) such that

\[
(a,b)\in E\quad\Longleftrightarrow\quad\alpha(a)=\beta(b).
\tag{4}
\]

For these full-support relations, such signatures exist exactly when the
nonempty row neighborhoods are disjoint or equal. Equivalently, every connected
component of the bipartite graph is complete bipartite.

**Proof.** If (4) holds, any two rows with a common neighbor have equal
signatures and therefore equal neighborhoods. Conversely, use each distinct
nonempty row neighborhood as one value of \(I\). A right vertex belongs to
exactly one of them and receives that value. ∎

This is a terminating algorithm. It returns all passing cuts, their signatures
and exact rectangles. A failure certificate consists of two left assignments
with a common right assignment and another right assignment allowed for only
one of the two.

The quotient here is an initial discovery device. It does not yet justify
opaque signature labels as useful public mathematics. Section 3 derives their
operational meaning and Section 4 certifies their unrestricted typed reuse.

### 2.1 Noncommutativity makes the cut consequential

In the temporary coordinates (3), two cuts work:

\[
(x,y)\mid(w,z):
\quad xy^{-1}=wz^{-1},
\tag{5}
\]

\[
(x,w)\mid(y,z):
\quad x^{-1}w=y^{-1}z.
\tag{6}
\]

Their interfaces are respectively left and right transports. Each has \(q\)
values. They are alternative decompositions of the same native law.

The second interface has native functions
\(\rho_{xw}(t)=h(t,x,w)\). Apply the same construction to the reversed heap
\(\bar h(x,y,z)=h(z,y,x)\), obtained by a passing role orientation, to derive
these right transports and their public operations. The proofs and native
compiler below apply after that role permutation. Left and right transport
alphabets are separately derived sorts; equal cardinalities do not license
identifying their value labels.

The crossed cut \((x,z)\mid(y,w)\) works under contract (4) exactly when the
group is abelian. If it is abelian, the law becomes \(xz=wy\), giving (4).
If not, choose a noncentral \(k\). The rows \((k,e)\) and \((e,k)\) have
neighborhood functions

\[
y\mapsto ky^{-1},\qquad y\mapsto y^{-1}k.
\]

They agree precisely on the nonempty proper centralizer \(C_G(k)\), so their
neighborhoods overlap without equality. This is the required obstruction.

There are \(q\) disjoint rectangles at either transport cut. A nonempty
rectangle contained in \(H\) cannot cover entries from two different such
rectangles: their cross-combinations would be forbidden. Thus any exact
one-hidden-variable rectangle factorization at that cut requires at least
\(q\) latent values. The discovered interface attains that lower bound.

For the crossed cut, the number of distinct row functions is
\(q^2/|Z(G)|\). Indeed, the functions
\(y\mapsto xy^{-1}z\) and \(y\mapsto x'y^{-1}z'\) agree exactly when
\[
x'^{-1}x=z'z^{-1}\in Z(G).
\]
Each equality class of native pairs therefore has \(|Z(G)|\) members.
These row functions need not be the original translation group. Merely naming
them does not certify their arbitrary public reuse.

If a future author insists on the failed cut and contract (4), no such split
exists. Retain the whole native rule there, use either discovered transport cut,
or change the native premise to an abelian heap. Sending the entire left pair
to a remaining global checker is also exact, but receives no compression claim.

## 3. Invent the new type from native sections

For \(x,y\in X\), construct the native function

\[
\tau_{xy}:X\to X,\qquad \tau_{xy}(z)=h(x,y,z).
\]

Define \(G\) to be the set of distinct functions obtained this way. Two pairs
denote the same \(G\)-value exactly when their functions are equal. No pair is
declared the preferred representative.

The native identities prove

\[
\tau_{xx}=1_G,\qquad
\tau_{xy}^{-1}=\tau_{yx},\qquad
\tau_{xy}\tau_{uv}=\tau_{h(x,y,u),v},
\tag{7}
\]

where \(gh\) means \(g\circ h\): apply \(h\) first.
Thus \(G\) is a group of actual permutations of \(X\).

The action is regular. A translation sending \(z\) to \(u\) exists:
\(\tau_{uz}(z)=u\). It is unique, because if \(h(x,y,z)=u\), then

\[
\tau_{uz}(t)
=h(h(x,y,z),z,t)
=h(x,y,h(z,z,t))
=\tau_{xy}(t).
\]

Evaluation at any one \(z\) is therefore a bijection \(G\to X\), and
\(|G|=q\). The new value has a concrete interpretation: a transport of all native
values, independent of which native pair was used to specify it.

Define the typed operations

\[
\delta:X\times X\to G,\quad\delta(x,y)=\tau_{xy},
\qquad
\operatorname{act}:G\times X\to X,\quad(g,z)\mapsto g(z).
\]

Then

\[
H(x,y,z,w)
\iff
\exists!g\in G\
[\delta(x,y)=g\ \land\ \operatorname{act}(g,z)=w].
\tag{8}
\]

The two independently authored sections can exchange one \(G\)-value at
the discovered cut. Equation (8) is a bijection between original native rows
and the extended rows, so this private refinement preserves original native
assignments and their counts exactly.

The intermediate is neither a proper projection nor a native \(X\)-value
selected by a hidden origin. It is a quotient of native pairs, with a verified
action, composition and inverse.

## 4. Why public reuse does not silently change the native relation range

Reconstructing one source is insufficient. The new parts must remain justified
when authors make arbitrary finite networks of them.

Represent a \(G\)-variable \(g\) by a pair \((a,b)\in X^2\), with meaning
\(\tau_{ab}\). Equality of representatives is native:

\[
(a,b)\sim(c,d)\quad\Longleftrightarrow\quad H(a,b,d,c).
\tag{9}
\]

The regular action proves (9): the two permutations agree exactly when they
agree at \(d\). This equivalence uses one native relation, rather than an
unbounded table of future tests.

For representatives \(g=(a,b),h=(c,d),k=(e,f)\), the public cells have the
following native definitions:

| Public constraint | Native construction |
|---|---|
| \(g=h\) | \(H(a,b,d,c)\) |
| \(\delta(x,y)=g\) | \(H(x,y,b,a)\) |
| \(\operatorname{act}(g,x)=y\) | \(H(a,b,x,y)\) |
| \(g=1_G\) | \(a=b\) |
| \(h=g^{-1}\) | \(H(b,a,d,c)\) |
| \(k=gh\) | \(\exists u\,[H(c,d,f,u)\land H(a,b,u,e)]\) |
| Free native \(x:X\) | \(H(x,x,x,x)\) |
| Free transport \(g=(a,b)\) | \(H(a,a,a,a)\land H(b,b,b,b)\) |

The repeated coordinates in a diagonal instance are explicit identity
agreements on its native fields. The heap identities make it true for every
assigned value, so it introduces a free native field without a value pin or
an additional witness choice. If a compiler name otherwise participates only
in equality, the compiler introduces it by this same diagonal native rule.

Use one representative pair per distinct \(G\)-identity, not a fresh pair for
each reference to that identity. Rename private native names apart between
independent instances. Substitution of the definitions in the table compiles
every typed assembly into a native expression using exactly the allowed
constructors.

Conversely, (8) expands each native \(H\)-instance into typed parts. Therefore

\[
\{\text{\(X\)-relations obtained from typed assemblies by hiding \(G\)}\}
=\mathcal N_R.
\tag{10}
\]

This covers arbitrarily large future assemblies, not only the finite test
source. Interfaces retaining \(G\)-values denote the corresponding relations
on the explicitly defined quotient \(X^2/{\sim}\).

The public typed range can also be described without diagrams: finite systems
of coefficient-free group equations and regular-action equations, with
equality and existential quantification. A group word is constructed by
multiplication and inversion; arbitrary equations compare their results.
Native \(X\)-values and transport \(G\)-values remain distinct sorts.

### 4.1 Constants and certified macros are genuine restrictions

The identity \(1_G\) is definable by (9). An arbitrary named nonidentity
transport is not thereby a new constant constructor. Likewise a printed
native label does not add its singleton relation. The authoring engine rejects
an unsupported pin operation and rejects mixed \(X/G\) arguments.

New macro types enter the language by promotion from already admitted cells.
The native compiler checks their public interface against their construction
certificate. The public evaluator can evaluate a supplied table, but that
evaluation alone does not certify its native admissibility.
An arbitrary user-written table is not a native admissibility certificate.
A downstream author can use a certified public export without its original
private identities; the separate audit can expand the certificate and verify
both its public relation and its promised counts.

## 5. Derive a graphical meaning that performs the operation

### 5.1 A faithful action supplies the strands

The action on \(X\) immediately gives an exact \(q\)-strand encoding. To discover
whether fewer strands suffice, enumerate subgroups \(L\leq G\), their coset
actions and their kernels

\[
\operatorname{Core}_G(L)=\bigcap_{g\in G}gLg^{-1}.
\]

A family \(L_1,\ldots,L_s\) gives a faithful action on the disjoint union
\(\bigsqcup_iG/L_i\) exactly when the intersection of these cores is \(\{1_G\}\).
Its strand count is \(\sum_i[G:L_i]\). Search all such families and return all
minimum choices.

This is complete for finite faithful permutation actions. Every orbit of any
finite action is isomorphic to a coset action, and a repeated or redundant
orbit cannot improve a minimum. A transitive-only search would be wrong:
the delivered control for \(C_2^3\) has minimum faithful degree six and minimum
transitive degree eight.

The subgroup/core characterization and exhaustive optimization are established
in [Elias, Silberman and Takloo-Bighash, *Finding minimal permutation
representations of finite groups*](https://homepages.math.uic.edu/~rtakloo/papers/group-paper/delta.9.pdf).
The delivered implementation computes the subgroup data from the derived
group table; it is not handed the desired action.

### 5.2 Public wiring rules

Let \(\lambda:G\hookrightarrow\operatorname{Sym}(D)\) be a computed faithful
action, with \(k=|D|\).

- A marked \(G\)-value is a \(k\)-strand bijection from an ordered input bank to
  an ordered output bank.
- Product \(gh\) connects the full bundle for \(h\), followed by the bundle for
  \(g\).
- Inversion reverses a bundle.
- Identity uses straight strands.
- Equality compares the endpoint permutation. The over/under order at crossings
  and the particular path shape have no meaning.

Following \(k\) paths through two segments computes multiplication. The rule
does not consult the original \(q^3\)-row relation or hide its validator in a
new node.

If \(\lambda(G)\ne\operatorname{Sym}(D)\), arbitrary permutations are not lawful
marked transport values. The public kit supplies the exact image and shortest
signed words in a computed generating set. A word certificate is checked by
following its generator bundles. The image list, generator drawings and
word lengths are charged display data. Generator illustrations are observed
values and membership certificates, not extra constant constructors.

The strands are display coordinates. Only an entire typed \(G\)-bundle is
a native attachment. Making an individual strand independently attachable
would introduce additional predicates, such as a chosen coset stabilizer,
which have not been authorized by the native brief.

### 5.3 Reading native values without adding an origin

Choose a display chart \(x_0\in X\) and print the \(q\)-entry dictionary

\[
F(x)=\lambda(\tau_{x,x_0}).
\tag{11}
\]

This is a bijective code of the supplied \(X\)-values. The type mark on an
\(X\)-frame differs from the type mark on a \(G\)-transport.
The actual checks are

\[
F(g(x))=\lambda(g)F(x),
\qquad
F(h(x,y,z))=F(x)F(y)^{-1}F(z).
\tag{12}
\]

For the second check, trace \(F(z)\), then reversed \(F(y)\), then \(F(x)\),
and compare with \(F(w)\). The chronological order is essential.

Changing charts right-composes every frame by one fixed permutation; equations
(12) remain equivalent. Thus the chart changes the display dictionary,
not the native construction capabilities. In particular, a chart does not
create a public constant of type \(X\).

### 5.4 What can be determined from the figure

A full marked assignment is lawful exactly when every local typed wiring
equation holds. Native labels can be read back through (11). A functional
transport circuit with supplied inputs is evaluated by path composition.
These are exact finite mechanical checks.

For a partially marked relational network with cycles, existence of an
extension is a separate finite constraint problem. The program solves it by
forward checking; the report charges that computation. The notation does not
assert that every global existential problem can be decided by a constant
number of visual inspections.

## 6. Counts: three semantics that must not be conflated

### 6.1 Private refinement of an existing native expression

Replace each \(H\)-instance by (8), with one fresh helper for that instance.
Every original native assignment has one and only one extension. Hiding these
helpers preserves both native output relations and original native assignment
counts. No division or correction is needed.

### 6.2 Arbitrary public assemblies and quotient witnesses

A freely authored typed network may have several \(G\)-assignments above one
assignment to its retained \(X\)-fields. Those are actual typed choices, not
automatically several original native outcomes. The engine reports the joint
typed relation and its private-assignment weights explicitly.

Each \(g\in G\) has \(q\) pair representatives: choose \(b\), then \(a=g(b)\)
is determined. With \(m\) distinct \(G\)-identities, the pair compiler has
exactly \(q^m\) representative assignments for each typed assignment.
The auxiliary \(u\) in a product definition is determined. Consequently

\[
\#\text{raw pair representatives}
=q^m\,\#\text{actual typed assignments}.
\tag{13}
\]

Dividing by the proved factor counts quotient values. It does not by itself
count distinct projected \(X\)-tuples, nor does it preserve the source's raw
hidden-field count. The three quantities are separately reported.

### 6.3 A bijective compilation using a retained native frame

If the assembly already has a native identity \(r:X\), represent each
\(g\in G\) by its unique numerator \(u_g=g(r)\). At each assigned \(r\),
\(g\leftrightarrow u_g\) is a bijection. The compiler becomes

\[
\begin{aligned}
\delta(x,y)=g &\iff H(x,y,r,u_g),\\
\operatorname{act}(g,x)=y &\iff H(u_g,r,x,y),\\
k=gh &\iff H(u_g,r,u_h,u_k),\\
h=g^{-1} &\iff H(r,u_g,r,u_h),\\
g=1_G &\iff u_g=r.
\end{aligned}
\tag{14}
\]

There is exactly one native expansion of each typed assignment. This preserves
raw counts. The value of \(r\) is still arbitrary; choosing an existing variable
for a compiler coordinate is not supplying a native point constant.
The existing \(X\)-identity may be public or private anywhere in the fully
expanded construction certificate. It need not be an exported attachment.

If there is no \(X\)-identity, adding a private free frame gives \(q\) expansions.
The completed native-count language either keeps that frame as an attachment
or counts its \(q\) values. The quotient-count language can erase it and report
the quotient count, but must state that different promise. A new author can
draw the frame using the already admitted free-\(X\) rule.
If a permitted observation supplies a value for a retained frame, the
conditional native count equals the typed count. This observation does not
create a parameter-free native point constructor.

The distinction cannot always be removed without extra structure. Every
closed native expression with at least one field has a free diagonal action
by right translations, hence its count is divisible by \(q\). An expression
with no fields has count one. A transport-only equation can have a canonical
count that is neither one nor divisible by \(q\). Such a count is not the raw
count of any unpointed native expression. Section 8 gives the concrete fresh
source instance.

### 6.4 What an added native point buys

If the brief supplies a native point \(o\), the group law
\[
x*_o y=h(x,o,y)
\]
is now an allowed native-\(X\) operation. Its identity is the supplied \(o\),
and \(g\mapsto g(o)\) identifies \(G\) with \(X\) by an authorized bijection.
Even a transport-only construction then has a bijective native compilation
without a free-frame multiplicity.

Without that premise, no parameter-free constructor can pick a native point.
Every native network admits every all-diagonal assignment, and native
automorphisms act transitively on \(X\). A canonical map selecting a point from
\(1_G\) would have to produce a point fixed by all those automorphisms.
For \(q>1\), none exists.

Thus the unpointed two-sort language and the pointed one-sort language have
different public capabilities. The exact additional premise is a native
point, not an unexplained convention identifying \(X\) and \(G\).

## 7. Promotion, correlation and a richer interface

### 7.1 General finite interface algorithm

For a completed assembly, retain every identity used outside the chosen
subassembly and every identity required by the stated public promise.
Enumerate its satisfying typed assignments and project to those names.
For each retained joint tuple, sum the number of actual private assignments
and any inherited macro multiplicities. This computes an exact joint weighted
relation. A feasibility-only export discards the weights explicitly.

For promised private probes, project jointly to their values as well.
Separate edge marginals are insufficient. A new instance gets fresh private
identities; an identity referenced outside a cut must remain public.

The substitution proof is direct: agreement of independent private assignments
multiplies weights, while hiding sums over the newly hidden assignments.
Equal joint weighted relations therefore have equal values in every admitted
continuation. If only support is promised, existential agreement and hiding
preserve equality of supports. A forgotten probe or count cannot be
reconstructed by a later request.

A functional transport circuit can publish its composite word/wiring formula
instead of a large table. Its internal functional values are uniquely
determined. A general relation may have a large boundary table; the program
charges and exports it, or the author retains the transparent local network.
A macro nickname alone is not a local checking rule.

### 7.2 Equal marginals and equal total counts can conceal a correlation

Compare the relations on two public transports
\[
D=\{(g,h):h=g\},\qquad I=\{(g,h):h=g^{-1}\}.
\]
Both have every value in each one-variable projection, each marginal has
weight one, and both have \(q\) assignments. The continuation \(g=h\) retains
all \(q\) assignments from \(D\), but only the involutions from \(I\).

To express the distinction on native outputs without an unauthorized
transport pin, introduce native \(x,y\) and require \(g=\delta(x,y)\).
After the continuation, \(D\) permits every native pair; \(I\) requires
\(\delta(x,y)^2=1_G\). Whenever \(G\) has a transport of order greater than two,
as in the independent source, a native pair denoting it separates them.
The joint interface visibly permits a question that separate
edge summaries cannot answer.

### 7.3 Equal joint public relations and equal counts can still erase old probes

Use public \((g,a,b)\in G\times X^2\) and actual private native names \(v,w,u,z\).
In both extensions impose \(u=g(v)\) and \(z=g(w)\). Choose:

\[
E_0:\ w=v,
\qquad
E_1:\ w=h(a,b,v).
\tag{15}
\]

Both expose the full relation on \((g,a,b)\), with exactly \(q\) private
assignments at every public tuple. A continuation comparing the old named
anchors \(v=w\) is unrestricted for \(E_0\), but in \(E_1\) it forces \(a=b\),
because a translation fixing a point is the identity.

This is a stronger separation than differing marginals or differing counts.
The same exact public weighted relation can be correct for the restricted
promise and insufficient for a later promise that accesses old native names.

To preserve all four private values, expose one anchor \(v\) and retain the
actual decoder:

\[
\begin{array}{c|ccc}
 &w&u&z\\ \hline
E_0&v&g(v)&g(v)\\
E_1&h(a,b,v)&g(v)&g(h(a,b,v)).
\end{array}
\tag{16}
\]

At each fixed public tuple there are \(q\) possible values of the promised
probe \(v\), so an exact recovering interface needs at least \(q\)
distinguishable states. One \(X\)-valued anchor attains this lower bound by
(16). An alternative is one \(G\)-value \(\delta(v,a)\), decoded using the
already public \(a\). For \(q>1\), an interface with no additional state
cannot recover \(v\); when \(q=1\), the unique values need no retained anchor.
The remaining multiplicity is one. The decoder's meaning matters; recording
only “one anchor” or only “multiplicity \(q\)” would not distinguish the two
extensions.

The attainable clarification is whether the next author may query those old
native identities. The feasibility/count export and the anchor/decoder export
are both complete languages for their respective promises.

## 8. Independent source and independent discovery

### 8.1 What was fixed, and what was withheld

The discovery protocol was recorded before source generation. A separate
context, which received neither the method nor previous examples, was asked to choose
a noncommutative group of order six through twelve and generate its four-place
law. It chose the group, renamed all values and permuted the field roles.
Thus the independent instance was selected within the declared discovery
class; it was not an unrestricted search for a subject.
It supplied eight opaque values, four opaque roles and 512 native rows.
Its only constructors and observations were the ones in §1, including actual
native assignment counts. It supplied no selected point.

A fresh designer context then received only that raw table and the frozen
protocol. It wrote its own complete program, without importing the main
engine or the faithful-action implementation. It recorded its discovered
interpretation and its own chosen continuation before receiving feedback.
The source generator was unsealed afterward.

| Recorded input | SHA-256 |
|---|---|
| DISCOVERY.md | ff440d8a1ae7498352d8be4977ab9c41745ce24865fcf193252b2828972dce2f |
| holdout-source.json | c4468fdb3e55075cba825dd2708da75826c4d34d6d659e795aa946a2cccd39a1 |
| PUBLIC-KIT.md | f3305e9807ae57ef1dfd1725ce2c6f85cffc4c5c03dbd5502f2c6069a29960ae |
| holdout-engine/public-kit.json | cf229be099e4a59897460c8f978d438c47e8446d8da2ae03dc358dd4c4d59825 |

The hashes identify the exact recorded inputs. The independence claim is an
execution protocol for separate agent contexts, not a cryptographic claim
about cognition or a human usability measurement.

### 8.2 What the independent designer found

The values are copper, candle, pebble, thistle, window, orchard, walnut and
linen. The roles are cove, loom, ridge and fern. All fifteen proper projections
are full. Eight role orientations satisfy (1)–(2); the designer selected

\[
(x,y,z,w)=(\text{cove},\text{ridge},\text{loom},\text{fern}).
\]

The algorithm produced:

| Cut in the original role names | Result | Distinct row neighborhoods |
|---|---|---:|
| (cove, loom) \(\mid\) (ridge, fern) | Overlapping unequal neighborhoods; (4) impossible | 32 |
| (cove, ridge) \(\mid\) (loom, fern) | Eight exact transport classes | 8 |
| (cove, fern) \(\mid\) (loom, ridge) | Eight exact transport classes | 8 |

For the failed cut, both left pairs (copper,copper) and (candle,candle) permit
the right pair (pebble,window). Only the first permits (copper,copper) on the
right. These three permitted combinations and the forbidden fourth are the
explicit failure certificate.

The derived group has identity \(G_0\), one element \(G_6\) of order two, and
six elements of order four. Its center is \(\{G_0,G_6\}\). The unsealed
generator identifies it as the quaternion group \(Q_8\); that description was
not an input to the independent designer.

The minimum faithful permutation display has **eight strands**, not fewer.
This has a short proof in addition to exhaustive verification: every
nontrivial subgroup of this group includes its unique element of order two.
That central element therefore belongs to the core of every nontrivial
subgroup. A faithful family must include the trivial subgroup, whose coset
action already has degree eight. The regular action attains the bound.

The construction therefore makes no false claim of a smaller picture here.
It invents a typed join with eight possible values, gives those values actual
composition rules, and determines which cuts can use it. The strand lower
bound also says exactly what this physical convention cannot compress.

![The discovered cuts and a native certificate of the rejected join](Q189R3-evidence/discovered-cuts.png)

The same source realizes the counting obstruction in §6.3. The equation
\(g^2=1_G\) has two transport solutions. Adding one free native frame gives
sixteen native assignments. Supplying a native point gives two native
assignments through \(H(u,o,u,o)\). Without a point or quotient-count
semantics, an unconditional closed raw count of two is impossible in this
unpointed order-eight native language. A conditional observation fixing a
retained frame can instead return two, as described in §6.3.

### 8.3 A continuation chosen by the independent designer

The designer chose the native fragment

\[
F(c,d,x,y)=
\exists a,b,u\
H(a,b,d,u)\land H(a,b,u,c)\land H(a,b,x,y),
\tag{17}
\]

and then the continuation

\[
C(c,d,x,z)=\exists y\
F(c,d,x,y)\land H(y,x,y,z).
\tag{18}
\]

These choices were not specified by the inventor.

The invented transport explains the fragment. Let \(g=\delta(a,b)\).
Then \(u=g(d)\), \(c=g^2(d)\), and \(y=g(x)\). The fragment chooses a square
root of \(\delta(c,d)\), applies that same root to \(x\), and retains eight
native representatives \((a,b)\) for each root. Because \(x,y\) determine
that root, the continuation replays it:

\[
H(y,x,y,z)\quad\Longleftrightarrow\quad z=g^2(x).
\]

The resulting exact readback is:

| Relation | Public tuples | Actual native assignments per public tuple |
|---|---:|---|
| \(F\) | 512 | 8 for every tuple |
| \(C\) | 128 | 64 tuples have weight 16; 64 have weight 48 |

Both expressions have 4,096 full native assignments. The two weights in
\(C\) come from the two roots of \(G_0\) and the six roots of \(G_6\), each
with eight native pair representatives.

For supplied \(d=x=\text{copper}\):

| Supplied \(c\) | Native output \(z\) | Native count |
|---|---|---:|
| copper | copper | 16 |
| walnut | walnut | 48 |
| candle | No lawful output | 0 |

The independent program checked direct native enumeration against composition
through \(F\)'s weighted public interface for every tuple. It also records
false combinations introduced by replacing the joint interface with its
separate pair projections. Thus this exercise tests both invention and a
consequential new use of the invented type.

## 9. Two further independent authors used only the public notation

### 9.1 The first author chose a conjugated action

Author A received only PUBLIC-KIT.md and the generated public kit, without the
source relation, discovery method, main engine or earlier examples.
It chose the three-input construction

\[
A(g,h,x,y)\quad\Longleftrightarrow\quad y=(ghg^{-1})(x).
\tag{19}
\]

It authored inversion, two multiplication cells and one action cell, with
fresh private identities for the intermediate values. The three free inputs
are \(g:G,h:G,x:X\).

Every one of the \(8^3=512\) input assignments has a unique completion.
The exported macro gives its four public arguments, the composite wiring law,
and 512 exact public tuples, each with private multiplicity one. Its former
private names and internal cell list are absent from the export.

The law is mechanically visible: starting with the frame of \(x\), follow
the bundle \(g^{-1}\), then \(h\), then \(g\). For the supplied observation
\(g=G_1,h=G_2,x=\text{copper}\), the lawful output is window. Reversing the
first multiplication produces pebble and fails that cell's endpoint check.
The checker's full markings identify the exact failing cell.

### 9.2 The second author chose a new context

Author B received only the public kit and A's export. It used A as one
conjugated-step part and then applied \(h^{-1}\) to A's result. Its public
boundary retains only \(x,y\), with law

\[
y=(h^{-1}ghg^{-1})(x).
\tag{20}
\]

B independently computed the exact weighted interface:

| Transport applied to \(x\) | Choices of \((g,h)\) | Public weight |
|---|---:|---:|
| \(G_0\) | 40 | 40 |
| \(G_6\) | 24 | 24 |

Thus there are sixteen native boundary pairs, eight of each weight, and
512 full assignments in total. In particular:

\[
(\text{copper},\text{copper})\mapsto40,\qquad
(\text{copper},\text{walnut})\mapsto24,
\]
while (copper,candle) has weight zero.

The number forty also has a direct group explanation: the two central choices
of \(g\) each commute with all eight \(h\), while the other six choices each
commute with four. Hence \(2\cdot8+6\cdot4=40\); the other twenty-four pairs
have commutator \(G_6\).

B obtained these results solely from A's public formula and weighted rows.
The integration audit subsequently expanded A's private certificate, assigned
fresh identities to its instance, and compiled the entire construction back
to original native \(H\)-constraints. The actual \(X\)-identity \(x\) supplies
the frame in (14), so this audit has normalization one. Its full native
assignments and boundary counts agree with B's export.

The two author checkers use independent finite calculations. They do not
import the main engine. Their interchange files and rendered strand semantics
describe the same typed equations; this is a formal agent/process authoring
exercise, not a claim that a person learned the notation faster.

![Author A's transport assembly reused in Author B's continuation](Q189R3-evidence/author-composition.png)

## 10. Changes of presentation, premise and future use

### 10.1 Presentation changes

Reversing the raw row order leaves the discovered structure unchanged.
Renaming the values, reordering the alphabet and permuting/renaming the four
roles transports the family of cuts and the group up to explicit isomorphism.
The executable checks the transported cut results and produces a full
multiplication-preserving bijection between the derived groups.

The default first orientation, first minimum action and first display-chart
value are presentation selections. They are not claimed uniquely invariant.
The complete sets of alternatives are reported.

### 10.2 A changed native law

Change the allowed native relation on the same eight value names to the heap
of the elementary abelian group \(C_2^3\). This is a genuine change of the native
law, not a renaming of \(Q_8\).

The procedure now gives:

| Property | Independent \(Q_8\) source | Changed \(C_2^3\) source |
|---|---:|---:|
| Allowed native rows | 512 | 512 |
| Proper projections full | 15 | 15 |
| Compatible orientations | 8 | 24 |
| Cuts satisfying (4) | 2 | 3 |
| Minimum faithful strands | 8 | 6 |
| Minimum transitive strands | 8 | 8 |

The six-strand actions can have several orbits; the exact search returns
56 labeled minimum subgroup families. This is why the discovery procedure
must allow more than one orbit.

The independently selected continuation (18) changes materially too.
Every transport now squares to identity, so \(c=d\) and \(z=x\).
There are 64 public tuples, each of native weight 64, still totaling
4,096 full assignments. The new native law changes both the drawing options
and the quantitative interface.

### 10.3 Future-use changes

Three concrete changes of intended use have different consequences:

1. Requiring two independently computed signatures at the crossed cut forces
   refusal for the noncommutative source. Keep the whole rule at that cut or
   use one of the two certified cuts.
2. Requesting the old representative anchors changes the interface from a
   joint relation/count to an anchor plus the decoders in (16).
3. Requiring raw native counts for a transport-only assembly keeps/counts a
   native frame. Accepting quotient counts removes it. Supplying a native
   point enables the bijective pointed language instead.

These changes identify the missing premise or information and supply the
corresponding completed language. They do not leave an unspecified design
choice to a future author.

## 11. Baselines, discovery cost and limits

### 11.1 The required comparisons

| Design under the same native information | Public capability and actual cost |
|---|---|
| Whole-\(H\) stamp | Correct and complete for \(\mathcal N_R\) when equipped with the native table/evaluator. One marked native law can be checked by indexed completion or table lookup. It supplies no independently attachable transport unless that extra interpretation is derived. |
| Best proper-native-field projection language | Every available proper projection is full. Their agreement admits all \(q^4\) tuples and cannot distinguish any forbidden complete tuple. Adding more of the same projections cannot repair it. |
| Full signature/profile table at a chosen cut | Gives an extensional finite decomposition when charged honestly. At the independent source's failed cut there are 32 profiles, and they do not give the two-deterministic-signature contract (4). Merely publishing their identifiers does not certify algebraic reuse. |
| Prepared torsor/group construction | A designer who already recognizes the heap can use exactly the same transport group, chart, compiler and permutation display. Once supplied, this is as strong as the construction here. Its recognition, dictionaries and operation data must be charged under the same tariff. |
| Derived typed transport language | Finds two eight-value joins, public composition and inverse, an exact eight-strand action, a native compiler and the required count/probe policies. Local marked operations are performed by finite wiring; general relational solving and large macro interfaces remain charged. |

There is no asserted advantage over the strongest prepared construction.
The result is a reproducible route from the native law to that construction,
with its correctness and resource boundaries established.

The linked [auxiliary-witness study](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/docs/domain-problems/discovering-auxiliary-objects.md)
searches within specified reader families and correctly separates a forced
mark from a physical or causal entity. Here the general resources are also
declared, but the intermediate values, equality, action, composition, usable
cuts and strand interpretation are derived outputs. Their native meaning is
the function/quotient construction in §§3–4, not a visual nickname.

### 11.2 What is stored, found and checked

For \(q=8\), the raw allowed table has 512 four-coordinate rows, or 2,048 value
entries. An indexed completion table has 512 output entries. A prepared binary
group multiplication table has 64 output entries. A full eight-strand image
list has 64 endpoint indices, with eight native-label/frame correspondences.
The selected two generator bundles and their signed words provide another
membership guide. These structural counts omit encoding widths, labels,
layout and interpreter implementation; they are not complete bit costs or
measurements of human attention.

In the completed author exercises, A uses four non-free public cells and its
native compilation has four original-rule instances on seven native
identities. B attaches A's macro, an inverse and an action; expansion gives
six original-rule instances on nine native identities. A's explicit weighted
export stores 512 public tuples; B's stores sixteen. The integration record
reports these actual construction and storage counts.

The native input still has to be read and verified. Direct recognition uses
at most 24 orientations and \(O(q^5)\) checks of (2). Computing all native
section functions and their products takes polynomial work in \(q\), with
explicit \(q\)-entry permutations. The reference cut search is also finite
and can take \(O(q^5)\) elementary table/set work. These are development costs,
not repeated costs for each later marked local operation.

The subgroup enumeration, search for all optimal actions, and shortest-word
membership guides can be exponential in the group size or output size. The
program records the searched data. No polynomial-time claim is made for
minimum notation design.

After preparation, composition of two marked \(k\)-strand transports requires
following \(k\) paths through two segments; a word of \(L\) segments takes
\(O(kL)\) such path steps. A native \(H\)-check uses the three segments in (12).
A printed binary operation table may require fewer indexed lookups, while
wiring exposes the actual path composition. The supplied information does
not select a universal winner between those authoring styles.

### 11.3 Completed parts do not receive free validators

A's macro comes with the actual three-segment law (19). B can check an input
and output by the same strand rule without A's old private names. A's
512-row public table is a redundant exact audit/exchange form, not an
unexplained primitive whose entire cost is omitted.

The independent square-root fragment is relational and has a large exact
weighted interface. Its explanation uses the derived square equation;
enumerating its roots and storing its output weights are charged operations.
General promoted relations can be just as expensive as their boundary
semantics requires. The method permits keeping the original transparent
assembly instead of claiming every promotion is smaller.

The engine's supplied-macro evaluator and its certificate checker have
different roles. Evaluating arbitrary JSON tables does not prove they belong
to \(\mathcal N_R\). Native admissibility requires the finite construction
certificate, whose relation and counts the compiler checks.

## 12. Reproduction and completion of the requested obligations

All mathematical programs use Python's standard library. Inkscape is needed
only to regenerate PNG previews from the supplied exact SVG figures.
From the extracted Q189R3-evidence directory:

~~~sh
python3 heap_discovery.py selftest
python3 faithful_action.py selftest --out-dir reproduced-action-controls
python3 independent_designer.py
python3 author_a_check.py
python3 author_b_check.py
python3 integration_check.py
python3 diagnostics_check.py
~~~

Direct discovery from the raw source is:

~~~sh
python3 heap_discovery.py discover holdout-source.json --out-dir recovered
python3 heap_discovery.py assemble recovered/public-kit.json author-a.json --out-dir recovered-author-a
~~~

The recorded engine checks include nineteen native compiler controls across
cyclic and noncommutative fixtures, aliasing and type/resource refusals,
source reconstruction, exact macro expansion, representative multiplicities,
and the common-frame compilation. Additional recognizer checks verify every
failure-witness category, exact native-stamp retention after a failed
recognition, and count-preserving promotion and reuse of that fallback.
The independent designer separately
verifies every discovered native relation and its chosen continuation.
The author checkers reproduce all 512 input valuations and their actual
weighted outputs. The diagnostics check presentation transport, the changed
abelian premise, the native-point premise, equal-count correlation losses,
8,192 exact anchor decoders, and the unsealed generator.

These are finite implementation checks. Equations (7)–(10), (13)–(14), and
the weighted substitution proof establish the statements for arbitrary finite
assemblies in the stated class.

| Requested obligation | Concrete resolution |
|---|---|
| Invent a new intermediate kind without useful proper projections | Distinct native section permutations \(G\), derived equality and group operations |
| Discover its cut and meaning | Exhaustive pair-cut test; left/right transports; explicit failed crossed-cut rectangle |
| Give graphical rules that do the mathematical work | Derived faithful strand action, exact composition/inversion, typed native frames and membership certificates |
| Distinguish private helpers from reusable public parts | Unique private refinement (8), then native definitions for every public primitive |
| Prove the arbitrary-reuse range | Two-way native compilation and exact range equation (10), with constants restricted |
| Preserve intended identities and counts | One representative per identity, explicit quotient factor, bijective existing-frame compilation, typed count contracts |
| Exhibit different correlations or continuations | Diagonal versus inverse graph; equal-weight extensions (15); square-root continuation (18) |
| Make a richer interface buy something | One retained anchor plus actual decoders answers old native queries; a supplied point enables the pointed/count-preserving language |
| Independent invention and authorship | Fresh 512-row source; independently written designer; A's conjugated action and B's new commutator context |
| Recover actual native results and check lawfulness | Native output labels and exact 16/48 and 40/24 counts; lawful/unlawful endpoint checks; native certificate audit |
| Test premise and presentation changes | Explicit relabeling isomorphism, abelian law change, point-resource change and future-use changes |
| Compare the required baselines honestly | Projection impossibility, charged whole stamp and profile tables, equal standing for a prepared torsor construction, explicit search/check costs |

The method is complete for its stated finite-heap discovery class and for
the specified interface promises. It neither assumes a helpful proper
projection factor nor claims a nontrivial decomposition for every subject.
