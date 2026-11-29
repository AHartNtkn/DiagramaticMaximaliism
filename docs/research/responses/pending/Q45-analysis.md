# Q45 — checked results and the unresolved general problem

**Q45-request-01 remains open.** Section 3 constructs a common basis for unary ambient structures. Theorem 7.3 decides monadic stability of each input structure and constructs the full basis whenever one passes. Section 9 gives a point-stabilizer certificate, decides whether either reader has finitely many images under common symmetries, and exhibits an empty-basis instance with unbounded reader path lengths. Section 10 characterizes basis existence for linear changes of signs and gives a terminating construction over relational free amalgamation bases of arbitrary finite arity. Section 11 reduces the full problem to strongly amalgamating ambient structures with any fixed degree of transitivity and neither reader group open in the common group. Theorem 11.4 also reduces the entire problem to a fixed common Rado graph with one unary predicate in each view, up to first-order interdefinition. A decision procedure or a promise-preserving impossibility theorem for the unrestricted correlations of these predicates is still needed.

Throughout, definability means parameter-free first-order definability on the original, aligned domain $X$. Equality is available. A basis need not give a homogeneous structure. No new elements, parameters, quotient domain, or order on $X$ are introduced into the output.

## 1. The effective information available at every fixed arity

Write $L$ for the finite signature of $M$, and $\mathcal F$ for its supplied finite set of forbidden induced structures. Let $D_n$ be the finite set of realized complete atomic $L$-diagrams on an ordered $n$-tuple, including all equality and inequality assertions.

One computes $D_n$ by enumerating finite $L$-structures of size at most $n$, rejecting every structure admitting an induced embedding of a member of $\mathcal F$, and enumerating surjections from the tuple positions onto the remaining structures. The age promise makes the resulting diagrams precisely the realized ones. Repeated diagrams are discarded.

For $\tau\in D_n$, evaluate every instance of every displayed primitive of $A$, with arguments drawn from the $n$ positions, allowing repetition. This gives the complete atomic $A$-diagram $a_n(\tau)$. Define $b_n(\tau)$ in the same way.

Form the finite graph with vertex set $D_n$ and an edge between $\tau,\sigma$ whenever

\[
a_n(\tau)=a_n(\sigma)
\quad\text{or}\quad
b_n(\tau)=b_n(\sigma).
\]

Let $\mathcal O_n$ denote its connected components, interpreted as subsets of $X^n$.

### Proposition 1.1 — exact fixed-arity computation

The common $n$-ary definable relations are exactly the unions of members of $\mathcal O_n$. Each member has effectively computable quantifier-free definitions in both readers.

**Proof.** Two tuples with the same atomic $A$-diagram induce a finite partial isomorphism of $A$, which extends to an automorphism by the promised homogeneity of $A$. Thus a relation definable in $A$ must take the same value on those tuples. The corresponding statement holds for $B$. A common relation is therefore constant on every connected component.

Conversely, a component is a union of entire fibers of $a_n$, and separately a union of entire fibers of $b_n$. The disjunction of the complete reader diagrams of those fibers is a quantifier-free definition in that reader. There are finitely many fibers, so this is a finite formula. Unions of components are handled by an additional finite disjunction. ∎

Here a complete reader diagram specifies the truth value of every reader atom on the tuple positions, including equality. It is not merely a list of positive facts.

### Effective evaluation of formulas in $M$

The same finite diagrams give an explicit decision procedure for formula equivalence in $M$. Evaluate atomic formulas and Boolean connectives on diagrams. For existential quantification, use

\[
\tau\models\exists y\,\varphi(\bar x,y)
\quad\Longleftrightarrow\quad
\text{some }\sigma\in D_{n+1}
\text{ restricts to }\tau
\text{ and satisfies }\varphi.
\]

Every admissible extension diagram is realized over every tuple with diagram $\tau$: realize the extension somewhere in $M$, and use homogeneity to move its initial tuple to the given tuple. This proves the displayed equivalence. Universal quantifiers are handled by negation. A recursion on the finite syntax tree terminates.

Consequently, a query supplied in either reader can be translated into the signature of $M$, evaluated on $D_n$, and tested for commonness by checking constancy on the computed components. This decides commonness for each supplied query; it does not decide whether all common queries have a finite basis.

## 2. The precise finite-basis criterion

Set

\[
G_A=\operatorname{Aut}(A),\qquad
G_B=\operatorname{Aut}(B),\qquad
H=\overline{\langle G_A,G_B\rangle}.
\]

The closure is in the pointwise convergence topology on permutations of $X$. A permutation in this closure agrees on every specified finite tuple with some finite product of elements of $G_A\cup G_B$. Thus closure does not change tuple orbits. The path-lifting argument in Proposition 1.1 shows that $\mathcal O_n$ is exactly the set of $H$-orbits on $X^n$.

The group $\operatorname{Aut}(M)$ is a subgroup of $H$. It has finitely many tuple orbits at each arity because atomic diagrams determine its orbits. Hence $H$ is oligomorphic too. For countable structures with oligomorphic automorphism groups, invariant finitary relations are exactly the parameter-free first-order definable relations; see [1, Theorem 3.1.1 and Corollary 3.1.7].

For $k\ge1$, define the finite-signature structure

\[
C_k=(X;O\mid O\in\mathcal O_n,\ 1\le n\le k),
\qquad H_k=\operatorname{Aut}(C_k).
\]

### Theorem 2.1 — stabilization is equivalent to a finite basis

\[
H\le H_{k+1}\le H_k,
\qquad
\bigcap_{k\ge1}H_k=H,
\]

and

\[
\boxed{\text{A finite first-order basis exists}
\quad\Longleftrightarrow\quad
\exists k\ H_k=H.}
\]

**Proof.** Each relation named in $C_k$ is $H$-invariant, giving the inclusions. If a permutation preserves every $H$-orbit, then on each finite tuple it agrees with an element of $H$; it belongs to the closure of $H$, which equals $H$. This proves the intersection identity.

Suppose $R_1,\ldots,R_s$ is a finite basis, and let $k\ge1$ bound their arities. Each $R_i$ is a union of $H$-orbits of its arity, so it is quantifier-free definable in $C_k$. Hence

\[
H_k\le\operatorname{Aut}(X;R_1,\ldots,R_s)=H.
\]

The equality on the right follows because the basis defines every common orbit and every basis relation is common. Together with $H\le H_k$, this proves $H_k=H$.

Conversely, if $H_k=H$, the oligomorphic invariant-definability theorem implies that every $H$-invariant relation is first-order definable in $C_k$. Its finitely many primitives are therefore a basis. ∎

Two distinctions are necessary:

1. An equality $H_k=H_{k+1}$ does not imply eventual stabilization. Section 4 gives arbitrarily long plateaus followed by a strict decrease.
2. $H_k=H$ does not require that all common relations be quantifier-free definable in $C_k$. Section 5 gives an instance with a finite first-order basis and no finite homogeneous presentation at all.

### Translation once a correct basis is available

Given a finite basis with definitions in the two readers, substitute those definitions into each enumerated formula in the basis signature. Test equivalence in $M$ with the supplied shared query. Enumeration by formula length eventually reaches a definition, and the equivalence procedure identifies it. The output is an ordinary finite formula on the original marks.

An empty basis is permitted: equality, Boolean connectives, and quantification remain available. Nullary queries are just truth or falsity in the fixed structure and cause no extra requirement.

## 3. An unconditional effective solution for every unary ambient structure

### Theorem 3.1 — computable bound for unary $M$

Suppose every symbol in $L$ is unary. Let $t$ be the number of realized unary atomic types of $M$. For every promised pair $A,B$, a finite basis exists, and all common orbit predicates through arity

\[
\boxed{\max(2,t-1)}
\]

form such a basis. Therefore Q45 has a terminating constructive solution on this subclass.

The displayed signatures of $A,B$ may have higher arity. Their assumed homogeneity is used to compute the common orbits as in Section 1.

**Proof.** Let $H$ be as above. Define a binary relation on $X$ by

\[
x\sim y
\quad\Longleftrightarrow\quad
x=y\ \text{or the transposition }(x\ y)\text{ belongs to }H.
\]

This is an equivalence relation. The only nontrivial point is transitivity: for distinct $x,y,z$, if $(x\ y),(y\ z)\in H$, then

\[
(x\ y)(y\ z)(x\ y)=(x\ z)\in H.
\]

It is $H$-invariant because conjugating $(x\ y)$ by $h\in H$ gives $(h(x)\ h(y))$.

Each realized unary type defines a set on which $\operatorname{Aut}(M)$ permits every permutation. All its transpositions belong to $H$, so that set lies in a single $\sim$-class. There are therefore $s\le t$ equivalence classes, say $D_1,\ldots,D_s$.

Every transposition of two elements of one $D_i$ belongs to $H$. Finite products give every permutation with finite support in that class. Such permutations approximate every permutation of the class on every finite subset. Because $H$ is closed, it follows that

\[
K=\prod_{i=1}^{s}\operatorname{Sym}(D_i)\le H.
\]

If $s=1$, the inclusion $K\le H$ already gives $H=\operatorname{Sym}(X)$, so the empty basis suffices. Suppose now $s\ge2$. Choose $d_i\in D_i$ for $1\le i<s$, and let $O=H(d_1,\ldots,d_{s-1})\subseteq X^{s-1}$. This choice is used only in the proof; it introduces no parameter into the relation, which is an entire $H$-orbit.

I claim

\[
H=\operatorname{Aut}(X;\sim,O).
\]

One inclusion is immediate from invariance. For the other, let $g$ preserve $\sim$ and $O$. Since $g(d_1,\ldots,d_{s-1})\in O$, some $h\in H$ agrees with $g$ on these $s-1$ points. Both permutations preserve $\sim$, so they induce the same permutation on $s-1$ of its classes. They must also send the single remaining class to the same class. Hence $h^{-1}g\in K\le H$, and $g\in H$.

Both $\sim$ and $O$ are common relations, of arities $2$ and $s-1\le t-1$. They are unions of the common orbit relations named by $C_{\max(2,t-1)}$. That structure consequently has automorphism group exactly $H$, and Theorem 2.1 applies. ∎

### Actual algorithm

1. Enumerate the allowed one-element $L$-structures to obtain $t$.
2. Compute all common orbit predicates through arity $\max(2,t-1)$.
3. Return their reader definitions from Proposition 1.1.
4. Use the terminating translation procedure from Section 2 for subsequent shared queries.

This algorithm never needs to determine the transposition relation $\sim$ or to choose the proof tuple $d_1,\ldots,d_{s-1}$.

### The control in the request

For the four infinite $P,Q$-types, the exact common basis can be reduced to

\[
E(x,y)\equiv(P(x)\leftrightarrow P(y)).
\]

This is its definition in $A$, and $E$ is already a primitive in $B$. The group of $A$ permits every permutation within each $P$-class. The group of $B$ supplies a permutation exchanging those two classes, since both have infinitely many $Q$-points and infinitely many non-$Q$-points. Together they give every permutation preserving the unnamed two-class equivalence relation $E$.

Every finite partial isomorphism of $(X;E)$ extends: extend the induced partial permutation of its two classes, then extend the finite bijections within the infinite classes. Thus each shared query can be translated directly into a disjunction of equality-and-$E$ diagrams. There is no nonconstant common unary predicate, since this group is transitive.

## 4. Binary readers can require arbitrarily high primitive arity

The following family satisfies every input promise, has no finite singleton exception to its domain, and gives an exact lower bound.

### Theorem 4.1

For every odd $m\ge5$, there is an instance with unary $M$, forbidden structures of size one, and readers of maximum arity two, whose least possible maximum basis arity is exactly $m-1$.

**Construction of $M$.** Let

\[
X=\{0,\ldots,m-1\}\times\mathbb N,
\qquad P_i=\{i\}\times\mathbb N.
\]

The relation symbols of $M$ are $P_0,\ldots,P_{m-1}$. Its age consists of all finite sets partitioned by these predicates. A finite forbidden list is obtained by forbidding each one-element unary structure whose point satisfies either none or more than one of the $P_i$. Homogeneity follows by extending partial bijections independently within the infinite $P_i$.

Write $c(x)=i$ when $x\in P_i$. This is notation in the proof, not a function symbol available to either reader.

**Reader $A$.** For $j=0,\ldots,m-1$, display

\[
S_j(x,y)\ \Longleftrightarrow
c(y)-c(x)\equiv j\pmod m.
\]

In the supplied syntax this is the quantifier-free formula

\[
\bigvee_{i=0}^{m-1}\bigl(P_i(x)\wedge P_{i+j\bmod m}(y)\bigr).
\]

In particular $S_0$ is the equivalence relation $E$ of belonging to the same $P_i$. Preserving all the $S_j$ permits precisely cyclic shifts of the $m$ classes, together with arbitrary bijections within them. A nonempty finite partial isomorphism chooses one shift through the image of any one point; the binary relations force the same shift for every other point. It therefore extends. Hence $A$ is homogeneous.

**Reader $B$.** Display $E$, the unary predicate $P_0\vee P_1\vee P_2$, the individual predicates $P_i$ for $3\le i<m$, and the binary relation

\[
T(x,y)\ \Longleftrightarrow
(P_0(x)\wedge P_1(y))\vee
(P_1(x)\wedge P_2(y))\vee
(P_2(x)\wedge P_0(y)).
\]

Its class permutations are precisely the powers of the 3-cycle $(0\ 1\ 2)$, fixing the other classes. A finite partial isomorphism must preserve the named fixed classes. On the three remaining classes, its restriction is a partial rotation: a choice on one class fixes the rotation, and $E,T$ force every further choice to agree. Bijections within the classes extend independently. Thus $B$ is homogeneous as well.

**Generated group.** Let $K=\prod_i\operatorname{Sym}(P_i)$. The quotient actions of the two reader groups are generated by

\[
c=(0\ 1\ \cdots\ m-1),\qquad d=(0\ 1\ 2).
\]

Both are even because $m$ is odd. Conjugating $d$ by powers of $c$ gives every adjacent 3-cycle $(i\ i+1\ i+2)$. These generate $\operatorname{Alt}(m)$: induct on the number of letters; conjugation by the alternating group on the previous letters supplies the 3-cycles involving the new letter, starting with the directly checked cases on three and four letters. Every even permutation is a product of 3-cycles.

Consequently

\[
H=K\rtimes\operatorname{Alt}(m).
\]

The group on the right is closed: it is the preimage of a subgroup of the finite quotient permuting the $E$-classes. In fact the algebraically generated group already equals it.

**Lower bound.** Let $W=K\rtimes\operatorname{Sym}(m)$. A tuple of length at most $m-2$ uses at most $m-2$ classes. Any odd class permutation can be corrected to an even one by composing with a transposition of two unused source classes; this leaves its action on the tuple unchanged. Therefore $H$ and $W$ have the same tuple orbits through arity $m-2$.

Every common relation of one of these arities is preserved by $W$. Every first-order formula using any collection of these relations is preserved by $W$ too. Such formulas cannot define a relation that distinguishes an even class permutation from an odd one. Thus no basis with maximum arity at most $m-2$ can suffice, regardless of quantifier depth or formula length.

**Matching upper bound.** Define $R\subseteq X^{m-1}$ by requiring that the arguments lie in distinct classes and that the list of their class indices, followed by the unique omitted index, is an even permutation of $(0,\ldots,m-1)$. This is an $H$-orbit. A permutation preserving $E$ and $R$ induces an even permutation of the classes, so

\[
\operatorname{Aut}(X;E,R)=H.
\]

Both relations are common; the component algorithm computes their definitions in either reader. Theorem 2.1 gives a basis with maximum arity $m-1$. Together with the lower bound, this proves the exact value. The bound in Theorem 3.1 is therefore attained when $t=m$ is odd and at least five. ∎

In this family,

\[
H_2=H_3=\cdots=H_{m-2}=W,
\qquad H_{m-1}=H\ne W.
\]

For completeness, $E$ is a union of binary $H$-orbits, so $H_2\le\operatorname{Aut}(X;E)=W$. Agreement of the low-arity orbits gives $W\le H_k$ for $2\le k\le m-2$, proving the displayed plateau. Thus neither maximum input arity, maximum forbidden size, nor a fixed number of successive equalities supplies a stopping criterion. The example does **not** exclude a bound computable from the entire input: Theorem 3.1 supplies one for this very family.

### A lower bound in the size of the supplied input

**Corollary 4.2.** Positive instances of Q45 can require a maximum primitive arity larger than any polynomial in the length of the complete input. This already holds for unary ambient signatures, a single forbidden one-point structure, and binary readers. In the ordinary formula syntax requested for the output, the same lower bound applies to the total length of the returned primitive definitions.

**Proof.** For $d\ge3$ set $m=2^d-1$. Present the $m$ infinite classes of Theorem 4.1 by $d$ unary bit predicates, forbidding just a point with all bits 1. The class index $c(x)$ is its binary value in $\{0,\ldots,m-1\}$. We give polynomial-size quantifier-free definitions for readers with exactly the partial isomorphisms of Section 4.

Reader $A$ displays the $d$ bits of $c(y)-c(x)\bmod m$ as binary predicates. Write $x_i,y_i$ for the $i$th bits, with bit 0 least significant. Let $b_i$ say that the low $i$ bits of $y$ have smaller unsigned value than those of $x$. A disjunction over $j<i$ says that $x_j=1,y_j=0$ and all positions strictly between $j$ and $i$ agree. This defines $b_i$ with $O(d^2)$ bit occurrences, including false for $b_0$. Set $u_i=y_i\mathbin\oplus x_i\mathbin\oplus b_i$. These are the bits of the difference modulo $2^d$. If $b_d$ holds, one must subtract 1 from this value to obtain the residue modulo $m$. Thus the reader displays the formulas
$$
 u_i\mathbin\oplus\left(b_d\land\bigwedge_{j<i}\neg u_j\right),\qquad 0\le i<d.
$$
Here each occurrence of exclusive-or has bounded fan-in and the nesting depth of exclusive-ors is bounded independently of $d$. Expanding all abbreviations and Boolean connectives gives $O(d^4)$ bit occurrences across the list. The $m$ individual gap relations of Theorem 4.1 and this binary representation determine each other quantifier-free.

Reader $B$ displays equality of bit vectors, the unary predicate for membership in $\{0,1,2\}$, the directed 3-cycle on those classes, and the $d$ bits masked to be false on those three classes. Equality with any of the three designated bit patterns takes $O(d)$ symbols apart from the lengths of bit names. On the other classes the masked bits recover their individual labels. This reader too is quantifier-free interdefinable with the corresponding reader in Theorem 4.1, so both homogeneity promises hold. Including the forbidden diagram, the complete input has length $O(d^4\log d)$ with binary identifiers.

Theorem 4.1 gives least maximum primitive arity $m-1=2^d-2$. Also, if every returned definition in one reader used fewer than $m-1$ distinct free variables, each primitive would depend on a projection onto fewer than $m-1$ coordinates. Its relation on those coordinates would still be common, by existentially quantifying the unused coordinates in the other reader on this nonempty domain. Every such relation is preserved by all permutations of the classes, contradicting the orientation. At least one explicit definition therefore needs $m-1$ distinct free variable occurrences. This proves the claimed output-length bound even when the integer giving a primitive's nominal arity can be written succinctly. ∎

## 5. A finite first-order basis need not admit finite homogeneity

### Theorem 5.1

There is a promised instance whose common language has a basis with one binary and one ternary relation, but is not interdefinable with any homogeneous structure in a finite relational signature.

**Ambient structure and readers.** Let $M=(X;U,E,N)$ be the countable homogeneous limit of all finite structures in which $U$ is unary, $E,N$ are symmetric irreflexive binary relations, and $N\subseteq E$. Think of $N$ as assigning sign 1 to an edge, with sign 0 assigned to the other edges.

This is an admissible finite presentation: all violations of symmetry, irreflexivity, or $N\subseteq E$ have witnesses of size at most two. The class freely amalgamates by putting no edges between the two new parts of an amalgam. Its limit permits a new vertex with any specified unary bit and any specified absent/positive/negative edge to each member of a finite set.

Let

\[
A=(X;E,N),\qquad B=(X;E,N'),
\]

where

\[
N'(x,y)\ \Longleftrightarrow
E(x,y)\wedge\bigl(N(x,y)\oplus U(x)\oplus U(y)\bigr).
\]

Here $\oplus$ denotes exclusive-or, expressible with Boolean connectives. Forgetting $U$ gives the generic signed graph, so $A$ is homogeneous. Changing $N$ to $N'$, while retaining $U,E$, is an involution on the finite structures that commutes with induced embeddings. The transformed limit has the same extension property, and $B$ is also the generic signed graph. Both readers have binary signatures.

**Exact common orbits.** On a tuple of distinct vertices, record its finite graph $F$, its edge signs $s:E(F)\to\mathbb F_2$, and its vertex bits $u:V(F)\to\mathbb F_2$. An $A$-step can change $u$ arbitrarily while leaving $F,s$ fixed. A $B$-step leaves $F$ and $s(xy)+u(x)+u(y)$ fixed.

Given any vertex assignment $w$, first use an $A$-step to set the bits to $w$, and then a $B$-step to set them to zero. This changes the signs to

\[
s+\delta w,\qquad (\delta w)(xy)=w(x)+w(y).
\]

An $A$-step can then set any desired final unary bits. Conversely, every step changes signs by such a vertex difference. Therefore two sign assignments on the same labelled finite graph give the same common orbit exactly when their difference is $\delta w$ for some $w$.

Equivalently, their sign sums agree on every cycle. Necessity follows because each vertex of a cycle contributes twice. For sufficiency, choose a spanning forest, choose a root in each tree, and assign a vertex bit by summing the sign differences along the path from its root. This gives the required difference on each forest edge. Each remaining edge completes a cycle with its forest path, and the zero cycle sum gives the required difference on that edge too.

**Finite basis.** In addition to $E$, use the ternary relation

\[
\begin{aligned}
T(x,y,z)\ \Longleftrightarrow\;&x,y,z\text{ are pairwise distinct},\\
&E(x,y)\wedge E(y,z)\wedge E(z,x),\\
&N(x,y)\oplus N(y,z)\oplus N(z,x)=1.
\end{aligned}
\]

Replacing $N$ by $N'$ gives the same relation, since each unary bit is added twice. These are the required definitions in the two readers.

There is a direct translation of every common orbit using only one additional quantified vertex. Fix a labelled finite signed graph $F,s_0$ on $1,\ldots,n$. Let $\operatorname{Edge}_F(\bar x)$ assert pairwise distinctness and the complete edge/nonedge diagram of $F$. Its common orbit is defined by

\[
\operatorname{Edge}_F(\bar x)\ \wedge
\exists z\left[
\bigwedge_i(z\ne x_i\wedge E(z,x_i))\ \wedge
\bigwedge_{\{i,j\}\in E(F)}
T(z,x_i,x_j)^{s_0(ij)}
\right],
\]

where $\theta^1=\theta$ and $\theta^0=\neg\theta$.

To verify the formula, let $s$ be the actual signs on the tuple and let $w(i)=N(z,x_i)$. The triangle predicate has value

\[
T(z,x_i,x_j)=s(ij)+w(i)+w(j).
\]

Thus a witness $z$ implies $s+s_0=\delta w$. Conversely, if such $w$ exists, the one-point extension property supplies a vertex $z$ adjacent to all the $x_i$ with precisely those spoke signs. The formula holds exactly on the required common orbit. Equality patterns for repeated tuple entries are added by first choosing one position from each equality class. Finite disjunctions give all common relations.

**Failure of every finite homogeneous presentation.** Suppose a finite common vocabulary of maximum arity $k$ defined the entire common language and made the resulting structure homogeneous. Choose $m>\max(k,3)$. Realize two induced chordless $m$-cycles, with signs agreeing except on one edge. Their cycle sign sums differ, so their ordered tuples lie in different common orbits.

Every proper induced subgraph of a chordless cycle is a forest. On a forest, any two sign assignments differ by a vertex assignment $\delta w$. Consequently corresponding subtuples of length at most $k$, including repeated coordinates, lie in the same common orbit. The vertex correspondence around the two cycles therefore preserves every primitive of the proposed finite vocabulary. It is an isomorphism between finite induced substructures.

Homogeneity would extend this correspondence to an automorphism. Since the proposed vocabulary defines the entire common language, that automorphism would have to preserve the cycle parity, a contradiction. ∎

This construction explains why a test requiring higher-arity components to be determined by lower-arity atomic diagrams would reject a valid first-order basis. The extra quantified vertex in the displayed translation supplies information unavailable on the original tuple alone.

## 6. What the finite presentation implies about computability

There is an arithmetical upper bound for the exact finite-basis problem. It is not a decision procedure without an oracle.

Let $I$ encode an input. For integers $k,n,s\ge1$, define $D(I,k,n,s)$ to mean that every common $n$-orbit has a definition in $C_k$ whose formula code is at most $s$. This predicate is computable: there are finitely many orbit predicates and finitely many candidate formula codes; substitute their known $M$-definitions and use the equivalence procedure from Section 1.

On promised inputs,

\[
\operatorname{Basis}(I)
\quad\Longleftrightarrow\quad
\exists k\,\forall n\,\exists s\,D(I,k,n,s).
\]

For fixed $k$, this is a $\Pi^0_2$ condition. Existence of a finite basis is therefore $\Sigma^0_3$ on the promised class. The third Turing jump can decide it; on a positive instance the second jump can find a suitable $k$ by testing successive $\Pi^0_2$ conditions. These are upper bounds, with no completeness or undecidability claim.

In particular, enumerating definitions provides a witness for each individual orbit once one is found. It does not give a finite witness that every arity will eventually succeed.

### How much information the finite forbidden list supplies

**Theorem 6.1.** Replace the supplied finite forbidden list by an algorithm deciding membership in the age, retaining the promise that a finite forbidden list exists. On this modified input there is no algorithm returning a basis on all positive instances. This holds for a single fixed ambient signature, two fixed binary reader definitions, strongly amalgamating ages, and instances that *all have* a finite basis. The obstruction persists if one also supplies an enumeration promised to print only finitely many forbidden structures. The enumeration here has no signal indicating its last output.

**The fixed readers.** Let $I$ be either $\{0,\ldots,n-1\}$ for $n\ge3$, or $\mathbb N$. The marks are $X=I\times I\times\mathbb N$. Display two equivalences $R,C$ for agreement of the row and column, respectively. Add four unary predicates $U_0,U_1,V_0,V_1$ naming rows 0 and 1 and columns 0 and 1. Write $E=R\cap C$. Each cell of the grid is an infinite $E$-class.

The age on finite marks requires the two equivalences, disjoint labels on each axis, and the condition that each individual label, when present, names exactly one represented class of its equivalence. For finite $n$, require at most $n-2$ unmarked classes on each axis. These conditions suffice: assign the represented classes to the permitted indices, then inject the marks in each cell into its infinite fiber. The equivalence and label conditions have witnesses on at most three points. Excess unmarked classes have a witness of size $n-1$. Thus a completed finite forbidden list is computable from a specified finite $n$, and also for the separately specified infinite grid. A partial isomorphism extends by permuting row and column indices while fixing the named indices, then extending the fiber bijections. Strong amalgamation follows by aligning row and column labels of both sides over the common part and keeping all additional marks distinct in each resulting cell; row or column indices may coincide across the sides.

Reader $A$ shows $R,C$. Reader $B$ shows the two equivalences transported by a swap of the cells $(0,0)$ and $(1,1)$, using the same third coordinate. The formulas are fixed for every $I$. For example put
$$
 U'_0=(U_0\land\neg V_0)\lor(U_1\land V_1),\qquad
 U'_1=(U_1\land\neg V_1)\lor(U_0\land V_0).
$$
Two marks have the same transported row if they both satisfy $U'_0$, both satisfy $U'_1$, or both are in unmarked rows and satisfy $R$ together. Exchange the roles of rows and columns for the other formula. These descriptions use no parameters. The row and column extension argument proves homogeneity of $A$, and the cell swap gives an isomorphism from $A$ to $B$.

**The common action.** Both reader groups contain all permutations acting separately inside cells. On the cell set $I^2$ their respective actions are $D=\operatorname{Sym}(I)\times\operatorname{Sym}(I)$ in its coordinate action and $fDf$, where $f=((0,0)\ (1,1))$. The graph joining cells different in both coordinates is connected: a third cell can avoid two prescribed rows and columns. The $D$-conjugates of $f$ are all the edge transpositions of this graph. For each such transposition $s=gfg^{-1}$, the generated group contains $fs=(fgf)g^{-1}$. Consequently it contains $s_1s_2$ for every two edge transpositions. Along finite paths the edge transpositions generate all transpositions. Hence every even permutation of finite support is in the generated group.

For finite even $n$, every row or column transposition acts as a product of $n$ transpositions of cells. Both reader actions are therefore even, and the generated cell group is exactly $\operatorname{Alt}(n^2)$. For finite odd $n$ a row transposition gives an odd permutation, so the action is $\operatorname{Sym}(n^2)$. For infinite $I$, finite even permutations can realize every prescribed finite partial bijection of cells: first extend it to a finite permutation and adjust parity on two unused cells if necessary. The full fiberwise group then adjusts any finite listing of actual marks inside its target cells. This proves the following exact outcomes.

| Grid | Full common basis and least maximum primitive arity |
|---|---|
| Finite even $n$ | $E$ and an orientation of $n^2-1$ distinct cells, of least maximum arity $n^2-1$ |
| Finite odd $n$, or infinite $I$ | $E$, of least maximum arity 2 |

For the even case the orientation and its lower bound are as in Section 4 with $m=n^2$: an odd permutation agrees with some even one on any listing missing two cells, and a listing omitting just one cell determines parity. This argument works for both parities of $m$. Section 1 provides definitions of the orientation in both readers. In the other cases every tuple orbit is determined by mark equality and $E$. Unary invariants are constant by transitivity, so cannot define $E$.

**The reduction.** Given a machine, choose the infinite grid if it never halts and the finite grid of side $n=2(t+3)$ if it first halts at step $t$. The following uniform age algorithm makes this choice without a halting oracle. On a structure of size $s$, first check the infinite-grid conditions. Simulate the machine for $s$ steps. If it halts, apply the finite side bound for its halting time. Otherwise accept every diagram passing the first check. Any later halting time would give $n-2>s$, so this answer is already correct. One can concurrently enumerate the fixed infinite-grid bounds and add the finite side bounds if the machine halts. This produces a finite enumeration in either case. The age algorithm also gives uniform evaluation of first-order formulas by the diagram method of Section 1.

Apply a hypothetical extractor to this presentation. For each output primitive, use its reader definition and the age algorithm to test whether it is constant on each realized equality-and-$E$ diagram of its arity. All tests pass in the infinite grid. In the finite even grid at least one must fail, since otherwise all primitives would be preserved by every permutation of the cells, including odd permutations. This decides halting. Even an extractor returning just a valid arity bound would suffice, by performing the same check on the common orbits through that bound. ∎

For the original Q45 input the finished list gives an upper bound on the size of a forbidden structure. Conversely, a decidable age and any such bound recover a finished presentation by listing all forbidden diagrams up to the bound. In the grid family Theorem 9.2 can then decide whether the row equivalence has finite index and compute the finite side length. Thus the reduction proves that age decidability, even together with semantic finite boundedness and effective reader homogeneity, cannot by itself support uniform synthesis. It leaves open whether the extra finite bound suffices for arbitrary Q45 inputs.

### The cost of recognizing an empty basis in unary readers

**Proposition 6.2.** With both readers in unary signatures, deciding whether the empty vocabulary is a basis is PSPACE-complete under polynomial-time many-one reductions, using ordinary explicit Boolean formulas and forbidden diagrams. Hardness already holds with an unrestricted unary ambient signature and an empty forbidden list. In the hard instances the alternative to an empty basis is a basis with just one unary predicate. Finite-basis existence itself is always positive on this subclass.

To see the group computed by the test, make a bipartite graph of the realized complete unary types in $A$ and in $B$. A mark gives an edge between its two types. The support in $X$ of each connected component is a union of entire classes of either reader. Moreover any two marks having the same unary type in one reader can be transposed in that reader. A path of edges gives a path of marks joined by these transpositions. Transpositions along the edges of a connected graph generate all its finitary permutations, by writing a transposition along a finite path. The closed join is therefore the product of the full symmetric groups of the component supports, each support fixed setwise. These supports as named unary predicates form a basis, and equality alone suffices exactly when the bipartite graph is connected.

For the space upper bound one can instead use the graph on ambient one-point diagrams, joining two with the same output bit string in either reader. Its components correspond to the same supports. There is just one possible diagonal bit per positive-arity ambient symbol at a singleton. Nullary values can be fixed from the realized singleton diagrams. A vertex thus takes polynomial space, and one can test validity and adjacency by checking the bounds and evaluating the displayed formulas. With $b$ encoding bits per vertex there are at most $2^b$ vertices. Reachability within $2^b$ edges is tested recursively by guessing a midpoint by deterministic enumeration and halving the distance bound on each recursive call. Depth $O(b)$ with polynomial storage per frame suffices. Enumerating the vertices and checking reachability from one realized vertex tests connectedness in polynomial space.

For hardness fix a deterministic polynomial-space decider and an input $w$. Construct a total successor function $f$ on strings of length $d=\operatorname{poly}(|w|)$, with two reserved fixed points $a,r$. Encode a machine configuration with a countdown large enough to exceed the number of configurations of the decider on $w$. A valid running configuration with positive countdown takes one deterministic step and decrements it. A halted accepting configuration goes to $a$, while a rejecting, malformed or expired running configuration goes to $r$. Let $z_0$ be the ordinary encoding of the initial configuration with full countdown, distinct from both reserved sinks. Then every string reaches exactly one sink and $z_0$ reaches $a$ exactly when $w$ is accepted. For clarity about succinctness, a tape of polynomial length with a finite symbol and head/state label at each position suffices. Validity checks the unique head by pairwise comparisons. Each updated cell is a fixed Boolean function of its neighboring cells, and each countdown bit uses a conjunction of lower-bit tests for the borrow. With the tag and halt checks expanded, **each output bit** of $f$ has a Boolean formula of polynomial length, and the entire list is produced in polynomial time. The countdown length can be chosen as the configuration encoding length plus one.

Use $d$ unrestricted ambient unary bits for a string $x$ and two more bits for a selector. All singleton patterns occur infinitely often in the homogeneous limit. Reader $A$ displays the bits of $x$. Reader $B$ displays the bits of the selected value
$$
 x,\qquad f(x),\qquad \text{or}\qquad
 \begin{cases} r&x=z_0,\\x&x\ne z_0.\end{cases}
$$
Reserve one selector value for each choice and use identity on the fourth. The bit formulas are quantifier-free and of polynomial total length. Both unary readers are homogeneous by extending bijections on their unary classes. Identity edges in the bipartite graph identify the left and right copies of each string for connectivity. The remaining edges give exactly the undirected successor graph and the extra edge $z_0r$. Before adding the edge there are precisely two components, the two sink basins. The extra edge joins them exactly when $w$ is accepted. Otherwise a predicate for either one of the two components gives a full basis and is nonconstant. This is a reduction from every polynomial-space decision problem with both input promises and the completed empty forbidden list. It concerns recognizing the sufficiency of equality, independently of whether an extractor chooses redundant predicates in its output. ∎

## 7. What a finite reduct classification would provide

Thomas's conjecture asserts that a countable homogeneous structure in a finite relational signature has only finitely many first-order reducts up to interdefinability, equivalently finitely many closed overgroups of its automorphism group [1, Conjecture 8.1; 3, Section 1.3]. The finite-signature assertion for individual reducts is explicitly distinguished from finite homogeneity in [2, introduction].

### Proposition 7.1 — conditional existence

If $M$, $A$, or $B$ has only finitely many reducts up to interdefinability, the requested finite common basis exists.

**Proof.** Every $H_k$ is a closed overgroup of each of the three automorphism groups. In a finite overgroup lattice, the descending sequence $H_1\ge H_2\ge\cdots$ eventually becomes constant. Its intersection is $H$, so some $H_k=H$. Apply Theorem 2.1. ∎

Consequently a genuine negative Q45 instance would refute Thomas's conjecture for each of $M,A,B$. This is a one-way implication. No reduction from arbitrary reducts to Q45's special join of two homogeneous readers has been established here.

For a fixed structure with finitely many reducts, there is even a single finite arity bound covering every such join: choose a finite basis for each of its finitely many reducts and take the largest arity. This is a nonuniform existence argument. It provides no procedure for recovering that bound from the forbidden-structure presentation.

### Proposition 7.2 — effective construction from a supplied complete catalog

Suppose one additionally has a finite, complete catalog of representatives of all reducts of $M$ up to aligned interdefinability, each given by finitely many $M$-formulas. Then the basis can be computed.

**Proof and algorithm.** Test every catalog primitive for commonness using Proposition 1.1, and retain all those that pass. The common structure naming every common orbit is itself a reduct of $M$. Some catalog representative is interdefinable with it, so all that representative's primitives pass and are retained. They already define every common relation. All the other retained primitives are common as well. The returned finite list is therefore exact. For each retained primitive, disjoin its accepted complete reader diagrams to give its definitions in both readers. Section 2 supplies query translations. ∎

The original input includes neither such a catalog nor a certified arity bound.

### A computable arity bound for monadically stable common structures

A theory is *monadically stable* if all its expansions by arbitrary unary predicates are stable. Consider the canonical structure naming the tuple orbits of the common group $H$. The following result gives a uniform construction if that structure is monadically stable. It also gives a way to establish the hypothesis directly from either input reader. Both conclusions use the classification of countable $\omega$-categorical monadically stable structures as hereditarily cellular structures. [Bodor, Theorem 3.6 and Section 5](https://arxiv.org/html/2011.08793#S3)

**Theorem 7.3.** From the original input one can compute an integer $b$ such that, **if the common structure is monadically stable**, every common tuple orbit is determined by equality and its subtuple orbits through arity $b$. Moreover, one can decide separately for $M,A,B$ whether each is monadically stable. A positive test for any one of the three suffices to return $C_b$ and quantifier-free translations of all shared queries.

Here are the needed features of the classification. For a closed oligomorphic group $G$, write $o_2(G)$ for the number of ordered pair orbits. Write $w(G)$ for the maximum, over points $x$ and $G_x$-invariant equivalences $E$ on the domain, of the number of $E$-classes belonging to finite orbits of $G_x$ on the quotient. This quantity decreases under passing to overgroups. A hereditarily cellular group has a finite rank. Rank zero means a finite domain. At positive rank its unique $\omega$-partition consists of a finite invariant set and, on the remaining points, nested invariant equivalences $\Delta\subseteq\nabla$. There are finitely many $\nabla$-classes, each split into infinitely many $\Delta$-blocks. On the blocks of each single $\nabla$-class the full symmetric group is induced by elements fixing its complement pointwise. The group on a block induced by elements fixing its complement pointwise is called its component. The rank is one plus the maximum component rank. [Bodor, Definitions 3.2 and 3.4, Propositions 3.7 and 3.8, and Lemma 5.2](https://arxiv.org/html/2011.08793#S3.SS1)

The rank is at most $o_2(G)$. Start with the whole domain as one block. At the next level split each infinite block according to the unique partition of its component, taking the $\Delta$-blocks and singletons on its finite exceptional set. Keep finite blocks intact. All resulting equivalences are $G$-invariant: transporting a block by an element of $G$ conjugates its component to the component of the image, and the partition is unique. Along a branch attaining the rank, each infinite block splits strictly. Each strict global refinement thus accounts for a different nonempty invariant set of ordered pairs.

For an action $G$, say that $r$ determines its orbits if equality and agreement on all corresponding subtuple orbits of length at most $r$ imply agreement on each full tuple orbit. Let $R(G)$ be the intersection of the kernels of all continuous actions of $G$ on finite sets. For cellular rank at most $n$ and width at most $m$, with $m\ge2$, we give simultaneous bounds $Q(n,m)$ for $[G:R(G)]$ and $U(n,m)$ for the arity determining the orbits of $R(G)$. Take
$$
 Q(0,m)=m!,\qquad U(0,m)=m,\qquad
 q=Q(n-1,m(m+1)),\quad u=U(n-1,m(m+1)),\qquad
 Q(n,m)=q,\quad U(n,m)=\max(2,qu)\quad(n>0).
$$
For rank zero the domain has at most $m$ points (use equality for $E$), and $R(G)$ is trivial. The bounds are increasing in $m$ and nondecreasing in $n$.

For the induction use Bodor's normal form. There is a finite exceptional set $Y_0$ and there are components $N_i$ on representative blocks $Y_i$, $1\le i\le k$. Put $N=\operatorname{id}(Y_0)\times\prod_i N_i$. The normal form supplies groups $N\trianglelefteq H^*$ and $N\le J\le H^*$ on the disjoint union of the $Y_i$, including $Y_0$. The auxiliary group $H^*$ has rank at most $n-1$, width at most $m(m+1)$, and $N$ is closed of finite index in it. The group on the original domain has a closed normal subgroup
$$ P=\operatorname{id}(Y_0)\times\prod_{i=1}^k (N_i\wr\operatorname{Sym}(\mathbb N)),\qquad [G:P]=[J:N]. $$
Here a wreath factor permits independent component actions in each copy and arbitrary permutations of the copies. These statements use the normal form and the width estimate in the proof of Lemma 5.6. The auxiliary group denoted by $H$ in that proof is $J$ here. [Bodor, Definition 3.20, Lemma 3.26, Theorem 3.41 and Lemmas 5.4–5.6](https://arxiv.org/html/2011.08793#S5)

In fact $P=R(G)$. The kernel of a continuous action of a wreath factor on a finite set contains a finite point stabilizer. It contains every component action in a copy disjoint from those points, and by normality also all the single-copy actions. It contains all copy transpositions outside the finitely many marked copies and hence all copy transpositions by conjugation. These actions generate a dense subgroup of the wreath factor. The same argument applies to each factor of $P$, so every finite action of $G$ kills $P$. The finite quotient $G/P$ gives the other inclusion.

Since $N$ is open normal of finite index in $H^*$, it contains $R(H^*)$. Induction gives $[H^*:R(H^*)]\le q$, in particular $[G:R(G)]=[J:N]\le q$. The orbits of $R(H^*)$ are determined through arity $u$, so the orbits of its extension $N$ are determined through $qu$. Indeed, for two tuples in distinct $N$-orbits, choose one distinguishing subtuple for each coset of $R(H^*)$ in $N$, as in Theorem 9.2. Restricting to tuples in $Y_i$ gives this same bound for $N_i$ because $N$ is the direct product on the representative blocks. A tuple in a wreath factor is classified by the partition of its positions into copies and the component orbit within each used copy. In the outer direct product add the part of each position and the individual labels of exceptional points. Thus $\max(2,qu)$ determines the orbits of $P$, proving the induction. One more application of the coset argument gives $Q(n,m)U(n,m)$ for $G$ itself.

For the actual computation take $n=o_2(H)$ from the common pair components and $m=\max(2,w(\operatorname{Aut}(M)))$. To compute the width, choose a representative $x$ of each ambient unary type. Enumerate all equivalences that are unions of pair orbits over $x$. For each unary orbit $O$ over $x$, its image in the quotient is a single orbit. Test whether $E$ restricted to $O$ has finite index and, if so, count its classes by the diagram test of Theorem 9.2. Quotient images of two such orbits coincide exactly when some pair in their product satisfies $E$, so count each image once. Take the maximum of the totals. The diagram test works on a definable domain with fixed parameters by appending the same parameters to each row of its indiscernible sequence and requiring membership in the domain. The stretching proof retains the shared entries, and homogeneity places them back at the prescribed parameters. We may now take $b=Q(n,m)U(n,m)$. The finite calculations are bounds for termination and need not be practical. Monadic stability passes to first-order reducts, so it suffices that any one input structure have the property.

**Deciding the hypothesis for a displayed homogeneous structure.** Let $D$ be $M$ or either reader and let $G=\operatorname{Aut}(D)$. The following test uses homogeneity of $D$ and the finite ambient presentation of $M$. It needs no forbidden list for $D$. For a subset $V$ of the marks definable in $D$ over a finite tuple $c$, write $G[V]$ for the action on $V$ of elements of $G$ fixing its complement pointwise.

First test whether $G[V]$ is oligomorphic. For each primitive and each division of its argument positions into nonempty inside and outside parts, substitute an outside tuple $t$ and restrict the remaining arguments to $V$. The resulting relation on $V$ is its trace. Equality of traces is first-order definable over $c$. Use the finite-index test above to decide whether there are finitely many traces for every division. Infinitely many traces of a fixed arity exclude oligomorphicity because every trace is $G[V]$-invariant. Otherwise collect outside representatives for every trace in a single finite tuple $p$. All selections can be made by searching ambient diagrams over the parameters. The restriction to $V$ of an automorphism of $D$ fixing $p$ and preserving $V$ setwise extends by the identity outside $V$: mixed primitives are checked on their representative traces. In particular $G[V]$ contains the action on $V$ of the point stabilizer of $(c,p)$, which is oligomorphic.

We also get effective $G[V]$-orbit tests in the language of $D$ with parameters. Tuples $a,b$ in $V$ are in the same orbit exactly when there is a tuple $c'$ defining the same set $V$ by the defining formula for $c$, with $(c,p,a)$ and $(c',p,b)$ of the same complete $D$-diagram. Homogeneity supplies a global automorphism for that finite map. It preserves $V$ and fixes $p$, so its restriction works by the trace argument. Conversely a supported automorphism gives $c'$ by transporting $c$. This also allows the finitely many orbits of each fixed length to be listed using ambient diagrams.

Start the decomposition test at $V=X$ with depth budget $o_2(G)$. A finite $V$ passes. An infinite $V$ fails at depth zero or when $G[V]$ fails the trace test. Otherwise enumerate each possible finite invariant exceptional set and pair of invariant equivalences on its complement from the unary and pair orbits just computed. Test the required class counts using the finite-index test. For each resulting candidate make the following two checks.

1. For each pair of distinct $\Delta$-blocks in the same $\nabla$-class, take their union $W$. Require the trace test for $G[W]$ to pass and use its pair orbit test to decide whether it can exchange the blocks. It suffices to map one representative of each into the opposite block, since $G[W]$ acts inside $G[V]$ and the proposed equivalence is invariant. It is enough to test one pair of representatives per ambient type over the current parameters. The blocks, their union and all subsets subsequently tested are parameter-definable in $D$ by the orbit formulas above.
2. For each block type run the decomposition test on a representative block with depth budget decreased by one. The group supported there is exactly the group supported there inside the current component. Again finitely many ambient types suffice.

Accept if a candidate passes both checks. For soundness, the first check gives supported lifts of block transpositions. Each product of disjoint transpositions lifts by acting on its disjoint block pairs independently: the resulting permutation is locally a finite product of the supported lifts. Every permutation of a countable set is the product of two involutions, as one sees by reversing each finite or doubly infinite cycle. Thus the full required action on blocks is realized, fixing everything outside the indicated $\nabla$-class. The second check gives the component ranks. The defining recursion for hereditary cellularity applies. For completeness, a true cellular group has its canonical partition in the enumeration. Its normal form supplies supported block swaps. On the union of two such blocks the supported group contains the direct product of their oligomorphic components, so the trace test passes there. Apply induction to its component groups and use the pair-orbit rank bound at the starting node. Each invocation has finite branching and the depth is bounded. This proves both the recognition and construction claims. ∎

For example, take equivalences $F_0,F_1$ refining $E$. In each of infinitely many $E$-classes take infinitely many classes of both refinements, with every intersection infinite. The finite bounds are the equivalence and refinement axioms. A finite partial isomorphism extends by permuting $E$-classes, rows and columns inside each class, and points in their intersections. Display $(E,F_0)$ and $(E,F_1)$ separately. Both readers pass the decomposition test by successively splitting into $E$-classes, refinement classes and singleton points. For tuples with the same $E$-diagram, the first tuple's row partition and the second tuple's column partition can be realized together. Hence the shared basis is $E$. Neither reader group contains any finite point stabilizer of the common group, since one can change a refinement class in an $E$-class disjoint from the anchor. The ambient structure itself fails monadic stability: inside one $E$-class index rows and columns by natural numbers and use a unary predicate on the union of the intersections $(i,j)$ with $i<j$. The existence of a marked point in the intersection of the row of $x$ and the column of $y$ gives the order property. This illustrates why the test applies separately to each reader.

**Consequence for a proposed full solver.** Given a finite basis for the common structure, the decomposition test also decides monadic stability of $H$, even when the basis is inhomogeneous. Use its primitives for the trace test. In the formula comparing $(c,p,a)$ and $(c',p,b)$ replace agreement of displayed diagrams by membership in the same actual $H$-orbit. Section 1 computes this orbit relation, and Section 2 translates it to a formula in the basis. The orbit condition gives the required global automorphism directly. All subsequent supported-group calculations and rank tests are unchanged. A negative basis decision also settles monadic stability, since the arity bound excludes that property in every negative instance. Consequently a full Q45 solver would decide monadic stability of the shared structure on the entire original promise.

Testing the common structure itself is a separate matter. For example, when it is doubly transitive, its monadic stability would already force $H=\operatorname{Sym}(X)$. In its cellular partition the exceptional set would be empty, $\nabla$ universal and $\Delta$ equality, and the required induced group on blocks would be the whole symmetric group. For an input whose ambient age has strong amalgamation, two applications of the rooted-link construction of Section 11 make the common group doubly transitive. Lemma 11.1 preserves, in both directions, the property of having just one common orbit on distinct tuples at every arity. Thus extending the displayed-reader recognition test to arbitrary common structures would already decide the density problem of Section 9 on strong-amalgamation inputs.

## 8. Why related published results do not finish the task

Feller and Pinsker's LICS 2026 paper states that deciding first-order interdefinability of arbitrary finite-signature reducts of a finitely bounded homogeneous Ramsey structure remains open [4, Section 1.1, following Theorem 2]. Q45 assumes homogeneous readers and does not assume a Ramsey background. For these two readers, their own interdefinability can be tested directly, primitive by primitive, using their atomic diagrams. Thus the cited open problem is context, not a reduction proving Q45 open or undecidable.

Rydval's homogenizability reduction also has different promises. In Theorem 1.10, its negative case excludes the age of any omega-categorical structure. Every Q45 common structure is omega-categorical, because its automorphism group contains the oligomorphic group of $M$. The paper's reduct-containment result retaining free amalgamation gives a complexity lower bound, not the required impossibility of general recognition [5, Theorems 1.4 and 1.10]. No reduction preserving Q45's promises follows from these statements alone.

The exact remaining requirement is a general method that, on each allowed input, either returns a finite basis with proof that it defines all common arities, or proves that no finite basis exists; alternatively, a theorem that no such recognition method exists, with a reduction retaining all promises. None of those conclusions has been established in this document.

## 9. A finite certificate from a point stabilizer

Let $D$ be either reader, let $r$ be the maximum of 1 and its primitive arities, and write $H_{(a)}$ for the subgroup of $H$ fixing the entries of a tuple $a$ individually. For every $s$ and every realized ambient diagram $p$ of length $s$, one can decide whether a realization $a$ satisfies

$$H_{(a)}\ \le\ \operatorname{Aut}(D).$$

For each $j$-ary primitive of $D$, take the already computed components on $s+j$ positions. In each component restrict attention to diagrams whose prefix has ambient diagram $p$. Check that the primitive has a constant truth value on the last $j$ positions of the surviving diagrams. Homogeneity of $M$ lets us realize each such diagram with prefix equal to the *same* tuple $a$. Two such realizations in one component are related by an element of $H$ fixing $a$. Thus variation within a restricted component witnesses failure, and any element of $H_{(a)}$ violating a primitive gives such a variation.

**Proposition 9.1.** If the test succeeds, the common orbits through arity $s+r$ form a basis.

**Proof.** For $g\in H_{s+r}$, choose $h\in H$ with $h(a)=g(a)$, using the orbit of $a$. For $s=0$ take $h=1$. Put $f=h^{-1}g$. For every primitive tuple $x$ of $D$, the orbit of $(a,x)$ is named in $C_{s+r}$. Hence some element of $H$ agrees with $f$ on $(a,x)$. It fixes $a$, so the test implies that it preserves the primitive on $x$. This holds for every primitive tuple, giving $f\in\operatorname{Aut}(D)\le H$ and $g\in H$. Theorem 2.1 applies. ∎

Enumerating the diagrams $p$ therefore gives a terminating construction whenever either reader group is open in $H$ in the pointwise convergence topology. A successful computation returns parameter-free orbit definitions. The tuple $a$ only certifies the arity at which to stop.

Even a positive input can fall outside this test. Let $M$ carry two independent generic simple graphs, one displayed in each reader. On any injective tuple we can realize the first graph diagram of one tuple together with the second graph diagram of any other. Two reader steps therefore connect all injective tuples of that length. The empty basis suffices. For every finite $a$, a permutation fixing $a$ can send an edge outside $a$ to a nonedge of the same graph. Neither reader group contains this point stabilizer of $H=\operatorname{Sym}(X)$.

### Deciding whether a reader has finitely many images

For a reader $D$, its image under $h\in H$ is the structure obtained by transporting all its named relations by $h$ on the aligned set. The number of distinct images is the group index $[H:\operatorname{Aut}(D)]$.

**Theorem 9.2.** On every promised input one can decide, for each reader separately, whether this index is finite and compute its exact value $m$ when finite. If $r$ is the maximum of 1 and the reader's primitive arities, the common orbits through arity $rm$ then give a basis. Every shared query has a quantifier-free translation in this basis.

**A finite diagram test for the index of an equivalence relation.** Let $E$ be any given parameter-free $M$-definable equivalence on $X^j$, where $j\ge1$. Section 1 converts its definition to an atomic-diagram table. Write $a$ for the maximum of 1 and the ambient arities, $b$ for the largest forbidden size (zero for an empty list), and $t=\max(3,2a,b)$. The quotient $X^j/E$ is infinite exactly when $D_{jt}$ contains a sequence of $t$ pairwise inequivalent $j$-tuples with the following property. For each $u\le t$, all increasing subsequences of $u$ tuple positions have the same complete ambient atomic diagram on their $ju$ entries.

For necessity, choose an infinite sequence of representatives of different classes. Color its increasing $u$-subsequences by their finitely many diagrams. Applying infinite Ramsey successively for $1\le u\le t$ produces the required sequence. For sufficiency, stretch the pattern to any number of rows, each with $j$ positions. To evaluate an atom, use the observed pattern on the rows it meets, in their increasing order. Restriction to fewer rows agrees with this rule by the subsequence property. Equality is an equivalence on positions since its laws use at most three rows. Replacing arguments of an ambient relation by equal positions preserves its truth value since the old and new arguments together meet at most $2a$ rows. The assignments therefore induce a structure on the equality classes of positions, including when rows overlap. A forbidden induced structure would have representatives of its points in at most $b$ rows, whose joint pattern was already realized. Thus each finite stretched structure belongs to the age. Every two rows remain inequivalent by their original two-row diagram. Realizing arbitrarily long finite stretches in $M$ proves infinite index. All parts of the test on $t$ rows are finite. In the finite case the exact class count is found by increasing $q$ until no $q$ pairwise inequivalent tuples can be realized.

For example, let a unary predicate name a singleton $c$ in an otherwise pure infinite set. On ordered pairs give every $(c,x)$ its own class, and put all remaining pairs in one further class. The quotient is infinite, although a pairwise disjoint family of representatives has size at most two. The rows $(c,x_i)$ with distinct $x_i\ne c$ give the required pattern with a shared first position.

**Applying the test to reader images.** For each positive-arity primitive $P$ of $D$, of arity $j$, form the equivalence
$$x\ E_P\ y\quad\Longleftrightarrow\quad
    P(hx)=P(hy)\ \text{for every }h\in H,\qquad x,y\in X^j.$$
This is computable without enumerating permutations. In the common component of the concatenation $(x,y)$, test whether both halves have the same $P$-value at every diagram. The components are the actual $H$-orbits by Section 2. Nullary primitives have one possible image and can be ignored.

If $P$ has $l$ distinct images under $H$, the membership bits for those images assign at most $2^l$ profiles to a tuple. Equality of profiles is exactly $E_P$. Conversely, if $E_P$ has $c$ classes, each image of $P$ is a union of these classes, so there are at most $2^c$ images. The preceding test decides which case holds. The orbit of the entire reader is finite exactly when every primitive passes the finite-index test.

In that case, for each $P$ take one representative tuple per $E_P$-class. A joint ambient diagram of all these tuples can be found by finite search, using the computed class counts. Concatenate them to a tuple $z$. For each ambient diagram in the common orbit of $z$, read off the vector of truth values of $P$ on its respective representative positions, for all $P$. Every vector arises from some $hz$. It records exactly the structure $h^{-1}D$, since each of its predicates is constant on the corresponding $E_P$-classes. Consequently the number of distinct vectors is the index $m$. For a reader with only nullary symbols this computation gives $m=1$.

**The arity bound.** Write $H$ as the union of $m$ left cosets $h_i\operatorname{Aut}(D)$. Take two tuples $x,y$ of the same equality pattern in different common orbits. For each $i$, the tuples $x$ and $h_i^{-1}y$ have different $D$-diagrams, since otherwise homogeneity of $D$ would furnish an element of that coset taking $x$ to $y$. Choose at most $r$ positions witnessing a primitive discrepancy for this $i$. On the union of the chosen positions, every coset still fails to send the first subtuple to the second. This is a common-orbit distinction on at most $rm$ positions. Different equality patterns are already distinguished by equality. Hence each full common orbit is defined by the conjunction of its equality pattern and its orbit predicates on all subtuples of length at most $rm$. Section 1 computes these conjunctions and their required disjunctions for any shared query. ∎

For the request's control the orbit of the unary predicate $P$ consists of the two unnamed classes, so the index over reader $A$ is 2. The test gives arity 2, which is required since the common group is transitive on marks. The two-independent-graphs example above has infinite index over both readers and an empty basis. A negative answer to both index tests still leaves the general basis decision.

### Why a bounded number of reader steps does not certify all positive instances

Take $M$ to be a dense linear order without endpoints consisting of four consecutive named convex blocks $I_0<I_1<I_2<I_3$, each a copy of the rational order. Its finite age is given by a linear order and a partition whose block labels are nondecreasing. These conditions have witnesses of failure on at most three points. Partial isomorphisms extend inside each block. Reader $A$ displays the order, and reader $B$ displays the order with the blocks arranged as $I_0,I_2,I_1,I_3$, keeping each internal order. The second order is quantifier-free in $M$. Both readers are homogeneous dense linear orders without endpoints.

On a finite tuple of distinct marks choose two adjacent entries in its $A$-ordering. An $A$-step can place the preceding entries in $I_0$, the two selected entries in $I_1,I_2$ respectively, and all following entries in $I_3$. A $B$-step can move the entire tuple into $I_0$ in its current $B$-ordering. The resulting $A$-ordering has just the chosen adjacent pair exchanged. Adjacent exchanges generate all finite orders, and one last $A$-step reaches any tuple with the resulting order. It follows that $H=\operatorname{Sym}(X)$, so the empty list is a basis.

Nevertheless there is no bound on the number of reader steps that suffices simultaneously at all arities. Passing between the two orders on a tuple exchanges two adjacent blocks of entries. One $B$-step keeps the $B$-ordering fixed, so its effect on the $A$-ordering costs at most two adjacent block exchanges. Each exchange destroys at most three of the current oriented consecutive pairs, at its three cuts. An $A$-step destroys none. Reversing an $n$-tuple destroys all $n-1$ of its original oriented consecutive pairs. This requires at least $(n-1)/6$ steps from $B$. In particular a global reversal of the ambient order belongs to the closure and cannot be a finite product of reader automorphisms. Adding auxiliary tuple positions to a path with a fixed step bound preserves the same bound after projection. Thus even with auxiliary positions such a bound would miss this positive instance.

### What an exhaustive search for positive certificates would imply

On promised inputs, a sound partial algorithm that outputs a basis on every positive input exists if and only if the pairs $(I,k)$ satisfying $H_k=H$ are computably enumerable on the promise. Given such an enumeration, wait for any bound for $I$ and output $C_k$. Conversely, run the proposed partial algorithm. Once it returns a basis, search for definitions of *each of its finitely many primitives* in the particular $C_k$ under test. Section 1 verifies each proposed definition. This search succeeds exactly when $C_k$ itself is a basis.

Even that partial algorithm would decide on **every promised input** whether equality gives the full common language. Run two searches in parallel. One looks for two injective diagrams of the same length in different common components. Such diagrams witness that equality is insufficient. The other runs the partial algorithm and, if it returns, checks whether each output primitive is constant on each equality pattern. This is a finite test at its specified arity. When equality suffices the input is positive and the second search succeeds. In every other case the first search eventually finds a witness, since tuples with repeated entries are determined by a listing of their distinct entries and their repetition pattern. This locates a possible target for a reduction without assuming the existence of a negative Q45 instance. The decision problem is whether two given reader groups generate a dense subgroup of the full symmetric group. The four-block example decides one input of that problem.

### Testing a single transposition at all arities

**Proposition 9.3.** On the full Q45 promise, deciding density of the generated reader group reduces to testing membership of one specified transposition in $H$ after a decidable primitivity test. For each fixed word of reader groups there is a sound finite certificate that the transposition belongs to the closure of that word. The certificate test is also necessary if a finitely homogeneous Ramsey presentation of the marked input is supplied. There are promised dense joins in which *every* nonidentity permutation with finite support fails the test for *every* finite word, even if local approximation by the word is tested exactly.

First test transitivity from the unary components. For a transitive $H$, enumerate the unions of binary components and test the equivalence axioms on at most three marks. The action is primitive precisely if equality and the universal equivalence are the only equivalences in this list. An intransitive or imprimitive group is proper. In the primitive case choose any distinct marks $a,b$ by their joint ambient diagram, and let $\tau=(a\ b)$. If $\tau\in H$, build the undirected graph with edge set $H\{a,b\}$, the orbit of the unordered pair. Its component equivalence is invariant and nontrivial, so the graph is connected. The edge transpositions are $H$-conjugates of $\tau$. Along finite paths they generate every transposition, hence they generate a dense subgroup of the symmetric group. Closure gives $H=\operatorname{Sym}(X)$. Conversely density puts $\tau$ in $H$. In particular a solver for transposition membership on primitive promised joins decides the unrestricted density test of this section; on the primitive subproblem the implication also goes in the other direction.

**Exact fixed-word condition.** Fix $\ell\ge1$ and readers $D_1,\ldots,D_\ell\in\{A,B\}$ in chronological order. A permutation $f$ is in the closure of $G_{D_\ell}\cdots G_{D_1}$ exactly when there are intermediate ambient-signature structures $S^1,\ldots,S^{\ell-1}$ on $X$ such that

* each finite substructure of each $S^i$ belongs to the ambient age;
* with $S^0=M$ and $S^\ell=f^*M$, the $D_i$-relations computed in $S^{i-1}$ agree pointwise with those computed in $S^i$.

For any finite set $F$ of marks, a word taking its listing to its image under $f$ gives the intermediate diagrams on $F$ by pullback after each step. Conversely, choose realizations in $M$ of the intermediate diagrams on $F$, and use the actual listings of $F$ and $fF$ at the ends. At each adjacent pair equality of reader diagrams extends to a reader automorphism by the homogeneity promise. For the passage from all finite $F$ to one assignment on $X$, regard each intermediate relation entry as a Boolean variable. The forbidden structures and the agreements are constraints on finitely many entries, and every finite set of constraints uses only a finite $F$. Compactness of the product of two-point spaces gives the assignment. The intermediate structures need only have the required age inclusion.

For a direct finite certificate at $f=\tau$, describe each intermediate relation by a table on ambient atomic types over $a,b$. Both endpoint relations are known, including $\tau^*M$, by substitution of the two marked points. Enumerate all such tables and check the two displayed requirements using the finite forbidden list and quantifier-free reader definitions. This procedure is sound on every input. One can use any supplied finite-signature homogeneous expansion $T$ on the same marks for the tables if its realized diagrams are computable and the endpoints have known quantifier-free definitions in $T$.

If $T$ is ordered and its age is Ramsey for embeddings, the latter table search decides fixed-word membership. Here the endpoints, including the effect of the two marked points, must be definable in the supplied $T$. To see necessity, take an arbitrary global intermediate assignment from the fixed-word condition. Let $N$ bound all forbidden sizes, ambient and reader arities, and the numbers of variables in the endpoint atomic tests. Take $T$ in a relational signature, with any information about the marked points already included so that the endpoint definitions are parameter-free; the Ramsey assumption is on this presentation. Choose a finite $T$-substructure $B_0$ containing an embedding of every realized $T$-structure of size at most $N$. For each $T$-type of an ordered list of distinct points of length at most the ambient arity, color its occurrences by the intermediate relation entries on those points, including entries with repetitions. There are finitely many types and finite color sets. Applying the finite Ramsey property successively gives a copy of $B_0$ on which the color of each type is constant: iterate the Ramsey arrow backwards from $B_0$ for the finite list of types, then extract copies in the opposite order. The constant colors supply tables. Every possible violation of either requirement would occur on at most $N$ points and hence inside that copy. This proves completeness at the specified word length. It does not require computing a Ramsey number. This is the finite coloring argument underlying canonization for homogeneous Ramsey structures. [Bodirsky and Pinsker, *Reducts of Ramsey structures*](https://dmg.tuwien.ac.at/pinsker/papers/ramseyreducts/ramseyreducts.pdf)

**Why even bounded approximations to one transposition can fail.** In the four-block example above, every transposition is locally approximated by a word of length five, even though arbitrary tuple reversals require unbounded length. For a finite listing containing the two points, write their segment in $A$-order as $aUb$. One $A$-step places any two adjacent segments into the two middle blocks, with all other entries in the two outer blocks. One $B$-step moves the listing into $I_0$, interchanging precisely the two segments in $A$-order. Exchange $aU$ with $b$, then $a$ with $U$, omitting an empty exchange if needed. The segment is now $bUa$. One final $A$-step takes the whole listing to its prescribed image. Thus this transposition test can certify a dense join even when the corresponding bound on all permutations fails.

Now apply **one** independent rooted-link construction of Section 11 to that four-block instance. Its base age strongly amalgamates: amalgamate the finite orders in each named convex block, keeping the new points distinct. The construction therefore gives a finitely bounded homogeneous ambient structure and two homogeneous readers. Lemma 11.1 gives a single common orbit on injective tuples at every arity, so the resulting closed join is the full symmetric group.

Fix any nonidentity finitary permutation $f$, a point $p$ moved to $q$, and a word-length bound $L$. Choose $n>6L+1$ fresh points $x_1,\ldots,x_n$ outside the support of $f$, increasing in the link $A$-order at $p$ and decreasing in the link $A$-order at $q$. These prescriptions are realized over the support: extend each of the two existing finite links by the indicated list inside its first block, fill the other links independently, and apply the ambient extension property. If a word of at most $L$ steps agreed with $f$ on $(p,x_1,\ldots,x_n)$, read the $n$ labeled positions in the link at the moving first position after each step. Each transition preserves that step's chosen reader order on the labeled positions. The initial and final $A$-orders are reversals. The four-block cut count requires at least $(n-1)/6$ steps from $B$, a contradiction. For each $L$ this yields one finite neighborhood of $f$ disjoint from every word of length at most $L$. In particular even deciding each fixed-word condition perfectly and trying all words would miss every transposition in this dense example. ∎

### Deciding whether one step bound certifies a proposed basis at every arity

**Theorem 9.4.** Let $C$ be a proposed finite list of common relations. Form the class $\mathcal P_C$ of pairs of ambient diagrams on the same finite set that agree on $C$. If $\mathcal P_C$ is a relational free amalgamation class, there is a terminating test for whether some integer $L$ connects **every** such pair, of **every** size, in at most $L$ reader steps. The free amalgamation hypothesis is itself decidable from the given input and $C$. A positive result gives an explicit word and certifies that $C$ is a basis with quantifier-free definitions of all common orbits. A negative result excludes all uniform step bounds. Both outcomes occur for the empty candidate on inputs with an empty basis and a free amalgamation ambient age.

First check commonness at the specified arities and replace all definitions by quantifier-free ambient tables using Section 1. Two copies of the ambient bounds and equality of the two copies of every $C$-table specify $\mathcal P_C$. More explicitly, enumerate violations up to the maximum of 1, the old forbidden sizes and the arities of $C$. A finite hereditary class presentation is closed under free amalgamation exactly when each induced-minimal bound is irreducible: every pair of distinct points in the bound occurs together in a relation tuple. Indeed, two points violating this condition exhibit the bound as the free amalgam of its two proper single-point deletions. Conversely a bound lying across both sides of a free amalgam has just such a pair. There are arbitrarily large allowed pairs since the two copies can agree everywhere.

In the free amalgamation case take the homogeneous limit of the pairs with a freely added linear order, denoted $T$. Its finite diagrams are computable. Its age is Ramsey for embeddings by the ordered free amalgamation theorem. The same test below works whenever an effective finite relational homogeneous Ramsey expansion is supplied whose projected age is exactly $\mathcal P_C$ and whose two projections have known quantifier-free definitions. [Evans, Hubička and Nešetřil, *Ramsey properties and extending partial automorphisms for classes of finite structures*](https://arxiv.org/abs/1705.02379)

Make a finite graph as follows. A vertex specifies an interpretation of every ambient symbol on $T$ by a truth table on the complete $T$-types of its arguments. Keep the tables for which every finite induced structure avoids the ambient bounds. This test uses one representative of each $T$-diagram through the largest forbidden size. Join two vertices if their $A$ readouts agree everywhere, or their $B$ readouts agree everywhere. This test uses diagrams through the reader primitive arities. The two projections are vertices. Test whether they lie in one component and, if so, return a path between them. A state is allowed to omit ambient age members, since its role is to give realizable diagrams on each finite set.

A path restricts to a path on every member of $\mathcal P_C$ by universality. Homogeneity of each reader realizes its steps on the actual marks. Consequently equal $C$-diagrams imply equal common orbits. The reverse implication uses commonness of $C$, so disjoining finite $C$-diagrams gives the quantifier-free definitions asserted in the theorem.

For the converse suppose a uniform $L$ exists. All paths can use the same alternating word, for instance $L$ repetitions of $A,B$, by inserting identity steps. Let $N$ bound 1, the forbidden sizes, the arities of all ambient and reader relations, and the numbers of variables in the quantifier-free projection tests. Choose a finite $T$-structure $B_0$ containing every realized $T$-diagram of size at most $N$. On each intermediate layer one needs only the entries of ambient relations on lists of at most the ambient arity, including repetitions. For each isomorphism type of an ordered list of distinct points up to that size, use the finite color set of all such entries from **all** the intermediate layers on the list. Iterating the Ramsey property for these finitely many types and color sets gives a finite $B_*$ such that any such coloring on it is constant on each type on some copy of $B_0$. The endpoint pair on $B_*$ is in $\mathcal P_C$. Apply the uniform word there and color by its actual intermediate diagrams. On the resulting $B_0$ the constant colors define global tables on $T$. A forbidden pattern or a failure of a reader agreement would have at most $N$ points and would already occur inside that copy. The tables therefore give a path in the finite graph. This proves completeness of the finite test without having to guess $L$ or compute a Ramsey number. An empty path also certifies identical endpoints. ∎

**Why the negative answer can coexist with an empty basis.** Take a freely assigned unary bit $u$ and simple graph bit $s$. Reader $A$ displays $s$. On distinct points reader $B$ displays
$$
 s'(x,y)=s(x,y)+u(x)u(y) \pmod 2
$$
and on the diagonal it displays false. Both are homogeneous Rado graphs: on every finite colored set the change from $(u,s)$ to $(u,s')$ is an involution commuting with restriction, so both graph reducts have the extension property. The ambient bounds enforce only the simple graph convention. For the empty candidate, the pair age is again a relational free amalgamation class.

On a finite set an $A$-step changes $u$ freely. A $B$-step changing the selected set from $U$ to $V$ toggles the cliques on $U$ and on $V$ by symmetric difference. Selecting just the two endpoints of one edge and then clearing the selection in a $B$-step toggles that edge alone. Thus all graph diagrams of each size are connected, and the common language is equality. However, between two disjoint lists of $n$ points a clique toggle adds an outer product to their $n$-by-$n$ adjacency matrix over $\mathbb F_2$. One $B$-step changes its rank by at most two, while an $A$-step leaves it unchanged. Both the zero matrix and the identity matrix occur. Changing one to the other requires at least $\lceil n/2\rceil$ steps from $B$. In contrast, two independent graph bits, one in each reader, give an empty basis with a uniform two-step word as in Proposition 9.1.

The same obstruction can even be required at one finite-support permutation while retaining free amalgamation. Give each root $p$ independent bits $u_p(x),s_p(x,y)$ off that root and apply the two readers in each link as in Section 11. This ambient class is still free: the binary and ternary symbols have only the repetition and symmetry conventions. All finite injective listings belong to a single common orbit, by the one-edge moves applied separately at the roots. Given a nonidentity finitary permutation taking $p$ to $q$, choose two disjoint lists of $n$ fixed points outside its support. Prescribe the zero cross matrix at $p$ and the identity at $q$ on these lists. Independent link extension realizes this finite diagram. Any reader word agreeing with the permutation there must transform the first matrix into the second in the link of the moving root. Its number of $B$-steps is at least $\lceil n/2\rceil$. Thus no fixed word locally approximates this permutation at all arities.

Even a single change to one ambient relation entry can require unboundedly many steps. Use one unary bit $p$, two independent simple graph bits $s,t$, and the unary mask $u$, all free subject to the graph conventions. For this variant use a root as an additional argument of both graph bits and of the mask, as in the preceding construction. At root $a$ let $r_a=s_a$ if $p(a)=0$, and $r_a=t_a$ if $p(a)=1$. The readers display, respectively, the rooted graph $r_a$ and its clique toggle by $u_a$. Each is a homogeneous system of independent graph links: over an old diagram any desired new selected edge values can be assigned in the selected graph, with its other graph free; the same lifting works for the toggled readout after choosing the new mask bits. On a fixed finite listing one can freely change the mask holding $r$ fixed, then use the toggles to reach any $r$ one edge at a time, and finally choose all hidden data consistent with the desired $r$. The join is dense. Now keep both graph tables and every mask bit fixed, with $s_a$ the zero cross matrix and $t_a$ the identity cross matrix on the two lists. Flip only $p(a)$. The endpoint diagrams differ on this single unary entry. Their *selected* matrices still differ by rank $n$, giving the same lower bound for paths. Thus composing bounded local certificates for the individual entries of the supplied ambient signature would also miss positive inputs.

## 10. A promise-preserving reduction from generation of linear dependencies

The following construction uses the switching principle of Section 5 on ordered tuples. It identifies exactly what a full Q45 solver would have to decide on a family of inputs with signs. In particular it tests the effect of *all* first-order quantifiers on the proposed arity bound.

Let $S$ be a finitely bounded homogeneous structure on the countable set $X$. Assume its age has **strong amalgamation**, meaning that an amalgam can keep the points outside its common substructure disjoint. Fix sets of ordered tuples $Z\subseteq X^d$ and $Y\subseteq X^e$ given by quantifier-free formulas, with $d,e\ge1$. For each $z\in Z$, specify a set $P(z)\subseteq Y$ by quantifier-free conditions on coordinate selections from $z$. Thus every $y\in P(z)$ uses only entries of $z$, and the rule commutes with embeddings. Work over $\mathbb F_2$. The linear map

$$\partial:\mathbb F_2^{(Z)}\longrightarrow\mathbb F_2^{(Y)},\qquad
  [z]\longmapsto\sum_{y\in P(z)}[y]$$

acts on vectors of **finite support**. Write $K=\ker\partial$. A dependency $v\in K$ uses the points appearing in the tuples with nonzero coefficient. Let $K_{\le k}$ be the linear span, inside the whole structure, of all dependencies using at most $k$ points. Linear combinations here can use intermediate points outside the support of their sum.

**Theorem 10.1.** There is an effective Q45 input for which, for every $k\ge1$ at least as large as each primitive arity of $S$,

$$H_k=H\quad\Longleftrightarrow\quad K_{\le k}=K.$$

In particular it has a finite first-order basis exactly when $K$ is spanned by finitely many $\operatorname{Aut}(S)$-orbits of vectors. Each solution can be converted effectively into the other, including a negative decision.

**Construction.** Expand the age of $S$ by arbitrary bits $s(z)$ on $Z$ and $u(y)$ on $Y$, setting each new predicate false outside its indicated set. Lift the old bounds by listing their finitely many expansions and forbid violations of the two support conditions on at most $\max(d,e)$ points. A strong amalgam in the base carries both old assignments consistently, and fresh tuples can take arbitrary bits. This gives a strong amalgamation class with arbitrarily large members. Its homogeneous limit is the ambient $M$. The readers both display $S$. In addition $A$ displays $s$, and $B$ displays the bit
$$s'(z)=s(z)+\sum_{y\in P(z)}u(y)$$
on $Z$, false elsewhere. This is a quantifier-free rule, since the list of coordinate selections is finite and repetitions can be tested by equality. Forgetting $u$ gives the generic expansion by $s$, as every finite extension of the displayed structure lifts over any old $u$. Replacing $s$ by $s'$ while keeping $u$ is an involution on the ambient age commuting with restrictions. Consequently both readers are homogeneous. The whole construction uses the original marks $X$.

**Common tuple orbits.** On a finite tuple with point set $F$, keep its complete $S$-diagram and consider the matrix $\partial_F$ restricted to the $Z$-columns and $Y$-rows on $F$. Each column has all its rows there. With the base diagram fixed, an $A$-step can change the $u$ bits freely. A $B$-step from $u=w$ to $u=0$ adds $\partial_F^{\mathsf T}w$ to $s$. A final $A$-step can realize any desired $u$. Conversely each step changes $s$ by an element of $\operatorname{im}\partial_F^{\mathsf T}$. Finite-dimensional linear algebra identifies this image with $(\ker\partial_F)^\perp$. Thus the orbit records exactly the base diagram and the parities $\langle s,v\rangle$ for dependencies on $F$. The argument also applies to a tuple listing points with repetitions.

**Sufficiency.** Every $g\in H_k$ preserves $S$ since its primitives are common and have arity at most $k$. Define $t_g(z)=s(gz)+s(z)$. Applying the tuple-orbit calculation to a listing of the points of a small dependency shows that $t_g$ vanishes on $K_{\le k}$ under the natural pairing. If $K_{\le k}=K$, the parity calculation for an arbitrary finite tuple puts its image under $g$ in its own common orbit. Hence $g\in H$.

**Necessity, including quantified definitions.** Suppose $v\in K\setminus K_{\le k}$. A linear functional on $\mathbb F_2^{(Z)}$ can vanish on $K_{\le k}$ and take value 1 on $v$, by extending a basis. Its values on the column vectors give a possibly infinitely supported assignment $t:Z\to\mathbb F_2$. To refute definability we construct a *single permutation* implementing this assignment on signs.

Fix the base copy $S$. In the product space of bit assignments on $Z$, a comeagre set of assignments $b$ gives the generic signed expansion $(S,b)$. Here is the extension argument. For each finite base copy and each one-point signed extension, require that either the old signs disagree with the prescribed ones or the extension has a witness. This requirement is open. Given a finite partial assignment, strong amalgamation and the extension property of $S$ give a realization of the new point outside its support and the old base copy. We can first complete the old signs, and, if they agree, prescribe the required bits on new tuples involving this fresh point. Hence the requirement is dense. The countably many requirements give exactly the needed extension property. Addition of a fixed $t$ is a homeomorphism, so by the Baire category theorem some $b$ makes *both* $(S,b)$ and $(S,b+t)$ generic. They are isomorphic by back-and-forth. Take an isomorphism $g$ from the latter to the former, so $g\in\operatorname{Aut}(S)$ and $b(gz)=b(z)+t(z)$ for all $z$.

Use the copy of the promised input with $s=b$. Such a copy exists by transporting $u$ along an isomorphism of the generic signed reducts. The tuple-orbit calculation places $g$ in $H_k$, since $t$ annihilates every small dependency. It places $g$ outside $H$ on a tuple listing the points of $v$. Every first-order formula in $C_k$ is invariant under this very permutation, irrespective of quantifier depth. This proves necessity.

**Conversion.** There are finitely many orbits of dependencies on at most $k$ points. Enumerate the realized $S$-diagrams of those sizes and compute the finite kernels by Gaussian elimination. If Q45 returns a basis, take the maximum of 1, its primitive arities and the primitive arities of the base, then the enumerated vectors orbit-span $K$ by the theorem. Conversely, given a finite list of orbit generators, use the maximum of 1, their point counts and the primitive arities of the base in Section 1 to return reader definitions and use Section 2 for translation. These implications also prove the asserted equivalence for existence. ∎

**A terminating construction for binary free amalgamation bases.** Suppose the base is given as the limit of a free amalgamation class in a finite unary and binary signature, optionally with a generic order. A binary diagonal can be recorded as a unary predicate. In the unordered case adjoin a generic order for the following calculation. It exists by freely interleaving the orders on each amalgam, and its reduct realizes the original base extension property. The ordered diagrams are computable by listing all orders on the finite base diagrams. Write $G$ for the automorphism group of the ordered base. Generators under $G$ also suffice under the original group, since the kernel is invariant under both.

For a set of tuple columns, its permutation module is the direct sum, over its finitely many $G$-orbits, of the modules of the individual orbits. Sorting a tuple and identifying equal entries identifies its orbit equivariantly with an orbit of strictly increasing $j$-tuples. Each such module has composition length $2^j$. Consequently we can compute the exact composition length $L$ of $\mathbb F_2^{(Z)}$ by summation. We can also decide membership of a finite vector in the span of finitely many orbits of finite vectors. For this test, index the translates of each proposed generator by tuples listing its point support with its specified diagram. Their columns and the test vector are exactly the orbit-finite span problem of Section 8.5 of the cited paper. The local coefficient sums there are finite calculations on the realized ordered diagrams. [Yang, Bojańczyk and Klin, Corollary 8.16 and Section 8.5](https://drops.dagstuhl.de/storage/00lipics/lipics-vol380-lics2026/html/LIPIcs.LICS.2026.82/LIPIcs.LICS.2026.82.html)

Enumerate finite lists of kernel vectors $v_1,\ldots,v_p$ and lists of images $\partial w_1,\ldots,\partial w_q$ with $p+q=L$. Within each list require every vector to lie outside the $G$-span of its predecessors. The tests just described decide this condition. Enumeration can run on finite diagrams of the combined supports. Such lists exist. In a composition series of the kernel, choose one vector representing a nonzero element of each successive simple quotient. It generates that quotient as a $G$-module. Do the same in the image and choose preimages. The two lengths sum to $L$ by additivity of composition length. Conversely, any passing lists give strict chains of lengths $p,q$ in those two modules. If the first list failed to generate the kernel, appending a vector would increase the sum beyond $L$. Thus the first passing list supplies the required generators and the Q45 basis. Empty kernels and empty images allow empty lists.

The reduction identifies a necessary algorithmic capability for Q45. It applies to readers related by the displayed linear change of bits. Arbitrary pairs of homogeneous readers have no such change of bits specified. Section 9 of the cited paper also distinguishes general ascending-chain and finite-length questions from its free amalgamation theorems. A reduction in the reverse direction, from arbitrary Q45 inputs to the displayed kernels, would require a further argument.

### Deciding whether the switches leave any information beyond the base

**Proposition 10.2.** For every base in Theorem 10.1, the common language equals the definable language of $S$ exactly when $K=0$. This is decidable. If $K\ne0$, there is a nonzero dependency on at most $2d$ marks, where $d$ is the column tuple length.

For the first claim use the common tuple orbit calculation. A nonzero dependency on a finite set distinguishes two signings of the very same base diagram by their parity on that dependency. Both signings are realized. Base homogeneity makes the two tuples indistinguishable in $S$. When every finite kernel vanishes, the common orbits are precisely the base orbits.

For a finite set $F$ of at most $d$ points in $S$, form the block of the matrix whose columns and rows use **exactly** the point set $F$. Include every allowed ordering and repetition of those points. These blocks can be computed up to isomorphism from the age. If $0\ne v\in K$, choose an inclusion-maximal point set $F$ of a column appearing in $v$. Any column contributing to a row with point set $F$ must use a superset of $F$, by the coordinate-selection hypothesis. Thus the nonzero part of $v$ on the columns using exactly $F$ is in the kernel of that block.

Conversely, take a nonzero block kernel vector $w$ on $F$. In the whole matrix $\partial w$ uses only rows on proper subsets of $F$. Make two copies of each point of $F$ so that every transversal induces the original labeled diagram on $F$. To do this, duplicate one as-yet unduplicated point at a time by strongly amalgamating two copies of the current finite diagram over all its other points. The new point has the same relations to every tuple of the old remaining points as its original. Induction preserves every required transversal. The resulting diagram occurs in $S$.

Sum the copies of $w$ over the $2^{|F|}$ transversals. Each uses its full transversal as its column point set, so no two of these nonzero vectors cancel there. In the boundary, each term coming from a proper subset misses at least one doubled point. Switching the choice at one such missing point pairs its identical row contributions, which cancel in $\mathbb F_2$. The sum is consequently a nonzero element of $K$ on $2|F|$ points. Testing the finitely many full-point-set blocks now decides the claim. This detects the *first* dependency. The existence of one small dependency does not establish that all dependencies are generated by small ones. ∎

### An effective basis when each column has at most two faces

**Proposition 10.3.** Under the hypotheses of Theorem 10.1, assume $|P(z)|\le2$ for every $z$. There is a terminating basis construction for every such instance, with no restriction on the signature of the base beyond the hypotheses of that theorem.

Form an undirected multigraph on $Y$ together with a single formal vertex $*$. A column with two faces is an edge between them, a column with one face is an edge to $*$, and a column with no faces is a loop at $*$. Distinct columns give distinct edges even when their endpoints coincide as pairs. Over $\mathbb F_2$, $K$ consists exactly of the finite even-degree edge sets. Vanishing of the boundary checks even degree at every vertex in $Y$. The sum of the degrees is even for every finite edge set, so the degree at $*$ is then even too.

There is a computable uniform diameter bound $D$ for the connected components of this graph, including infinite components. On ordered pairs of vertices, compute the relation of having distance at most $i$, starting with equality and adjoining composition with adjacency at each step. There are finitely many base orbits of vertex pairs. Those on $Y^2$ are read on at most $2e$ marks and the ones involving $*$ use at most $e$. Adjacency has a first-order definition by existentially choosing a column, with the cases involving $*$ treated separately. The age procedure therefore decides equality at successive steps. At the first equality, iteration has reached connectivity and $D=i$ is a bound. This argument also covers an edgeless graph.

Every finite even-degree edge set is the sum of closed walks of length at most $2D+1$, where a walk denotes its edge vector modulo two. In each component meeting the edge set choose a root, and for each incident vertex $a$ choose a path $p_a$ from that root of length at most $D$. For every selected edge $ab$ take the walk $p_a\,(ab)\,p_b^{-1}$. Its sum with the walks for the other edges retains every selected edge. Each path $p_a$ occurs an even number of times by the degree condition. The formula includes loops and parallel edges. A single such walk uses at most $d(2D+1)$ original marks from its columns. Theorem 10.1 now gives a valid basis bound by taking the maximum of this number, 1, and the base primitive arities. Sections 1 and 2 give the requested definitions and translations. The intermediate paths may use marks outside the original tuple, which is why long induced cycles are compatible with this bound. ∎

### Kernel generation by reducing the number of moving coordinates

**Theorem 10.4.** For the switching inputs of Theorem 10.1, one can compute a basis whenever the base is a finitely bounded relational free amalgamation limit, with or without a freely added generic order. There is no bound of two on the arities of the base relations or on the number of faces of a column. The algorithm below computes actual orbit generators of the kernel. More generally it works over an effective ordered homogeneous Ramsey expansion in which copies of each finite diagram over named points are connected by changing one unnamed point at a time, for every finite set of names.

For a supplied unordered relational base the free amalgamation hypothesis itself has a finite test. Keep the induced-minimal forbidden structures. A minimal bound with two distinct points occurring together in no relation tuple is the free amalgam of its two single-point deletions over their intersection, so the age fails the test. Conversely a bound occurring across both sides of a free amalgam has just such a pair. This establishes equivalence, including for tuples with repeated entries. For an unordered free amalgamation base, use the ordered expansion in the calculation. Every order on an allowed finite diagram is available. Generators under the ordered group suffice under the original group. For a base already equipped with its generic order use that order. The ordered free amalgamation theorem gives the Ramsey property for arbitrary relational arities. Its finite structures are rigid, so the ordered automorphism group is extremely amenable, as is every open subgroup fixing finitely many points. Extreme amenability means that any continuous action on a nonempty compact Hausdorff space has a fixed point. [Evans, Hubička and Nešetřil, *Ramsey properties and extending partial automorphisms for classes of finite structures*](https://arxiv.org/abs/1705.02379) · [Evans, *Permutation modules for Ramsey structures*, Theorems 1.7–1.8 and Lemma 3.7](https://arxiv.org/html/2603.29606v2)

**Orbit sums.** Fix a finite tuple of named points $C$ and let $G$ fix it pointwise in the ordered automorphism group. Work over a finite field $F$. For a discrete $G$-module $V$ in which every vector has open stabilizer, write $V_G=V/\langle v-gv\rangle$. For a submodule $U\subseteq V$ the map $U_G\to V_G$ is injective. Indeed, any linear functional on $U_G$ pulls back to a $G$-invariant functional on $U$. Its linear extensions to $V$ form a nonempty closed subset of the compact product $F^V$. The action on this subset is continuous since each vector has open stabilizer. A fixed point gives an invariant extension, and linear functionals separate points of $U_G$. Coinvariants also preserve quotients directly from their definition. Thus for an equivariant map $T:V\to W$ with kernel $K$, taking coinvariants in $K\subseteq V$ and in $T(V)\subseteq W$ gives
$$
 K_G\ \simeq\ \ker(T_G:V_G\to W_G).
$$
In a permutation module on finitely many tuple orbits, taking coinvariants just sums coefficients in each orbit. The map on the right is consequently a finite matrix obtained by evaluating $T$ on one column of each type over $C$. The compact fixed-point argument is the finite-field dual form of the invariant-lifting argument in Evans, Lemma 3.7, linked above.

**The recursion.** Allow $V,W$ to have bases that are finite tagged unions of definable sets of tuples. A tag distinguishes summands. The map $T$ is given on each column type by a finite linear combination of rows obtained from its entries and the names. The incidence map in Theorem 10.1 has this form. Let $d$ be the maximum number of distinct entries outside $C$ in any column. For $d=0$ the domain is finite and one ordinary kernel calculation finishes. Otherwise do the following.

1. For each orbit of ordered pairs $a,b$ of distinct fresh points over $C$, name both. Make a new column for each old column $z$ containing $a$ and omitting $b$ for which the tuple $z'$ obtained by replacing every $a$ by $b$ is a column with the same tag. Set $D[z]=[z]-[z']$. Over the enlarged names each new column has at most $d-1$ distinct unnamed entries. Compute orbit generators of $\ker(TD)$ recursively and retain their images under $D$. The recursive call uses the subgroup fixing $C,a,b$. All tuple types and all composite columns are given by finite diagram calculations.
2. Compute a basis of the finite matrix kernel $\ker T_G$. Enumerate finite vectors $v$ with $Tv=0$ until their orbit sums span that matrix kernel. The coinvariant isomorphism proves termination, including when the kernel of the matrix is zero and no lifts are needed. Enumeration uses finite diagrams of supports over the names, so the resulting vectors have explicit representatives.
3. Return the vectors from both steps as generators under $G$. There are finitely many recursive calls at each node, and $d$ strictly decreases on each branch.

For correctness let $U$ be the $G$-span of the vectors from step 1. Each belongs to $K$. Take $v\in K$ and list its supporting points outside $C$. When one point $a$ of that listing is moved to an unused $b$ with the whole diagram over $C$ unchanged, homogeneity takes $v$ to a vector $v'$ by precisely this substitution. Terms omitting $a$ cancel in $v-v'$. The other terms give $v-v'=Dw$ for the appropriate pair, with $TDw=0$. By the recursive result and conjugation to the representative of the pair orbit, this difference lies in $U$. Connectivity of the copies of the support diagram now gives $v-gv\in U$ for every $g\in G$. Thus $U$ contains the entire kernel of $K\to K_G$. The lifts in step 2 span its quotient. This proves the generator assertion by induction, without an assumption on the composition length of a permutation module.

**Connectivity in the ordered free amalgamation base.** Take two labeled copies of a finite diagram over $C$. First take a fresh copy freely amalgamated over $C$ with their union in the unordered language, putting its new points after both old copies in each order interval cut out by $C$. It suffices to connect copies $P,Q$ whose unnamed parts are disjoint and freely joined over $C$. Build a third copy $J$ so that every choice between corresponding points of $P$ and $J$ is an unordered copy over $C$. To build $P\cup J$, duplicate the unnamed points of $P$ successively, each time freely amalgamating two copies of the current structure over everything except the point being duplicated. Build $Q\cup J$ in the same way and freely amalgamate the two structures over $C\cup J$. The prescribed unordered diagram on $P\cup Q\cup C$ is exactly its restriction. Choose the order to keep $P\cup Q\cup C$ as given and place the new points of $J$ after the old ones in their respective intervals, in the required relative order. The extension property realizes this construction over the actual old points. Replacing the points of $P$ by those of $J$ from right to left preserves the entire ordered diagram at each move. Do the same from $Q$ to $J$ and reverse that sequence. This proves the connectivity used at every recursive call, including those with additional names.

For example, take the generically ordered $K_4^{(3)}$-free 3-uniform hypergraph as base. Make an increasing hyperedge a column and its three increasing pairs the faces. Both the ternary forbidden configuration and the three-face boundary are allowed in the theorem. At the first call the single column orbit maps to three copies of the single pair orbit, hence to 1 over $\mathbb F_2$. The initial matrix kernel is zero, although the full kernel contains the eight triangular faces of an octahedron. Each of its edges occurs twice, and its tripartition prevents a forbidden tetrahedron. In this case step 1 accounts for every dependency. For the zero map on a transitive point orbit, every step 1 difference has total coefficient zero and step 2 supplies a vector of total coefficient one. Applying the conversion in Theorem 10.1 to the returned generators gives the definitions in both readers and the translation algorithm. Arbitrary Q45 readers need not be given by an incidence map, and strong amalgamation alone does not imply the connectivity hypothesis. For example, in an equivalence relation with infinitely many infinite classes, moving just one of two distinct equivalent points while preserving their diagram keeps the pair in its original class. ∎

### Allowing arbitrary Boolean changes to the displayed signs

**Corollary 10.5.** In the construction of Theorem 10.1, let the second reader display
$$
 s'(z)=s(z)+f_z\bigl(u|_{P(z)}\bigr)
$$
over $\mathbb F_2$, where $f_z$ is *any* Boolean truth table specified on the base diagram of $z$. The private bits on $Y$ remain freely assigned. From these tables one can construct a linear incidence map with the same common tuple orbits on the generically signed base. Thus the kernel criterion is exact on every base of Theorem 10.1, and Theorem 10.4 returns a basis on relational free amalgamation bases. This conclusion does not require a uniform bound on reader steps. Homogeneity of both displayed readers follows as before: adding the prescribed bit is an involution when the private bits are retained.

For a finite set of marks $F$, let $Y_F,Z_F$ be the tuples it supports. For $U\subseteq Y_F$ define a sign-change vector on $Z_F$ by
$$
 b_U(z)=f_z(1_{U\cap P(z)})+f_z(0).
$$
The changes obtainable on $F$ form exactly the linear span of the $b_U$. An $A$-step changes the private bits freely; a $B$-step from $U$ to $V$ adds $b_U+b_V$, and clearing $U$ in such a step realizes $b_U$ itself. Beginning and ending private assignments can be adjusted in $A$.

For each nonempty $T\subseteq Y_F$ put $c_T=\sum_{J\subseteq T} b_J$. Its entry at $z$ is zero unless $T\subseteq P(z)$, since the subsets differing in an index outside $P(z)$ contribute equal terms. When $T\subseteq P(z)$, the entry is the coefficient of the monomial on $T$ in the multilinear Boolean polynomial for $f_z$. These vectors span exactly the same space: summing $c_T$ over nonempty $T\subseteq U$ gives $b_U$, since $b_\varnothing=0$ and a term indexed by a proper subset occurs an even number of times. Consequently make one incidence row for each $T$ of size at most $\max_z |P(z)|$, with entries given by this finite coefficient calculation. The bound is computable from the finite coordinate selection list. For a tuple presentation use separate row tags for the lengths and all orderings of the distinct members of $T$. These duplicate equations have the same kernel, including in characteristic two. Every nonzero row entry uses only coordinates of its column, as required in Theorem 10.1.

The row span on every $F$ is the obtainable space of sign changes, so the common orbit data are exactly the base diagram and the parities against that matrix's finite kernel. The nonlinear and linear constructions have isomorphic first readers $(S,s)$; after identifying those copies, the orbit partitions agree at every arity. The closed groups, their correct arity bounds and the basis conversion therefore agree as well. For the clique toggle in Theorem 9.4 a singleton edge can be toggled independently: the monomial in its two vertex bits has a separate coefficient row for that edge. This recovers the empty basis even though the uniform-step test gives a negative answer. ∎

### Finite group labels and noncommuting changes of coordinates

**Theorem 10.6.** Let the displayed labels on the columns $Z$ take values in a supplied finite group $P$. Let the private entries on $Y$ take values in a finite alphabet with a default value $0$. Keep the base, generic assignments and coordinate-selection rule of Theorem 10.1. For a supplied table $w_u(z)$ depending on the base type of $z$ and on the private assignment $u$ at $P(z)$, display $s(z)$ in one reader and $w_u(z)s(z)$ in the other. Then:

1. On every strong amalgamation base of Theorem 10.1, the exact least sufficient bound above the base arities is the least number of marks on which local membership determines a certain closed subgroup of $P^Z$, described below. If $P$ is nonabelian simple and all the one-column projections of this subgroup are $P$, then $\max(1,2d,\operatorname{arity}(S))$ suffices, on **every** such base.
2. On every relational free amalgamation base of Theorem 10.4, with or without its generic order, there is a terminating algorithm returning a bound, definitions in both readers, and a translation for all shared formulas, for **every** choice of $P$ and the tables. The proof allows arbitrarily many reader steps and uses no commutativity assumption on the label changes.

Here the elements of $P$ are displayed by their finitely many label predicates. Replacing $s$ by $w_us$ while retaining $u$ is a restriction-compatible bijection of the finite assignments; its inverse uses $w_u^{-1}$. Thus the finite age presentation and both homogeneity promises follow by the same extension argument as in Theorem 10.1.

**The group computed by the readers.** For finite $F\subset X$, write $Z_F,Y_F$ for the columns and private indices supported there. Put $f_u=w_u^{-1}w_0$ pointwise and let $L_F\le P^{Z_F}$ be generated by the restrictions of the $f_u$ for all assignments on $Y_F$. A step in the second reader from $u$ to $v$ changes $s$ by left multiplication by $w_v^{-1}w_u=f_v f_u^{-1}$. Steps in the first reader choose private assignments freely. Hence two diagrams with the same base diagram, identified on their listed points, are connected precisely when the pointwise difference $s_2s_1^{-1}$ lies in $L_F$. In particular this is a calculation with left multiplication even when $P$ is nonabelian.

Let $L$ be the closed subgroup of $P^Z$ generated by the global $f_u$. Every finite private assignment extends globally, so $L|_{Z_F}=L_F$. Define $B_k(L)$ to consist of all assignments whose restrictions to $Z_F$ belong to $L_F$ whenever $|F|\le k$. These are decreasing closed subgroups with intersection $L$. For $k$ at least 1 and the base arities, $H_k=H$ exactly when $B_k(L)=L$. Indeed, for a base automorphism $g$ apply the finite-orbit calculation to $s(gz)s(z)^{-1}$. Conversely, if $t\in B_k(L)\setminus L$, left multiplication by $t$ is a homeomorphism of the coloring space. The Baire argument of Theorem 10.1 gives a coloring $b$ for which $b$ and $tb$ are both generic. An isomorphism from the latter to the former gives $b(gz)b(z)^{-1}=t(z)$. In a copy with first coloring $b$, this is one permutation preserving every orbit through $k$ and violating a common orbit on a larger tuple. First-order quantifiers do not repair that failure.

**The simple-group bound.** A finite subdirect subgroup of $P^n$ for nonabelian simple $P$ is a product of diagonal copies of $P$ on disjoint blocks of coordinates, with possible automorphisms of $P$ in the identifications. For an induction proof, project off the last coordinate. The kernel in that coordinate is normal in $P$ by surjectivity, hence is $P$ or trivial. In the first case the last factor is independent. In the second case the group is the graph of a surjection from the projected product of diagonal factors to $P$. The images of those factors are commuting normal subgroups of $P$. Exactly one is nontrivial, since $P$ is nonabelian; its map is an automorphism. This proves the description, including its consequence that all constraints are detected on at most two coordinates. Apply it on every $Z_F$. Its single and paired coordinates together use at most $2d$ marks. This proves the bound in part 1 and the direct finite test of its projection hypothesis.

For the algorithm in part 2 use the ordered group $G$ of Theorem 10.4, adding the generic order for the calculation if necessary. Every pointwise stabilizer $G_C$ of finitely many names $C$ is extremely amenable, has computable tuple orbits, and has the one-point replacement connectivity proved there. We give the two algorithmic steps separately, since knowing the finite projections $L_F$ alone does not give a stopping test.

**Computing the assignments fixed by named-point stabilizers.** A $G_C$-fixed assignment on $Z$ is a finite table on the column orbits over $C$. We will compute exactly which such tables belong to $L$. Order private indices lexicographically using the ordered base. For a finite set $T$ of private indices with prescribed nondefault values, write $f_T$ for the change with just those values set. Use the order by size and then lexicographically on subsets. Define
$$
 c_T=\left(\prod_{J\subsetneq T} c_J\right)^{-1} f_T,
 \qquad c_\varnothing=1 ,
$$
with the inherited private values and the stated order in every product. Then $f_T=\prod_{J\subseteq T}c_J$. At a column $z$, $c_T(z)=1$ unless $T\subseteq P(z)$. To prove this, take an unused index $i\in T$. Inductively the proper-subset factors containing $i$ are trivial there. The others are exactly the ordered product for $T\setminus\{i\}$, which has the same $f$-value as $T$ at $z$. This argument uses no rearrangement of noncommuting factors. In particular $c_T$ can be nontrivial only on columns containing every mark used in $T$. The $c_T$ generate the same closed subgroup as the $f_u$, by these product identities and approximation by finite private assignments.

For each mark set $I$ of size at most $d$, keep a finite group $V_I$ of functions $Z\to P$, trivial off the columns containing $I$ and constant on column types over the ordered listing of $I$. Start it with the $c_T$ whose private indices use precisely $I$. These initial generators are finite tables: enumerate private indices on $I$, their subsets and their values. Close each $V_I$ under group operations and impose
$$
 [V_I,V_J]\ \subseteq\ V_{I\cup J}.
$$
For $|I\cup J|>d$ the commutator is already trivial. Otherwise it is a table over $I\cup J$ with the required support. Implement closure simultaneously on representatives of mark-set orbits, enumerating pair diagrams and transporting tables. There are finitely many orbits, finite table groups in each, and a strict addition at every changing iteration. At termination each individual table function belongs to $L$, since it was built from generators of $L$ by group operations.

The map from all choices $v_I\in V_I$ to an assignment
$$
 h(z)=\prod_{I\subseteq\operatorname{supp}(z)}v_I(z)
$$
in size-then-lexicographic order has image exactly $L$. Each finite restriction is a product of elements of $L$. For the converse, on $F$ take the subgroup generated by the restrictions of all $V_I$ with $I\subseteq F$. This is $L_F$: it contains all required generators by the expansion of $f_T$ and everything in it restricts from $L$. The factors of support size $>j$ generate a normal subgroup, by the commutator inclusion. Modulo this subgroup, distinct supports of size $j$ commute. Starting at size zero and collecting the remaining product in each successive quotient gives one factor per support, in the displayed order. Hence the image realizes every $L_F$. The coordinate formula is continuous on a compact product of finite sets, so the image is closed and is all of $L$.

The map is $G$-equivariant, since the order and the closure of the tables were equivariant. For a given $G_C$-fixed $h$ in its image the compact nonempty fiber is $G_C$-invariant. Extreme amenability gives a fixed choice of the $v_I$. Such choices are described by finite tables on the orbits of $I$ over $C$: its ordered listing fixes its points, and all table functions in $V_I$ are fixed by its point stabilizer. Enumerate these choices and check the product on one column per orbit over $C$. This decides membership of every fixed $h$, and hence computes the full finite set $L^{G_C}$, for any named tuple $C$.

**Recovering a support bound from the fixed assignments.** More generally let $L$ be any closed $G$-invariant subgroup of $P^Z$ for which all the sets $L^{G_C}$ are computable as just described. We prove that one can compute $k$ with $L=B_k(L)$. We may take tagged unions of tuple orbits. Finite projections of $L$ are computable from this information: the compact fiber of any realized pattern on $Z_F$ is invariant under $G_F$, hence contains a fixed assignment. The same fixed-fiber argument shows that the fixed tables of an equivariant compact group image are the images of the fixed tables. Tables for a kernel of a coordinate restriction or a pointwise group quotient are obtained by testing that its image is the identity.

First suppose $P$ has prime order $p$. Pair the compact product over $\mathbb F_p$ with the finite-vector space $V=\mathbb F_p^{(Z)}$ and put $K=L^\perp$. The following version of the recursion in Theorem 10.4 computes generators of $K$. At each node its target is $K_E=E^{-1}K$, where $E$ is the composition of the difference maps from that node back to $V$ (initially the identity). Its annihilator in the compact dual of the node's permutation module is $E^*L$. Indeed this image is compact, and a finite vector annihilates the image precisely when its $E$-image lies in $K$. A closed linear subspace of a product of finite fields is its double annihilator, by finite-dimensional separation on each finite projection. For the current named points $C$, the fixed part of this annihilator is $E^*(L^{G_C})$ by the compact-fiber argument. Consequently the **image of $K_E$ under orbit sums** is the annihilator of that finite set of tables in the orbit-sum space: a table on column orbits vanishes on those sums exactly if its associated fixed functional vanishes on $K_E$. Membership of a finite vector in $K_E$ is also decidable, by testing its $E$-image against the finite projection of $L$ on its support.

In the recursion compute this orbit-sum image at each node, enumerate members of $K_E$ until their sums span it, and recurse on the one-point differences using $ED$. When there are no unnamed entries the computation is finite. The proof in Theorem 10.4 applies verbatim to the two claims needed here: orbit sums inject the coinvariants of a submodule, and every $v-gv$ for $v\in K_E$ is generated by the one-point differences. Thus the enumerated lifts and recursive generators span $K_E$ under the current group. Taking the maximum support size of the resulting generators of $K$ (zero if empty) gives $L=B_k(L)$ by the pairing. This proof is effective even when the subgroup arrived as a kernel and was never presented by a matrix.

Here is the step for combining bounds. Take an equivariant homomorphism $\pi$ given by applying a finite-group quotient in each coordinate or projecting to a union of column orbits. Suppose bounds $k_1,k_2$ are known for $\pi(L)$ and $L\cap\ker\pi$, the latter on its kernel coordinates. For $k\ge k_1$, $\pi(B_k(L))=\pi(L)$ by the local constraints and inclusion of $L$. Therefore equality $B_k(L)=L$ is equivalent to equality of the kernels inside the two groups. Test whether $B_k(L)\cap\ker\pi$ has any restriction on at most $k_2$ marks forbidden by $L\cap\ker\pi$. Enumerate representatives of these finitely many mark diagrams $F$ and their forbidden patterns. If a pattern occurs, the compact fiber of witnesses in $B_k(L)\cap\ker\pi$ contains a $G_F$-fixed witness. Enumerate assignments constant on column orbits over $F$. Check the kernel and the forbidden pattern pointwise, and check $B_k(L)$ on the finitely many orbits over $F$ of additional lists of at most $k$ points. Thus this test terminates. Search increasing $k$ until all patterns are absent. For each individual pattern the nested compact sets of witnesses have empty intersection, since $\bigcap_k B_k(L)=L$. Each therefore becomes empty at a finite stage. Finitely many patterns suffice, proving that the search terminates and supplies the desired bound. Projecting to kernel coordinates in the restriction case simply omits the coordinates forced to be the identity.

It remains to specify the induction for a general finite group. First treat one transitive column orbit by induction on $|P|$. The trivial group is immediate. All one-column projections are the same computable subgroup $Q\le P$. If $Q<P$, use induction inside $Q^Z$ and take the maximum with $d$ to enforce the one-column restriction. If $Q=P$ and $P$ is simple, use the prime-order argument or the two-coordinate bound above. Otherwise choose a nontrivial proper normal subgroup $N$ of the finite group. Apply the induction to the image in $(P/N)^Z$ and the kernel in $N^Z$ and combine their bounds. Finally handle several column orbits by projecting to one of them, using the result just proved there and induction on the number of orbits for the kernel on the others. An empty column set needs no constraints. Every recursion uses computable fixed tables as shown above. Taking the maximum with 1 and the base arities now yields the Q45 basis by the finite component calculation and translation of Sections 1–2. ∎

The regular left action of the label group is essential to the difference test used here. For a label in a general finite group action, a pair of observed values can admit several transporters. Agreement of label diagrams would require a *simultaneous choice* of transporters on all columns. For example the natural action of $S_3$ on three letters has two transporters for any prescribed source and target letter. The subgroup test above takes a specified group element on each column. Arbitrary homogeneous readers need not even supply a common column set with such group labels.

### Recovering a basis when the transporter of a label is ambiguous

**Theorem 10.7 (finite witnesses for systems of cosets).** Use the ordered group $G$ on the relational free amalgamation base of Theorem 10.4. Variables are indexed by a finite tagged union $Z$ of definable tuple orbits. Each variable takes values in a finite group, constant on its orbit. A constraint index $i$ is another tagged tuple from a finite list of orbits. Its scope $S_i$ is a given finite list of distinct variables selected from its coordinates, and its template is a given subgroup $U_i$ of the product of their groups. All these data commute with $G$. For **arbitrary** right-hand sides, one left coset of $U_i$ at each index $i$, there is a computable $k$ depending only on the templates with the following property. The whole system has a solution if and only if it has a solution on each set of at most $k$ marks. A restriction to $F$ imposes the constraints whose *indices*, including all witness coordinates, are supported in $F$. No invariance of the right-hand sides is required.

**Proof.** Let $r$ bound the number of marks per constraint index. Empty scopes have trivial group and their allowed coset is the singleton empty assignment. In the proof one may temporarily produce an empty allowed set at an index; this is an immediate failure witnessed on that index. Increase bounds to cover these indices wherever this convention is used.

First consider the following induction step. Suppose each variable group has a specified projection to a quotient group with normal kernel, consistently on each orbit. Projections to the trivial group or identity projections are allowed. Assume the theorem for systems on the kernel variables and on the quotient variables with any supplied templates of this form. Variables with trivial group can be omitted, retaining all marks in constraint indices.

* For each index the *kernel* template is the intersection of $U_i$ with the product of the kernel groups on its scope. Compute a bound $j$ for these templates, increasing it to at least $r$. Indeed, for any fixed choice $t$ of pointwise lifts of a proposed quotient assignment, the allowed kernel variables $v$ satisfying $tv\in a_iU_i$ on the scope form either the empty set or a left coset of precisely this intersection: two solutions $v_0,v$ differ by $v_0^{-1}v\in U_i$.
* Make quotient templates indexed by the ordered listings of all finite sets $F$ of at most $j$ marks. Their scopes are all quotient variables on $F$. Solve the *homogeneous* original system on $F$ by finite enumeration, taking $U_i$ itself at every index supported there. Its solutions form a finite group. Its projection to the quotient variables on $F$ is the template subgroup. This construction involves finitely many orbit tables, including in the presence of extra index coordinates. For actual right-hand sides, the solution set on $F$ is either empty or a left coset of the homogeneous solution group, because the constraint restrictions are group homomorphisms. Its projection therefore gives an allowed coset for the new constraint. An empty solution set already witnesses failure on $F$.
* Compute a bound $b$ for these quotient templates. Take $k=\max(b,j)$. If the original system is soluble on every set of at most $k$ marks, the quotient system is soluble on every set of at most $b$: project a solution there, whose restriction satisfies each of the window constraints it contains. Hence it has a global solution. Choose arbitrary pointwise lifts $t$ of this one solution. On **every** set $F$ of at most $j$ marks the window constraint ensures that $t|_F$ differs by kernel elements from an actual solution on $F$. All the residual kernel constraints are nonempty, since $j\ge r$, and they are jointly soluble on each such $F$. The kernel bound supplies a global correction. Multiplying by $t$ gives a global original solution. The reverse implication is restriction.

For example, in $S_3$ impose both $y=x$ and $y=cxc^{-1}$ with $c$ a 3-cycle. Projecting the two constraints separately to the sign quotient allows both common parities. A global solution requires $x$ in the centralizer of $c$, so only the even parity lifts. Projecting the *solutions on a window* enforces exactly that restriction.

In particular this separates multiple variable orbits: project identically on one orbit and trivially on the others. The number of nontrivial variable orbits decreases in both subproblems. It suffices to prove the theorem for one orbit with constant group $P$, by induction on $|P|$. The trivial group needs no test. For nonsimple $P$, take any nontrivial proper normal subgroup and apply the preceding step with smaller variable groups on both sides.

If $P$ has prime order $p$, write the equations for one coset on each scope as a basis of the linear forms annihilating $U_i$, with specified scalar values. Choose the basis orders equivariantly using the ordered tuple indices. Make a column for each such form, indexed by the original index and a finite tag, in the map to $\mathbb F_p^{(Z)}$ sending it to the finite coefficient vector of the form. A system of assigned scalars is soluble precisely when the scalars annihilate the kernel of this map. In fact they then define a functional on its image, which extends to the whole vector space; its values on the coordinate vectors solve the system. The finite-field recursion of Theorem 10.4 computes orbit generators of the kernel. The maximum number of index marks in a generator supplies the desired bound: a solution on those marks enforces the dependency, and the same holds for every translate. The argument permits auxiliary index points not occurring in a coefficient vector.

It remains to treat nonabelian simple $P$. For a variable $z$ intersect the one-variable projections of all the incident templates at $z$, using $P$ for an empty intersection of templates. This gives a computable subgroup $J$, the same at every variable by transitivity. Computation uses representatives of incident constraint types over one $z$.

If $J<P$, intersect instead the incident **coset** projections at each $z$. An empty intersection is witnessed by at most $|P|$ indices, one excluding each possible value. Thus it suffices to consider nonempty intersections, which are cosets $t_zJ$. In fact at most $|P|$ indices suffice to enforce the full intersection at any one variable: take one excluding each value outside it. Choose representatives $t_z$ independently. Replacing each variable by $t_zv_z$ produces on its scope an empty set or a coset of $U_i\cap J^{S_i}$. Compute a bound $j\ge r$ for these reduced templates by induction on group order. Write $m(j)$ for the computable maximum number of variables on any $j$ or fewer marks. A valid original bound is
$$
 \max\bigl(1,\ r|P|+d,\ j + m(j)|P|r\bigr),
$$
where $d$ bounds the number of marks of a variable. For each test set on at most $j$ marks, add the indices enforcing the full intersection at every variable on it. Their marks fit within the displayed bound. An original solution on this enlarged set restricts to a solution on the test set with every variable in its prescribed $t_zJ$. This proves local solubility of the reduced system, including nonemptiness of its constraints, and the reduced bound gives global solubility.

If $J=P$, each template projects onto $P$ at each variable in its scope. By the simple-group calculation in Theorem 10.6 its subgroup is defined by pairs of coordinates related by automorphisms of $P$ within diagonal blocks. Each coset is therefore given by edge constraints $x_v=c\alpha(x_u)$, with a bijection of the finite value set prescribed on each directed edge; the reverse direction uses its inverse. The list of edges, including their witness indices and possible parallel edges, is fixed by the templates. The underlying adjacency relation is first-order definable in the ordered base. Its connected components have uniformly bounded, computable diameter $D$: iterate relational composition starting from equality and allowing one additional edge per stage, until the relation stabilizes on the finitely many orbits of variable pairs. For each component choose a root and, for each vertex, one path of length at most $D$ from the root. A chosen root value determines all vertex values along these paths. Each edge then restricts the allowed root values to a subset of $P$. If the component is insoluble, at most $|P|$ edges together exclude all root values. Those edges and the two paths to the endpoints of each involve at most $|P|(2D+1)$ edge indices. On the marks of these indices the equations are already insoluble: a solution there would propagate its root value along the same paths. Components with no edges are free. Thus $\max(1, r, r|P|(2D+1))$ is a bound. This completes both inductions. ∎

**Corollary 10.8.** Over the free amalgamation bases of Theorem 10.4, replace the generic labels $s(z)$ by colors in any finite set $V$. At each column, the other reader displays $w_u(z)\cdot s(z)$ for an arbitrary private-input table of **permutations of $V$**. One can still compute a finite basis, its two definitions and a uniform translation. Neither a distinguished group structure on $V$ nor uniqueness of the permutation taking one observed label to another is needed.

Take $P=\operatorname{Sym}(V)$ and compute the subgroup $L$ of global changes of permutation from the same private tables. The regular-label construction of Theorem 10.6 gives a bound $j$ for $L=B_j(L)$ independent of the observed colors. The actual reader steps on any $F$ now give the orbit of $s|_{Z_F}$ under $L_F$, by the same word calculation using the permutation action. Both readers are generic colorings over the base by the invertible change with $u$ retained.

Apply Theorem 10.7 on the base expanded by the source coloring $s$ and the generic order. This is again an ordered relational free amalgamation limit: use a predicate for each nondefault color, disjoint on each column and supported only on $Z$. A free amalgam gives the default color to every new mixed column and preserves both old colorings; the support or disjointness violations have bounded witnesses. If the base already includes its generic order, use the same order: ordering and adding free colors commute at the level of finite diagrams, with the support rule interpreted in that order. More explicitly, in the ordered case where eligibility for $Z$ depends on order, one may first attach a free color to **all** tuples of the chosen arity in the unordered base, add the generic order, and restrict to $Z$. Over any old colored diagram the unrestricted colors on ineligible tuples can be chosen freely. Thus the calculation can use this richer ordered free amalgamation expansion, in which the source data are definable and the required tuple orbits and ages are effective.

Use one $P$-valued variable $h(z)$ per column. On each window of at most $j$ marks require $h|_{Z_F}\in L_F$, encoded by a subgroup coset with identity representative. At $z$ require $h(z)\cdot s(z)=a(z)$, where $a$ is any target coloring. This is a coset of the point stabilizer of $s(z)$, a fixed template in the expanded base. All templates have the required bounded indices and are computable. Thus we obtain $k$, increased to include the base arities and 1, such that satisfying these constraints on every window of at most $k$ marks guarantees one global $h\in L$ taking $s$ to $a$.

For an actual permutation $g\in H_k$, the common base predicates imply $g\in\operatorname{Aut}(S)$. Put $a(z)=s(gz)$. At each small $F$, preservation of its common orbit supplies an element of $L_F$ matching these colors; it meets all constraints supported there, including the smaller subgroup windows. The global transporter therefore exists. On an arbitrary finite tuple its restriction is a valid sequence of reader changes for the color data. Hence $g\in H$ and Sections 1–2 return the requested output from $k$. In particular the witness bound is used on subsets of the **entire generic colored structure**. A finite substructure considered alone may need other marks to witness failure of extension to global symmetries. This distinction is required for a first-order basis. ∎

**A bound without free amalgamation for a simple group action.** Suppose the local permutations belong to a finite nonabelian simple group $P$ acting on $V$ and all one-column change projections are $P$. On any strong amalgamation base of Theorem 10.1, $k=\max(1,d|P|,\operatorname{arity}(S))$ suffices, even for quantifier-free translation. For a given finite base diagram the finite group $L_F$ is a product of twisted diagonal blocks by Theorem 10.6. Within each block fix one identification with $P$. To take the source colors to the target, each column permits a subset of the possible common block multipliers. If their intersection is empty, at most $|P|$ columns already exclude every multiplier. The projection of $L_F$ onto the retained coordinates is exactly the change group there, also after restricting to the union of their marks: private assignments on a smaller set extend to $F$. Thus the failure persists on at most $d|P|$ marks. Conversely the block choices are independent. This detects every tuple-orbit failure on a subtuple, which gives the quantifier-free translation by listing its local orbit requirements. For regular labels, the two-column bound of Theorem 10.6 is sharper.

### Two local readouts that each discard information

**Corollary 10.9.** Keep the common base, independently assigned private entries and free columns of Corollary 10.8. At a column $z$ give the ambient structure a fresh generic symbol $c(z)$ in a finite alphabet. Allow each reader to display an arbitrary function of this symbol and of the local private pattern $u|_{P(z)}$. Denote the two displayed alphabets by $D_A,D_B$. Suppose that for **each** base column type and each private pattern the range of each readout, as the fresh symbol varies, is its whole displayed alphabet. Alphabet sizes may depend on the base column type. There is a terminating Q45 basis construction for these inputs. Neither readout has to determine the fresh symbol or the other readout. Pointwise surjectivity here is a finite test on the supplied tables.

Fix a column type. For each allowable private pattern $p$, put an edge $(a,b)$ in a bipartite graph $E_p\subseteq D_A\times D_B$ if one fresh symbol produces that pair. Every vertex on each side has an incident edge. On a finite listed base diagram with point set $F$, form the bipartite graph whose two sides are the assignments of displayed colors on $Z_F$ in their respective alphabets. Its edges connect the two readouts that one ambient assignment realizes simultaneously. These edges are precisely the pairs for which *one* choice of all private entries on $F$ allows the corresponding $E_p$-edge at every column: the fresh symbols can then be chosen independently. Components of this bipartite graph are the common orbits for the given base diagram, since the fibers of either readout are the reader steps. Each reader over the base is a generic assignment of its displayed colors: extend the private entries arbitrarily and choose each fresh symbol on a new column to realize its single required value. The induced reader is therefore homogeneous.

Compute equivalences on the two local alphabets by starting with equality on each. Repeatedly, for every $p$ and two edges $(a,b),(a',b')$ of $E_p$, require $a\sim_A a'$ whenever $b\sim_B b'$, and $b\sim_B b'$ whenever $a\sim_A a'$. Take equivalence closure on each side after each round. This terminates. Every pair equated on either side can be substituted at **one** column of **any** displayed assignment in the same component, with every other displayed color on that side fixed. For the induction, suppose the rule uses an already permitted substitution $b\sim_B b'$. Extend the required pattern $p$ at the chosen column to a global private assignment on $F$. At each other column choose an incident second-side color for its given first-side color, using that private assignment. Travel across the graph, apply the second-side substitution at just the chosen column, and travel back with the same private assignment and all the other first-side colors as before. These two crossings exist by the edge condition. The reverse rule is symmetric and equivalence closure concatenates moves. This proves the substitution claim simultaneously for both sides at every round.

At stabilization each $E_p$ induces a bijection between the two sets of classes: it is total on both sides and the rules make it single-valued in both directions. Identify the second set with the first via the bijection at the default private pattern. The other patterns now act by permutations of a finite color set. On any $F$, projecting the assignment graph to these classes gives exactly the assignment graph of Corollary 10.8. Indeed each quotient edge can be lifted by choosing a representing $E_p$-edge separately at each column, with the same specified private assignment. Every vertex fiber of this projection lies in one original component by the single-column substitution just proved. Paths therefore lift up to moves within fibers. This gives equality of the induced common-component equivalences on the actual marks after passing to the class colors. These class colors are generic and are parameter-free readouts of the original displays. One can compute the bound using the permutation construction, and then apply Sections 1–2 to the original readers to return both definitions and the translation. Separate finite column types are handled by tags, or by taking the product of their permutation groups acting on their tagged color sets. ∎

The promise in Q45 does not force this pointwise range condition. For example let $u$ be a free unary bit and $c$ a free simple graph. Display $c(x,y)\lor (u(x)\land u(y))$ on distinct pairs in one reader and $c$ in the other. Both are Rado graphs: for the first readout one can take a fresh vertex with $u=0$ and independently prescribe all its incidences to the old points. At a pair of points both having $u=1$, the first readout is forced. The common language in this example is still equality: choosing just the endpoints of one edge as the private set allows the forced first value to bridge the two second-side colors there, with every other second-side color fixed. Thus a failed range test, even with identical homogeneous reader types, does not decide the general problem.

## 11. The full decision reduces to highly transitive readers

Fix any $t\ge1$ in advance. The original recognition and synthesis problem reduces effectively to instances where the ambient age has strong amalgamation and the ambient automorphisms are transitive on ordered lists of $t$ distinct marks. Both readers then have this transitivity as well. After a decidable check for a reader which already gives the answer, one can also require that neither reader group contain the stabilizer in $H$ of any finite tuple. This reduction retains the difficulty of arbitrary input pairs. In particular, handling highly transitive inputs at all arities would settle Q45.

Here and below a bound $k$ means that the common orbits through arity $k$ generate all common first-order relations, equivalently $H_k=H$. Nullary symbols can be evaluated once from the age and replaced by their fixed truth values.

**First construction.** Replace $X$ by $X\times\mathbb N$. Name equality of first coordinates by $E$ and pull the ambient and reader relations back along projection to $X$. Display $E$ in both readers. In a pulled-back formula, each old equality atom is evaluated using $E$. The new ambient age consists of equivalence relations with predicates constant on choices of representatives whose quotient is in the old age. This is effectively finitely bounded. The equivalence and representative conditions have bounded-size violations, and a quotient violation is witnessed on one representative per point of an original bound. Homogeneity follows by extending a partial isomorphism on the quotient and then extending the partial bijections of the infinite fibers. The same proof applies to each reader. To strongly amalgamate finite structures, amalgamate their quotients using the original age promise. In each resulting fiber retain distinct marks for all the old points outside the common part, even when the quotient amalgam identifies classes.

The group of each new reader contains every fiberwise permutation and induces its old reader group on the quotient. A common tuple orbit records its equality pattern on actual marks and the original common orbit of its projected tuple. Indeed, any finite product of reader automorphisms on the quotient lifts, and a fiberwise permutation adjusts the resulting tuple whenever the actual equality patterns agree. Conversely projection preserves each reader step. Thus, for $k\ge2$, the new $H_k$ consists of precisely the permutations preserving $E$ whose induced quotient permutation belongs to the original $H_k$. Every quotient permutation lifts. It follows that each bound $k\ge2$ is correct for one instance exactly when it is correct for the other.

**Second construction.** Now start with an ambient structure $S$ whose age has strong amalgamation. For each $d$-ary ambient symbol $R$ use a $(d+1)$-ary symbol $\widehat R$. On a finite set $U$, every $p\in U$ specifies an independent structure on $U\setminus\{p\}$, called the *link at* $p$. Interpret $\widehat R(p,x)$ as $R(x)$ in that link when $p$ does not occur in $x$, and as false otherwise. Permit precisely those finite structures in which each link belongs to the age of $S$. The finite bounds enforce the convention on repeated points and exclude a root together with a forbidden pattern in its link. One can enumerate every violation on sets up to the largest of the new arities and the old forbidden sizes plus one.

This age strongly amalgamates. For each root in the common part use strong amalgamation on its two links and restrict to the union of the two labeled carriers. For a root belonging to only one side, its given link can be extended to the union using the infinitude of $S$. Choices at different roots are independent. The class is hereditary, contains arbitrarily large structures, and has joint embedding by the same construction over the empty set. Its countable homogeneous limit is the new ambient structure. Each link in it is a copy of $S$. In fact a one-point extension prescribed in one link can be combined with arbitrary allowed extensions of all the other links on the same finite set and realized in the limit.

For each primitive of a reader display its defining formula evaluated in a link, with the root as an additional argument and the same repeated-point convention. This is still quantifier-free. The resulting reader has the extension property for finite systems of independent links from its own age in the original problem. To see this, start with an actual finite ambient system and a proposed extension of its reader data. At an old root realize the desired reader extension over the actual old link in a copy of $S$, using the original reader's homogeneity. Taking the induced $S$-diagram gives an ambient lift extending the old one. At each new root realize the whole requested finite reader link and take its $S$-diagram. Assemble these independent lifts and apply ambient homogeneity and universality. This proves both reader promises.

**Lemma 11.1.** On $n$ distinct marks, a common orbit in the new instance records exactly one original common $(n-1)$-orbit per root, evaluated on the other $n-1$ marks in their tuple order.

Indeed, any reader step projects to such a step in every link. Conversely, fix a link and take a path between its two ambient diagrams in the original component graph, holding all other link diagrams fixed. Every intermediate system is allowed, and each successive pair agrees in the required reader at *every* root. Concatenating these paths over the roots gives the claimed product of components. For $n=1$ the link diagram is empty. For repeated entries first record the equality pattern and list the distinct marks.

**Theorem 11.2.** For every $k\ge1$, $k+1$ is a bound in the new instance exactly when $k$ is a bound in the original instance.

If $k$ works, display in every link the original common orbit predicates through arity $k$. These are common by the reader definitions. An original orbit definition in this vocabulary can be evaluated at a root by restricting every quantified variable to marks different from that root. Its link is a copy of $S$, so the formula evaluates correctly even with quantifiers. Lemma 11.1 expresses every new orbit as a conjunction of these link formulas with its equality pattern. All the primitives used have arity at most $k+1$.

For the converse choose $g\in H_k\setminus H$ of the original instance. On a countable set $Y$ with distinguished $p$, fix a copy $S_1$ of $S$ on $Y\setminus\{p\}$ and identify $g$ with the corresponding permutation of that set. At $p$ prescribe $S_1$ in one system and its pullback $S_2=g^*S_1$ in a second system. These two links agree pointwise on the original common orbit labels through arity $k$ and differ on a label at some finite arity.

We can make both full systems copies of the new homogeneous limit, with *identical* ambient links at every $q\ne p$. Here are the simultaneous extension details. Maintain the shared finite diagrams at roots other than $p$ on a finite set $F$ containing $p$. To satisfy a one-point extension over $U\subseteq F$ for system $i$, choose a fresh point $w$ realizing its required type in $S_i$ over $U\setminus\{p\}$ if $p\in U$. Strong amalgamation gives arbitrarily many such realizations by amalgamating disjoint copies of that extension over its base. If $p\notin U$ choose any fresh point. For each $q\in U$ other than $p$, strongly amalgamate the old link on $F\setminus\{q\}$ with the requested extension on $(U\setminus\{q\})\cup\{w\}$. Use the resulting diagram in both systems. At other old roots different from $p$ extend their link by one arbitrary point. At $w$ extend the requested link on $U$ to $F$. The two links at $p$ were already fixed on the whole set. By alternating all countably many extension requirements for the two systems and including all marks of $Y$, we obtain the claimed copies. The construction can start with any allowed finite diagram away from $p$.

By Lemma 11.1 the two systems give identical common orbit labels on every tuple of length at most $k+1$. On a tuple consisting of $p$ and the entries of a distinguishing tuple in its link, they give different labels. An ambient isomorphism from the first system to the second transports all orbit labels. Viewed as a permutation of $Y$, it therefore preserves every low-arity label of the first system and fails to preserve some full orbit label there. This witnesses failure of the proposed bound in the presence of arbitrary first-order quantification. ∎

**Obtaining the promised subclass and recovering the answer.** If all injective $u$-tuples have the same ambient diagram, all injective $(u+1)$-tuples in the link construction have the same diagram, by independence and the definition of the rooted predicates. Start with $u=0$ and iterate the second construction $t$ times after the first. Each new ambient age still has strong amalgamation. By homogeneity the final ambient group is $t$-transitive. A negative answer transfers back through every step. Given a finite basis on the final instance, take its maximum arity, increasing it to at least 2 before each inverse link step. Subtract one at each such step by Theorem 11.2. At the inverse fiber step increase the bound to at least 2. Computing the original orbit predicates through the resulting bound supplies the required two definitions and translation by Sections 1 and 2. An empty output basis can start this calculation at bound 1.

Finally, if all primitives of one original reader are common, that reader is already a basis. Section 1 decides this case. Otherwise each reader $D$ has some $g\in H\setminus\operatorname{Aut}(D)$, and the same proper containment holds after the fiber construction by lifting $g$. In a link step use this $g$ in the simultaneous construction. All common labels in the two systems now agree at *every* arity, and the $D$-relations differ at $p$. For any prescribed finite anchor diagram away from $p$, the two systems agree on that diagram, so homogeneity gives an ambient isomorphism between them fixing the anchor pointwise. It belongs to the new common group and changes the rooted $D$-structure. Every finite anchor type can be used in this argument by placing $p$ outside it. Consequently neither new reader group is open in the common group, and the strict containments persist at the next step. This gives the claimed reduction also with both reader groups of infinite index.

As a check on the arity shift, the example in Section 4 already has strong amalgamation and least maximum basis arity $m-1$, for odd $m\ge5$. After $t$ link steps its least maximum basis arity is exactly $m-1+t$, by applying both directions of Theorem 11.2 at each step. Its readers have maximum primitive arity $2+t$ and the ambient group is $t$-transitive. Thus even within this transitive class the arity of a reader primitive gives no bound on basis arity independent of the rest of the input.

### Two aligned copies of one homogeneous reader suffice

**Theorem 11.3.** The full Q45 decision and synthesis problem is effectively equivalent to the following one-generator problem. The input is a finitely bounded homogeneous ambient structure, a single homogeneous quantifier-free reader $D$, and a parameter-free definable fixed-point-free involution $f$ given by its graph. The target group is $L=\overline{\langle\operatorname{Aut}(D),f\rangle}$. Decide finite relatedness of $L$ and, on success, give an arity bound for relations defining $L$. Even in Q45 itself one can require the two readers to be isomorphic structures in the same signature, with such a specified involution taking one to the other.

**From a pair to one involution.** Take two labeled copies of the original mark set. In the ambient structure on $X\times\{0,1\}$ display the layer labels, equality of projections to $X$, and the pullbacks of the original ambient relations along projection. A finite structure belongs to the new age exactly when the layers partition it, projection equality is an equivalence with at most one mark per layer in each class, and the pullbacks descend to an allowed quotient diagram. Each failure has a computable finite witness by the same bound argument as in the first construction of Section 11. Any partial isomorphism induces a base partial isomorphism on the quotient; extend that and use it in both layers. This proves homogeneity. The involution $f(x,i)=(x,1-i)$ has a quantifier-free graph given by distinct marks with equal projections.

Let $D$ name both layers, display $A$ on layer zero and $B$ on layer one, using disjoint predicate names and making each predicate false off its prescribed layer. A partial isomorphism of $D$ extends by the two independent homogeneity promises. After evaluating nullary symbols separately, these reader definitions are quantifier-free. Under the aligned identifications of the layers with $X$, the groups of $D$ and its transported copy $fD$ are $G_A\times G_B$ and $G_B\times G_A$, where $G_A=\operatorname{Aut}(A)$ and $G_B=\operatorname{Aut}(B)$. The transported reader also has explicit quantifier-free definitions, obtained by exchanging the two layer guards. The closed join of these groups is $J=H\times H$ because each coordinate group can act independently. Adjoining $f$ gives $L=J\cup Jf$.

For $k\ge2$, the permutations preserving every $L$-orbit through arity $k$ are exactly $(H_k\times H_k)\cup(H_k\times H_k)f$. Indeed, the same-layer relation is a union of pair orbits, so such a permutation fixes the layers or exchanges them. Compose with $f$ in the second case. On each individual layer the surviving permutation preserves the original $H$-orbit of every tuple of length at most $k$, because a layer-preserving image of a nonempty single-layer tuple cannot come from $Jf$. Conversely, for any tuple of length at most $k$, its two layer subsequences can be matched by two independent elements of $H$. This gives the formula. With $J$ in place of $L$ the same proof just uses the named layers and yields $H_k\times H_k$. Thus a bound $k\ge2$ for either transformed problem is a bound for the original, and conversely. This transfers negative decisions and recovers the two original definitions and translations on success.

**From one involution to a pair.** On the supplied ambient structure construct the Q45 pair $D,fD$. The graph of $f$ gives first-order definitions of the transported primitives. They have effective quantifier-free equivalents by computing their truth on all ambient diagrams of the requisite arity. The two readers are isomorphic by construction. Put $J=\overline{\langle\operatorname{Aut}(D),f\operatorname{Aut}(D)f^{-1}\rangle}$. Conjugation by $f$ normalizes $J$, so $L=J\cup fJ$ is closed. The $L$-orbits can be computed by taking each $J$-orbit together with its $f$-image.

If $J$ has bound $k\ge1$, then $2k$ is a bound for $L$. For $g\notin L$, each of $g$ and $f^{-1}g$ fails to preserve a $J$-orbit on some tuple of length at most $k$. Concatenate these two witness tuples. Neither $g$ nor $f^{-1}g$ can agree on that concatenation with a member of $J$, so $g$ takes it outside its $L$-orbit. Conversely, if $L$ has a finite basis, so does $J$. This is immediate when $J=L$. Otherwise $J$ is a closed subgroup of index two, hence open in $L$. Choose a finite tuple $a$ with $L_{(a)}\subseteq J$. Adding the single orbit $Ja$ to an $L$-basis gives group exactly $J$: an element of $L$ preserving that orbit sends $a$ to $ja$ for some $j\in J$ and differs from $j$ by a member of $L_{(a)}$. The converse is needed only for transferring a negative decision. In the positive branch the explicit $2k$ bound avoids any need to decide whether $f\in J$. This finishes both effective reductions. ∎

### One fixed common graph and unary predicates suffice

**Theorem 11.4.** Unrestricted Q45 is effectively equivalent to its restriction to inputs with a displayed common Rado graph $R$ on the marks and the following property. Each of the ambient structure and the two readers is first-order interdefinable on these marks with $R$ and **one unary predicate**. The reduction supplies these three unary definitions, and they can be nested $P_{D_A}\subseteq P_{D_B}\subseteq P_S$. The finite homogeneous presentations supplied as input can contain higher-arity relations. The simple presentations by the graph and unary predicates need not themselves be homogeneous.

**Encoding the readers.** First use the infinite-fiber construction at the beginning of Section 11. Denote its ambient structure by $S$ on $V$, its readers by $D_A,D_B$, and their closed join by $J$. Its age has strong amalgamation. Bounds at least 2 transfer in both directions across this first operation. Choose $d$ to be the maximum of 1 and all primitive arities at this stage. Evaluate nullary symbols separately.

Build a set of marks $U(V)$ from the following disjoint tagged copies. It contains $V$ itself. For every $1\le j\le d$ and every $\bar v\in V^j$ it contains a tuple mark $t_j(\bar v)$ and $j$ further marks $p_{ji}(\bar v)$, one per coordinate. Repetitions in $\bar v$ are allowed. On $U(V)$ put just the graph edges
$$
 t_j(\bar v)\ {-}\ p_{ji}(\bar v)\ {-}\ v_i \qquad (1\le i\le j).
$$
The coordinates of a tuple mark can be read from this incidence graph when its sorts are named. Its unique neighbor of tag $p_{ji}$ has exactly one neighbor of tag $V$. For each primitive symbol $Q$ of each of the three structures (use disjoint indices), add a record mark $u_Q(\bar v)$ for every tuple of its arity $j$, adjacent to $t_j(\bar v)$.

To encode every tag and every reader bit by a single unary predicate, add a fixed finite graph of markers with at least one vertex per tag, including the record tags. Choose a rigid graph all of whose vertices lie in triangles. For example take the complement of a tree with one vertex of degree three and branches of distinct lengths $1,2,l$, choosing $l\ge5$ sufficiently large. The tree is rigid. Each vertex has at least three other vertices outside its tree neighborhood, two of which are nonadjacent in the tree, so its complement has the required triangles. Assign a different marker to each tag. Join every nonmarker to the marker of its tag and to no other marker. Here $U(V)$ denotes the enlarged core including the markers. The only triangles in the core are inside the marker graph. Indeed, the ordinary incidence-and-record graph is bipartite, and the endpoints of every ordinary edge have different tags.

For $D=S,D_A,D_B$ define $P_D$ to contain the markers, all the original point, tuple and coordinate marks, and those of its own records $u_Q(\bar v)$ for which $D\models Q(\bar v)$. Additionally select every record indexed by an earlier structure in the list $D_A,D_B,S$, and leave all later records unselected. This gives the stated nesting while each reader can distinguish its own record tags. The construction of the graph thus far is independent of these truth values.

Add a disjoint countably infinite sort $W$. Choose a generic simple graph on $W$ and generic adjacency bits between $W$ and every mark of $U(V)$. More precisely, on the two sorts $V,W$ take the Fraïssé limit with $S$ on $V$, an arbitrary simple graph on $W$, and arbitrary bits $L_e(w,\bar v)$ for each tag $e$ of $U(V)$, using the coordinate length of that tag ($1$ for $V$, zero for each individually tagged marker). These finite structures strongly amalgamate by strongly amalgamating their $V$-parts, keeping their new $W$ points distinct and filling fresh bits freely. Bounds on $S$, the sort conventions and the graph axioms give an effective finite presentation. For either reader replace $S$ on $V$ by $D_A$ or $D_B$ and keep the same bits. Its finite extension property follows by lifting the prescribed reader data on $V$ over the actual old $S$-diagram using reader homogeneity, then prescribing the requested bits. In particular both two-sorted readers are homogeneous. On the final carrier $Z=U(V)\cup W$ let $R$ combine all core edges with these new edges. For any disjoint finite sets of marks a fresh $w$ can be joined to exactly the requested ones, by the two-sorted extension property applied to their coordinates and their $W$ points. This is the Rado graph extension property and determines its countably infinite isomorphism type by back-and-forth.

Put all $W$ marks outside every $P_D$. From $(Z;R,P_D)$ one recovers $W$ as the unselected points with at least three selected neighbors. An unselected record has just two selected neighbors, its marker and its tuple mark. Every $w\in W$ has arbitrarily many neighbors in $V$ by the extension property. The markers are exactly the points in triangles of the selected induced graph. They are individually definable by the finite rigid graph they induce. Each remaining core point has a unique marker neighbor, giving its tag, and the incidence edges now recover all coordinates, including the tuple associated to each record. Reading $P_D$ on a record recovers its corresponding $D$-primitive on $V$. Thus automorphisms preserve each tag and act coordinatewise on every positive-length core sort.

**Producing the promised finite input.** For each nonmarker in the core use its tag and its coordinate list padded to length $d$ by its first coordinate. Markers have no slots and their individual tags are singletons. Display the tags, $R$, and equality tests between any two coordinate slots on core marks. Display each base primitive of $S$ on all selections of slots from its respective argument marks. Likewise display the graph on $W$ and each $L_e$ on a $W$ mark and all appropriate selections of core slots. Guard each test by its sorts. For each reader use its own $V$-primitives in this description. Its original quantifier-free definitions on $S$ translate by slot substitution, including coordinate equality. The unary predicate $P_D$ can be displayed by the same substitution on the record marks and the specified sort tests. Thus both new readers have computable quantifier-free definitions in the new ambient presentation.

A finite diagram of this presentation records exactly the tags, the $W$ points, and the full two-sorted diagram on the represented coordinates and $W$ points. A partial isomorphism induces a partial isomorphism on these underlying points. Homogeneity on the two sorts extends it, inducing the required automorphism on $Z$. This argument applies to the ambient structure and to each reader. On the whole carrier every $V$ coordinate is also an actual mark of tag $V$. From $R,P_D$ the reconstruction above recovers every sort and coordinate, every $D$-primitive on $V$, and each $L_e$ by adjacency to its coded mark. This gives the claimed interdefinitions even for quantified formulas. The need for the extra displayed relations is visible on singletons. Coordinate marks $p_{21}(v,v)$ and $p_{21}(v,v')$ for distinct $v,v'$ have the same unary value, but no graph-and-predicate automorphism can interchange them because their decoded tuples have different equality patterns.

Here is an explicit way to supply the **completed** forbidden list. On a proposed finite diagram check the tags and guards, uniqueness for each marker tag, the equivalence of all occupied coordinate slots under the displayed equality, the padding convention, and the rule that two core marks with the same tag and coordinates coincide. On the slot equivalence classes check that the displayed tests give well-defined base relations and bit tables, and that their $S$-diagram avoids the old bounds. Check the simple graph on $W$ and check $R$ and the unary predicates against the decoded data. These conditions suffice, since an accepted finite diagram is realized by embedding the reconstructed two-sorted diagram and taking its indicated coded marks. If $b$ bounds the old forbidden sizes for $S$, every failure uses at most $\max(3,2d+2,b)$ marks. For example, inconsistency between two entries of a $j$-coordinate table uses at most $2j$ core marks and one $W$ mark, and a forbidden $S$-diagram needs one slot representative per forbidden point. Checking the incidence and the bit on an actual pair needs only its endpoints. Enumerating rejected structures up to the displayed bound gives the finite list.

**Full common orbits.** Write $J'$ for the new closed join. On a finite listing in $Z$ record its tags and equality, its $W$-graph, and the entire random bit table between its $W$ points and all core marks on its represented $V$ coordinates, including all zero-coordinate markers. Also record the $J$-orbit of the ordered list of those coordinates (including any coordinate repetitions). This data is exactly the $J'$-orbit. Each reader step respects it, with the old reader acting on the coordinates. Conversely take a path of old reader steps between coordinate diagrams in one $J$-orbit. Carry the very same $W$ diagram and bit table through the path. Their domains depend only on equality of coordinates and tags. Every intermediate diagram is realized by freeness of the bits, and consecutive diagrams agree in that step's new reader, so homogeneity realizes the step. This proves the orbit calculation, including on listings containing only $V$ marks.

If $k$ is a bound for $J$, then $\max(2,k)$ is a bound for $J'$. A permutation preserving the new orbits through this arity preserves $R$ and every tag. It therefore acts coordinatewise on the core. On the actual $V$ marks it preserves the old orbits through $k$, so that action belongs to $J$. Its preservation of $R$ preserves all the random bits in the orbit calculation. Hence it preserves every new orbit.

Conversely, if $m\ge1$ is a bound for $J'$, then $k=\max(2,dm)$ is a bound for $J$. Suppose $f\in J_k\setminus J$. On the same set $V$ use the two ambient copies $S_1=S$ and $S_2=f^*S$, with their induced readers. Their common labels through $k$ agree pointwise, and some longer label differs. We can choose **the same** bits on $W$ and $W\times U(V)$ for both copies so that each two-sorted expansion is generic. For either copy the one-point extension requirements are countably many open dense conditions on the product of bit spaces. For a new $W$ point one can always use a point outside a given finite bit prescription. For a new $V$ point strong amalgamation gives infinitely many realizations of the requested one-point type over the old coordinates. Choose one outside the prescription's coordinate support. All bits involving that new point can then be assigned as required. In each case first complete the bits on the old finite diagram, with a requirement already satisfied if its antecedent fails. The Baire category theorem gives a common assignment meeting the requirements for both copies.

The resulting structures on $Z$ are isomorphic. In the identity alignment their random bits and codes agree. Each listing of length at most $m$ uses at most $dm$ distinct $V$ points, so its new orbit labels agree between the two copies by the orbit calculation and the choice of $f$. Some longer listing entirely inside $V$ has different labels. An isomorphism from the first copy to the second transports every label and is onto. Viewed on the single carrier it therefore preserves the first copy's labels through $m$ and fails to preserve some full orbit label, contradicting that $m$ was a bound. This argument accounts for first-order quantification over all the auxiliary marks.

These two implications transfer negative decisions. On a positive answer use the returned maximum arity (at least 1), multiply by $d$, and increase to at least 2 to recover an original bound, including the inverse infinite-fiber step. Sections 1 and 2 then return both original definitions and translate shared queries. The opposite reduction simply uses a Q45 solver on the restricted instances. ∎

### When the unary colors are freely assigned

**Proposition 11.5.** Suppose the ambient structure is the Rado graph with $t\ge1$ named colors forming a partition, with every assignment of colors to a finite graph allowed. If the graph is common, any two promised readers have a basis of maximum arity at most $\max(2,t-1)$. More generally the group argument applies whenever the closed join $H$ contains the automorphisms of this freely colored graph and is contained in the graph automorphism group.

Write $G_0$ for the color-preserving graph automorphisms. Call two colors equivalent if changing just the color of one distinguished vertex in *any* finite colored graph leaves its labeled tuple in the same $H$-orbit. All finite recolorings in this definition are realized, and $G_0$ is transitive on realizations of each colored diagram. This makes the condition an equivalence, by composing comparisons with the same finite diagram. By changing one color at a time, any graph permutation preserving each union of equivalent colors belongs to $H$ by closure.

Every $h\in H$ permutes these unions. To prove this, take distinct $x,y$ of equivalent colors. Fix any finite colored test context and its prescribed adjacencies to the distinguished vertex. Realize the remaining vertices with those colors, with the prescribed graph among them, and with the required adjacencies simultaneously to both $hx$ and $hy$. This uses the freely colored graph extension property. Pull the context back by $h$. The uncolored graphs over $x$ and $y$ now agree and the other colors are identical. The definition supplies an element of $H$ moving $x$ to $y$ and fixing the pulled-back context. Conjugating it by $h$ passes the prescribed test for the colors of $hx,hy$. All tests were arbitrary, and the inverse argument applies to $h^{-1}$. This proves the claim.

The resulting equivalence on marks is binary and common. With $q\le t$ blocks, the action of $H$ on their set is a subgroup of $\operatorname{Sym}(q)$. A permutation preserving all common orbits through $\max(2,q-1)$ preserves the graph and block equivalence. On a tuple listing representatives of $q-1$ blocks it agrees with an element of $H$, which determines its permutation on all blocks, also when $q=1$. Their quotient fixes each block and hence belongs to $H$ by the preceding one-at-a-time argument. This gives the bound and the effective output via Sections 1 and 2.

In particular, if either reader is interdefinable with the graph and a single freely assigned unary predicate $P$, and the graph is common, there are just three possible common groups. With two separate blocks the induced group either fixes both colors or exchanges them. With one block it is the full graph group. Test $P$ for commonness, then test the binary relation saying that two marks agree on $P$. The graph together with the first passing relation gives a basis, and the graph alone suffices if both tests fail.

For the literal graph-and-unary ambient signature, the free-color hypothesis is decidable from the finished list: compare its age with the class of all finite simple graphs partitioned into the given colors, by checking the forbidden diagrams of each presentation against the other. Graph commonness is the arity-two test. In Theorem 11.4 a single unary predicate can encode coordinates and incidence. Indeed, applying that reduction to the finite even grids of Theorem 6.1 leaves $d$ fixed while the minimum original basis arity is $n^2-1$. A new basis of arity $m$ would give an original bound $\max(2,dm)$, so these common Rado graph instances still have unbounded minimum basis arity even with the fixed graph-and-one-predicate signature up to interdefinition. ∎

### A reduction on every input to partial bijections at the largest support size

**Theorem 11.6.** Let $r$ be the maximum of 1, the largest forbidden size and the arities in the ambient and the two displayed signatures of any promised input. One can effectively replace the two readers, on the same ambient structure, by two homogeneous quantifier-free readers with exactly the same common tuple orbits at every arity, having the following property. On any fixed labeled $r$-point set, specify all ambient data on its proper subsets. Among ambient completions of this boundary, the simultaneous full readouts of the new readers form the graph of a **partial bijection** between their sets of $r$-diagrams. Both its domain and its range may depend on the boundary. The reduction also recovers the definitions in the original readers and the formula translation from any solution for the new pair.

Work on sets of distinct marks; equality patterns recover repeated coordinates. Encode all entries of a given relational diagram by grouping them according to their *exact* set of distinct arguments, retaining the argument order and repetitions inside each such part. Nullary entries are fixed by the input theory. On the labeled points $1,\ldots,r$ take the finite sets of realized complete $A$- and $B$-diagrams as the two alphabets. For each realized ambient boundary $p$ put an edge $(a,b)$ in $E_p$ exactly when an ambient completion on those points gives these two reader diagrams. Every diagram occurring on a given side of $E_p$ has that side's prescribed diagram on every proper subset, since both readers are quantifier-free. A key independence is that **replacing the exact $r$-support entries on one $r$-set by another valid completion of the same ambient boundary preserves admissibility of the whole finite diagram**. A newly violated forbidden bound would have to contain all $r$ points and hence be contained in that very $r$-set. For the same reason reader entries change only on that exact support.

Starting with equality, compute the two equivalence closures of Corollary 10.9 on these diagram alphabets, using *every* $E_p$, even ones with missing vertices. Equating two diagrams on one side preserves their readouts on proper subsets. The calculation commutes with every permutation of the $r$ labels, since it uses all reindexed boundaries. At the fixed point each individual $E_p$ induces a partial bijection on classes by the two closure rules. The new reader on either side records its full old diagrams on fewer than $r$ distinct marks and its computed class on each ordered listing of $r$ distinct marks. This is a finite quantifier-free vocabulary. Reindexing equivariance ensures that one class on a listing specifies the classes on all other listings of the same set.

To prove that these substitutions are valid globally, consider the finite bipartite graph for an arbitrary labeled set $F$: vertices on each side are the **realized** displayed diagrams, and each ambient realization provides an edge. Its components are the common orbits by the two homogeneity promises. We show inductively that every substitution so far equated at an $r$-set $I$ can be made in a single displayed diagram on $F$, fixing its entries on all other exact supports, and the new diagram is realized and in the same component. For example suppose $(a,b),(a',b')\in E_p$ and the substitution $b\sim_B b'$ already has this property. Start with a realized first-side diagram on $F$ having $a$ on $I$. Choose the specific ambient completion on $I$ giving $(a,b)$ over $p$. **Homogeneity of the first reader** realizes the entire starting first-side diagram over this prescribed copy of $I$: take a realization of that diagram and use a first-reader automorphism carrying its listing of $I$ to the prescribed listing. Pull back the ambient diagram there to $F$. Its second-side diagram has $b$ on $I$. By induction we can reach that same second-side diagram with $b'$ on $I$. Now take the ambient diagram just pulled back and replace its top entries on $I$ by the completion giving $(a',b')$ over $p$. By independence this is an actual edge whose second endpoint is precisely the diagram reached, and whose first endpoint changes only the desired $a$ to $a'$. The two first endpoints are therefore connected. The reverse rule uses second-reader homogeneity, and equivalence closure composes the substitutions. This proves the induction. It uses no assumption that arbitrary private data can coexist with arbitrary displayed colors.

The projection from each original bipartite graph onto its new readout graph is surjective on edges, because both graphs use the same ambient diagrams. Any two vertices on the same side with equal new readouts differ by a sequence of the substitutions just proved, one $r$-set at a time. Each vertex fiber is therefore connected in the original graph in the sense of lying within one component. Lifting a path edge by edge now proves that the component relation on the underlying ambient diagrams is identical before and after projection.

Each new reader is homogeneous in its displayed signature. For a finite partial isomorphism, the source and target listings have identical new diagrams. To extend the map by one source point, take its full original reader diagram together with the source listing. On the old $r$-subsets substitute the target's original labels, keeping all other exact supports fixed. The induction proved that the resulting extended diagram is realizable. Its restriction to the old points equals the target's full original diagram, so original-reader homogeneity realizes it over the actual target. The new diagrams still agree on the extended listings. Applying the same construction in the reverse direction gives back-and-forth. This verifies the input promises for the reduced pair and makes the component comparison applicable to their full first-order languages. From a finite basis for that pair one can substitute the displayed definitions or use its maximum arity in Sections 1–2 on the original input. Equality of all common orbits transfers a negative decision as well. ∎

For an explicit surviving partial bijection, color each unordered pair freely with one of $0,1,2$ and assign an independent private unary bit. At a pair where both bits are 1 let the respective readouts be $0$ and $1$, regardless of the fresh color. On all other pairs both display the fresh color. Each reader is a homogeneous generic three-color graph: choose bit 0 at a new point and freely prescribe all its colors to old points. The two local edge tables are the full identity and the single pair $(0,1)$; the equivalence-closure procedure leaves all three labels distinct. Nevertheless the common basis is the binary predicate for color 2. This predicate agrees in the two displays. On any listing, to connect first-side color 0 to color 1 at one pair, take just its endpoints as the private set and cross to the second side, then take the empty private set and cross back. Other pair colors are unchanged. The reverse path changes 1 to 0. This describes every tuple component. Completing the partial table by the cycle $0\mapsto1\mapsto2\mapsto0$ would also permit changing color 2 at a single pair and would give the wrong common language. Thus Theorem 11.6 applies without the conditional surjectivity assumption of Corollary 10.9, but a general method must still account for allowed domains, compatibility of the lower ambient data and reader paths of unbounded length. When $r$ comes solely from the forbidden list, the boundary can already contain every ambient relation entry; the remaining restriction can then reside entirely in which boundaries are realizable.

### Extracting the permitted changes from two generic uniform colorings

**Theorem 11.7.** Suppose each reader displays a single finite-valued color on every unordered $d$-element set, for the same $d\ge2$, and has no other data beyond these colors and equality. The palettes may differ. This description can equally be given by named predicates for the colors, with their symmetry, partition and repetition conventions. Suppose that each reader realizes **every** finite coloring in its own palette. Given a Q45 input of this form whose ambient age freely amalgamates, one can compute a finite common basis, its definitions in the original readers and a translation for all shared queries. The ambient signature and forbidden sizes are arbitrary. In particular the simultaneous color pairs can depend on hidden relations of *any* arity and can have missing values conditional on the hidden data. No local change-of-color presentation is supplied. There is a finite test for the hypotheses on the displays and for genericity in this free amalgamation case. The algorithm also works on any promised ambient age for which the two finite table tests below succeed.

The assumption on the displays concerns their displayed signatures or explicitly given interdefinitions as uniform colorings. With named color predicates the symmetry, partition and repetition conventions can be checked on bounded ambient diagrams. The genericity assumption together with the reader homogeneity promise means that over every finite reader diagram one can adjoin one new point with any specified colors on the new $d$-sets. The proof first extracts two ways of doing this in the *ambient* language. They need not be inverses of one another.

**One-point extension tables.** Use a temporary linear order on the old points. For the first reader, add an arbitrary auxiliary color $t$ from its palette to each unordered $(d-1)$-set of old points. A table rule keeps the old ambient diagram and adjoins a fresh point $*$. It specifies the truth value of every ambient relation entry involving $*$ by a table on the ordered old ambient diagram of its **other arguments**, with their $t$-colors. Record argument positions, including repetitions and all occurrences of $*$. Require that for every admissible finite old diagram, every order, and every $t$, the result is admissible and
$$
 A(J\cup\{*\})=t(J)\qquad (|J|=d-1).
$$
There are finitely many candidate tables. Check each on old diagrams through the maximum of $d$, the ambient arities and forbidden sizes: a forbidden pattern in the extension or a failed readout would already occur on a test of this size. Make the parallel test for $B$. Passing implies genericity by iteration from the empty structure. The test also works as a sufficient condition on ambient ages without free amalgamation.

For necessity on free amalgamation inputs, take the homogeneous limit $T$ of the ambient age freely expanded by the $(d-1)$-set colors and a generic order. In the unordered part use predicates for nondefault colors, allowing a default on new mixed sets; the unordered age still freely amalgamates and has computable diagrams. The ordered free amalgamation theorem used in Theorem 10.4 gives extreme amenability of $\operatorname{Aut}(T)$. [Evans, Hubička and Nešetřil](https://arxiv.org/abs/1705.02379) There exists an assignment of the mixed ambient entries with $*$ satisfying all the extension requirements on this particular $T$. For any finite part, embed its ambient diagram in $M$. The required one-point *first-reader* extension exists over its actual points by genericity and first-reader homogeneity. The ambient relations there supply a solution of the finite requirements. Compactness of the product of finite truth-value sets now supplies the full assignment. All solutions form a nonempty closed invariant space under $\operatorname{Aut}(T)$, with the natural continuous action. A fixed solution is given by orbit tables on the arguments. Homogeneity identifies those orbits with exactly the finite diagrams tested above. Every admissible old ordered diagram with arbitrary $t$ occurs in $T$, so the tables pass the universal test. The same reasoning applies to $B$. This both proves existence under the stated hypotheses and gives a terminating recognition test for the extension rules.

Two consequences of the number $d-1$ in this construction will be used repeatedly. A mixed entry on fewer than $d$ distinct marks uses at most $d-2$ old marks, so its table cannot use any auxiliary color. On a mixed $d$-set, the tables can read only one auxiliary color, the color requested on that very $d$-set. These statements count distinct marks, irrespective of the arities of the ambient predicates or the size of a forbidden structure.

**Extensions over a finite anchor.** On a finite ordered set $F$ fix any allowed ambient diagram $D$ on a subset $U$. Prescribe an arbitrary complete first coloring on $F$ agreeing with $D$ on the $d$-sets inside $U$. Keep $D$, and insert the other points in their order using the computed first-reader tables and the prescribed first colors. The result is an admissible ambient edge in the bipartite diagram graph of Theorem 11.6. For each $d$-set $z$ not contained in $U$, the resulting second color is a *total function of the single first color on $z$*. The function depends on the ordered positions of $U\cap z$ in $z$ and on $D|_{U\cap z}$. To see this, restrict the sequence of insertions to $z$. All table operations commute with this restriction, since they inspect only the arguments of each entry. Until the last point of $z$ is present, its ambient subdiagram involves fewer than $d$ points, so none of the prescribed colors enters it. At the last insertion, the only potential color input on $z$ is its own. For $z\subseteq U$ the two colors are those of $D$. This argument allows ambient entries on many more than $d$ marks in the full extensions: those entries secure admissibility, while every readout on $z$ only inspects the restriction to $z$. The second-reader tables give total functions in the opposite direction over proper anchor intersections.

**Making the total functions bijective on visible classes.** Enumerate the finite lists of all such total functions $f:D_A\to D_B$ and $g:D_B\to D_A$ for anchor intersections of size less than $d$, where $D_A,D_B$ now denote the two palettes. Start two color equivalences at equality. For every $f$ require $a\sim_A a'$ when $f(a)\sim_B f(a')$; for every $g$ impose the reverse-direction version, and take equivalence closures until stable. Every equivalence obtained permits the corresponding substitution at *one* $d$-set of any finite displayed diagram, keeping every other color on that side fixed and staying in the same bipartite component. For the $f$ rule, put the prescribed proper anchor inside the chosen $d$-set, with its specified ambient type. Any full first coloring on $F$ can be extended from this anchor by the construction: the anchor has no $d$-sets. Do this for the first coloring before and after the proposed substitution. On all other $d$-sets the resulting second colors coincide because they depend only on their respective first colors and the fixed anchor. At the chosen set they are equivalent by the already established second-side substitution. Traverse these two genuine edges and that substitution to obtain the desired connection. The temporary order on $F$ may be chosen for the prescribed relative positions; it is absent from both original readouts. This proves the induction for $f$, and interchanging readers proves it for $g$.

For any one $f$, the sets of second classes hit by *distinct* first classes are disjoint, by the rule at stabilization. Every first class hits at least one, so the number of first classes is at most the number of second classes. Any one $g$ proves the opposite inequality. Both lists are nonempty since the empty anchor is allowed. Finiteness now implies that each $f$, and each $g$, induces a bijection of the respective class palettes. This argument needs only the preimage rules just proved; it does not assume either original total function surjective. All original assignment vertices lying over one class coloring lie in one component, by the independent substitutions. Thus working with class colors in the diagram graph preserves components in both directions.

**Removing the remaining domain restrictions.** Fix an auxiliary order and identify the two class palettes via the first-reader function at the empty anchor. This is one fixed bijection: on an unordered $d$-set the sorted order has only one pattern when there are no anchors. Write $V$ for the identified palette. Crossing back at the empty anchor preserves every class color. For $U$ of size less than $d$ with an ambient diagram $D$, crossing using the first-reader extensions over $U$ now acts by a total permutation $f_{U,D}(z)$ of $V$ at each column $z$. On any finite listing it can be followed by an empty-anchor crossing back. These permutations and their inverses give genuine paths on the class assignments, for all sources. At $U=\varnothing$ take the identity. Regard these as pointwise permutations, with $(pq)(v)=p(q(v))$.

Order subsets by size and then lexicographically. For $|U|<d$ define the total correction
$$
 c_{U,D}=\left(\prod_{J\subsetneq U}c_{J,D|_J}\right)^{-1} f_{U,D},
 \qquad c_{\varnothing}=1 .
$$
A correction is trivial on $z$ unless $U\subseteq z$. Indeed, by induction at $z$ the proper-subset factors not contained in $z$ are trivial. If $U\not\subseteq z$, the remaining ordered product equals $f_{U\cap z,D|_{U\cap z}}(z)$ by the recursion, and this is $f_{U,D}(z)$ by the restriction property. Each correction is accessible as a product of the total paths and their inverses.

For $|U|=d$, take a particular complete ambient diagram $D$ there, with source class $a$ and target class $b$. Crossing over this anchor is available for **every** source class coloring having $a$ at $U$: choose its original representative there to match $D$, then extend. On columns $z\ne U$ the crossing acts by $f_{U\cap z,D|_{U\cap z}}(z)$. On $U$ it takes $a$ to $b$. Follow this crossing (and empty-anchor return) by the inverse of the product of all proper-subset corrections for $U$. It restores every other column and takes $a$ to $b'=\left(\prod_{J\subsetneq U}c_{J,D|_J}(U)\right)^{-1}(b)$ at $U$. Hence the **transposition of $a,b'$ at this column alone** is available on every class coloring. Use the path for source $a$, its reverse for source $b'$, and the identity for every other source. If the two coincide, use the identity. Denote this total permutation by $c_{U,D}$. It does not assert that the original partial crossing could accept a missing input value.

On any finite $F$, the connected class colorings on the first side are now exactly the orbits under the group generated by all these total corrections with $U\subseteq F$, $|U|\le d$. We have proved the inclusion from each generator into connectivity. For the other direction, take an arbitrary ambient edge $D$ on $F$. Multiply the corrections $c_{J,D|_J}$ for $|J|<d$ in their prescribed order, followed on the right by all the $d$-set corrections (which have disjoint columns). At a column $z$ the proper-subset part evaluates to its product for $z$. The rightmost correction first takes the actual source color to the inverse of that product applied to the target. Thus the product realizes this edge on all columns simultaneously. The reverse of an edge is covered by the group inverse, proving exactness for every path. This is where admissible hidden data on an arbitrary $F$ are accounted for; independent completion of missing entries of the conditional tables would not give this implication.

**Computing the arity.** The total corrections have an effective presentation as local permutation tables of Corollary 10.8 on a generically ordered pure set. At each nonempty $J$ of size at most $d$ allow an independent private symbol choosing the identity or one of its finitely many correction tables, indexed by an ordered ambient type on $J$. Use a separate tuple tag for each size, with the points in increasing order. At $z$ multiply the chosen tables on $J\subseteq z$ in the stated order. Every single correction can be selected alone. Conversely each assignment on a finite set produces a product of genuine corrections there, even when the chosen ambient types on different $J$ could not coexist in $M$: the individual corrections were realized by successive reader paths. Thus the local change group has exactly the orbit relation proved above.

Choose the auxiliary order generically over the actual first coloring; this is possible by its homogeneous generic age, and its class coloring with this order is generic as well. The transport bound in the proof of Corollary 10.8 gives a computable $k$ such that a target class coloring locally reachable on every set of at most $k$ marks is globally reachable by the closed change group. That bound applies to an **arbitrary target coloring**, including the pullback by a permutation which moves the auxiliary order. Indeed, the coset constraints there are imposed on changes between color assignments on the fixed source marks. For $h\in H_k$ in the original problem, each restriction of the pulled-back coloring $z\mapsto s(hz)$, with $s$ the source class coloring, is locally reachable on those small sets by preservation of the true tuple components. Use the source order in the component construction on each listing. The global transporter puts every finite restriction in the original component by the equality just proved, so $h\in H$. Increasing $k$ to at least 1 and using Sections 1–2 gives definitions in the two actual readers and their uniform translation. No order predicate is required in the returned basis. ∎

This theorem resolves the partial tables in the three-color example of Theorem 11.6 directly from the supplied readouts. It also allows forbidden diagrams whose size exceeds the readout arity and whose restrictions constrain simultaneous ambient realizations. Its source of independent desired colors is the one-point extension property of each generic reader. For instance, for the homogeneous triangle-free graph the prescribed extension connecting a new point to both ends of an edge is impossible. Homogeneity alone does not supply the arbitrary targets used in the compactness argument. This restriction matters even when the ambient age freely amalgamates.

For a case with a nonempty answer, let the two palettes on unordered pairs be $\{0,1,2\}$ and $\{0,1,2,3\}$, with sign given by parity. Give each vertex a free private bit. On an edge $ij$ for which both bits are 1 allow just the readout pair $(0,0)$. Otherwise allow *all* pairs of colors whose signs differ by $u_i+u_j$ modulo two. This is a Q45 input: one independent fresh symbol per edge can be mapped onto the finite allowed pair set at each private pattern, and a fresh vertex of private bit 0 can realize arbitrary requested incidences in either reader. With all bits zero, all choices within one sign can be substituted independently. With just vertex $i$ active one obtains a sign change on its star. On every genuine edge of the diagram graph the sign difference is a cut, even in the restricted $(0,0)$ case. Conversely the individual stars generate all cuts. Thus the single shared ternary predicate for odd sign sum on a triangle is a basis. Indeed, a difference vanishing on every triangle is a cut: take a root and use the differences on its incident edges as the vertex potentials, with potential zero at the root. On four marks this gives eight distinct components among the 729 first-side and 4,096 second-side assignments. The conditional restriction and the two unequal palette sizes are both present in this example.

**Corollary 11.8 (only one generic reader).** Let $A$ be a generic uniform coloring as in Theorem 11.7, and let $B$ be any promised reader. Form the finitely specified class of pairs of ambient diagrams on a shared set agreeing on the entire $B$-readout. If this paired class freely amalgamates, there is a terminating basis construction. One can also use the construction whenever the two one-point table tests of Theorem 11.7 pass on this paired class, whether or not the class freely amalgamates.

On each finite listing use the $A$-colors from the left and right ambient diagrams as the two endpoints of one edge. This is exactly a passage from a first-side vertex of the original readout graph to another via a single second-side vertex. All original components on first-side vertices are recovered by paths in these edges; identity passages are available everywhere. The pair class has the finite bounds of its two copies together with failures of agreement on a $B$-primitive. Here the pair is ordered by its two language tags; the temporary linear order on the marks is added separately in the padding argument. The free amalgamation test of Theorem 9.4 applies to the unordered marks.

Over *any* prescribed paired diagram, an arbitrary one-point extension of the left $A$-coloring can be realized in the pair class. Extend the actual left ambient copy using $A$-homogeneity and genericity. Its new $B$-diagram extends the old common $B$-diagram. In the right ambient copy, use $B$-homogeneity to realize that extension over the actual old right-hand points. Pull back both ambient diagrams to the same enlarged listing. This proves the desired paired extension, and exchanging the language tags gives the other one. In the free amalgamation case the homogeneous limit of the pair class therefore has two generic homogeneous $A$-projections. Apply Theorem 11.7. More generally its table and component proof uses only the finite paired diagrams and the two passing rules; for its final transporter test choose a generic order over the original $A$. The bound consequently works on the original common components, and Sections 1–2 return the definitions there. ∎

### A decidable obstruction from independent color patterns

**Theorem 11.9.** Let one reader $B$ be a generic coloring of the unordered $d$-sets in at least two colors, for $d\ge2$. There is a finite test on the other homogeneous reader $A$ and the supplied ambient presentation for the following property. Some first-order $A$-formula on $d$ varying single marks with finitely many fixed additional marks can realize arbitrary Boolean patterns on the product of $d$ disjoint $n$-point sets, for every $n$. Parameters and marks may be chosen for each pattern; all positions in the lists and the list of distinct parameters are disjoint. If the test fails, **the empty shared basis is correct on every alignment**. In particular equality suffices whenever $A$ has displayed arity less than $d$, irrespective of its age or its number of colors. Two generic uniform colorings of different arities therefore have just equality in common. On these negative pattern tests, Sections 1–2 give the translation of every shared query to equality. Genericity of a proposed uniform reader itself can be checked even without free amalgamation of $M$: use the ordered generic coloring as the test domain for the ambient-table argument below and prescribe the displayed colors there.

**Why a shared distinction would give these patterns.** A non-equality-definable common relation has two truth values on one equality pattern. Identify repeated positions. Its $B$-definition is a Boolean function of the finitely many colors on the $d$-subsets of these distinct positions, by homogeneity. All color assignments occur, so some single $d$-set can change the truth value with all other colors fixed. Keep the positions outside that set as parameters; replace each of its $d$ positions by its own pool of $n$ choices. Prescribe, for every transversal, the fixed colors of the distinguishing diagram away from the variable $d$-set. These prescriptions agree: a column used in several transversals has the same position labels in each. The all-variable $d$-sets are distinct columns, so we can independently prescribe either of the distinguishing colors at each. Complete the coloring arbitrarily and realize it in $B$. The common relation evaluates to the prescribed Boolean array. Its $A$-definition, with the same argument identifications, would therefore pass the stated pattern requirement.

**Why only finitely many atomic tables need testing.** Quantifier elimination in $A$ writes any proposed formula as a Boolean combination of a fixed finite number of atoms. In an atom, each argument is one of the $d$ variables or one of the parameters, possibly repeated. An atom missing a variable produces at most $2^{n^{d-1}}$ different arrays on labeled grids of side $n$. For atoms using all variables, there are finitely many patterns up to renaming their parameters, of which there are at most the displayed arity. Equality atoms are constant on the stipulated disjoint distinct marks except for repetitions of the same argument.

For one such atom let $\mathcal F_n$ be its family of Boolean arrays obtained by varying the distinct marks and the parameters in $M$. If it fails the arbitrary-pattern property, there is a side length $m$ and a missing labeled pattern there. No set of cells shattered by $\mathcal F_n$ can contain the product of $d$ subsets of size $m$: otherwise restriction to these sublists, in increasing list order, realizes the missing pattern. Such a set of cells has size $o(n^d)$. Here is the elementary density argument. For $d=1$ a set of positive fixed density contains $m$ points for large $n$. For $d>1$ a positive density of $(d-1)$-tuples has at least a positive fixed fraction of all last-coordinate neighbors. Counting the $m$-subsets of those neighbor sets and averaging over all last-coordinate $m$-subsets gives one subset with a positive density of common $(d-1)$-tuples. Apply induction to them. All fractions can depend on the starting density, $d$ and $m$.

For a family on $N$ cells with largest shattered size $v$, its size is at most $\sum_{i=0}^v {N\choose i}$. Indeed, on removing the last cell, the union of the two trace families has shattered size at most $v$, and their intersection at most $v-1$, since a set shattered by both traces in the intersection also shatters its extension by the last cell in the original family. The two family sizes add to the original size, giving the bound by induction. With $N=n^d$ and $v=o(N)$ the sum is $2^{o(N)}$, by the binomial estimate (or $\sum_{i\le v}{N\choose i}\le (eN/v)^v$ for $1\le v\le N/2$). Thus if every constituent atom fails, even the product of their finitely many array counts is $2^{o(n^d)}$. A Boolean combination cannot produce all $2^{n^d}$ arrays. Conversely any successful atom is itself a formula witnessing the property.

**Deciding the atomic test from the completed input.** Take as a test domain $d$ infinite named parts with a freely chosen Boolean color on transversals picking one point from every part and a generic linear order. One may encode the parts by a finite unary partition with a default part and the transversal bit by a $d$-ary predicate in part order. The unordered age freely amalgamates; the ordered limit is homogeneous Ramsey as in Theorem 10.4. Adjoin the required finitely many distinct named parameter points separately, with no additional choices. Its automorphism group on the moving points is unchanged and extremely amenable. Seek ambient relations on this test set whose finite diagrams avoid the supplied bounds and on which the atom, computed by the given quantifier-free readout, is exactly the transversal bit at every such tuple. If the atom realizes every finite pattern then every finite part has an ambient lift: enclose the relevant vertices in equal-length lists, fill unused bits arbitrarily, and use the pattern property with the designated parameters. By compactness there is a global assignment. Its compact solution space is invariant, so extreme amenability gives an assignment by finite tables on the test-domain tuple orbits. Conversely such tables restrict to a realization of every finite pattern in the ambient age. Table enumeration terminates: every failure of admissibility or of the required equality occurs on at most the maximum of the forbidden sizes, the ambient arities and the number of distinct arguments and parameters of the atom. Parameter names in the test do not name any mark in the output. This proves the decision and the claimed shared-language obstruction. ∎

For example a homogeneous reader displaying a single linear order fails the test at $d=2$ despite having a binary primitive. A rectangular comparison matrix for $x<y$ cannot have both diagonal entries true and both off-diagonal entries false, as those inequalities would force a strict cycle. The reversed order has the same obstruction; atoms omitting a variable were covered above. Consequently *every alignment* of a generic finite-colored graph with a dense linear order has the empty basis. Passing the pattern test only certifies the ability of $A$ to express independent arrays: identical generic colorings and independent generic colorings both pass, while their common languages differ.

**Reducing a reader with additional independent colors.** More generally let $B$ display a homogeneous base $S$ with strong amalgamation and a free generic finite coloring on specified eligible $d$-sets of $S$. Eligibility is determined by their base diagram. If $A$ fails the array test at $d$, then the shared language of $(A,B)$ equals that of $(A,S)$, on the original aligned marks. In particular if $S$ is also displayed by $A$, its finite vocabulary is a basis. The conclusion applies to finitely many independent extra colorings of arities at least $d$ as well.

In fact, if a $B$-definable relation does not have an $S$-definition, it distinguishes two tuples with identical complete $S$-diagram. Otherwise homogeneity of $S$ would define it by a finite disjunction of base diagrams. Over that diagram the extra colors vary independently, so changing one eligible column while leaving the others fixed can change the relation. Keep all but $d$ of its positions fixed, also keeping the other tuple marks fixed. Successively duplicate each varying mark by strong amalgamation over the other marks, including the fixed ones and the duplicates already made. As in Proposition 10.2 every transversal retains exactly the prescribed base diagram. Prescribe the extra colors on the transversals consistently as in Theorem 11.9: only the distinguished column varies with the choice of all $d$ marks. Genericity realizes this entire extra coloring on the finite base diagram. The relation realizes arbitrary $d$-arrays, so could not have an $A$-definition under the negative test. This proves the language equality since every $S$-definition is a $B$-definition. When the base and its displayed definitions are given, $(A,S)$ is a smaller promised reader pair on the original ambient input. A basis or negative conclusion transfers back by the equality of languages; in the positive case verify definitions and translate by Sections 1–2. This reduction does not require free amalgamation of the ambient structure, of the other reader, or commonness of the entire base.

### A uniform arity bound from copies of a finite diagram

**Theorem 11.10.** There is a computable integer $K(d,t)$ with the following property. In Theorem 11.7, retain the two generic uniform readers, with palette sizes at most $t$, but suppose only that the ambient age has **strong amalgamation**. Then the original common orbits through $K(d,t)$ give a basis. The bound uses neither the ambient signature, its forbidden list, nor the particular alignment. The finite component calculation at that bound recovers the definitions and translation on this subclass. In fact the argument needs only this property of each finite ambient diagram $D$: there are arbitrarily large sets of copies of each of its individual marks such that every transversal induces precisely $D$. There is no need for a rule extending every old ambient diagram by the same tables. The genericity of the displayed uniform readers can be tested as in Theorem 11.9.

**Creating the copies.** Fix a finite ambient diagram $D$ on role labels $F$. For any $n$ build an admissible diagram with $n$ different points of each role, every transversal giving $D$ with its role labels. Strong amalgamation supplies the construction: duplicate one point by amalgamating two copies of the current diagram over all its other points with the two copies of that point distinct. All transversals using its duplicate have the same required diagram as the corresponding transversals using the original. Iterate for all roles and sizes.

We may describe an infinite array of copies by finite tables on the roles, equality and the relative order **within** each role. Here it suffices for its finite diagrams to be admissible. To verify this, order the finite lists within each role arbitrarily. For a pattern choosing $j_i$ points in role $i$, color these choices by the full diagrams on their ordered selections. For fixed target sizes and finitely many patterns there are sufficiently large initial lists so that some sublists of the target sizes are constant in color for each pattern. For one pattern this is the finite product Ramsey argument: choose sufficient lengths for the earlier factors, then take the last factor large enough to make its color constant simultaneously for every choice in the earlier finite factors (use a vector of colors). Apply the assertion on the earlier factors to the resulting coloring. Iterate the one-pattern assertion backwards through the finite pattern list. Take the patterns through the largest ambient arity; they suffice to specify every atomic entry, including repetitions. Arbitrarily large homogeneous sublists give tables of which there are only finitely many for fixed $D$. One table therefore works at unbounded lengths and defines an array all of whose finite diagrams are admissible. Its one-from-each-role transversals still give $D$. This step does not assert a Ramsey theorem for the ambient age.

**Making the unused marks generic.** Use a new test structure with one unary part for each role in $F$ and another part $W$. On the old role parts interpret the preceding ambient array by its tables. On every $d$-set meeting $W$, put a freely chosen first-reader color. Give the test structure a generic auxiliary linear order. Its underlying unordered age with the unary roles and the extra color predicates freely amalgamates, using a default color on new mixed sets. The array relations on the old parts are *defined* from the roles and order and need no extra signature. Use the ordered homogeneous limit, with extremely amenable automorphism group. A finite part of its old array embeds in $M$. Holding its full ambient diagram fixed, prescribe all the desired first colors on $d$-sets meeting $W$ in the finite part. This extension can be realized in $M$: the first reader is generic, and its homogeneity realizes the entire prescribed diagram over the actual old points. Compactness therefore gives a full lift of the test structure to ambient relations, agreeing with the entire old array and realizing the prescribed first colors. The compact space of such lifts is invariant. A fixed lift gives ambient tables on the test tuple orbits. In particular on a $d$-set meeting $W$ the second color is a total function of its first color, its roles and the order of the listed points. No other $d$-set can enter its test-domain type. Using infinite role parts in place of named individual points is important here: the type on a $d$-set does not name any points outside it. The same construction with the readers exchanged gives reverse-direction tables.

In any use of these tables for an anchor $U\subseteq F$, take one point for each of the roles in $U$. Assign every other mark of the diagram to $W$. Choose a finite test-domain order with the role points first in a fixed ordering of the roles, followed by the points from $W$. Such a finite configuration occurs since the order and the colors meeting $W$ were free. On a column $z$ meeting $W$ the total function is now specified just by the ordered roles used by $U\cap z$: the remaining $d-|U\cap z|$ points all have role $W$, and their order on this unordered set has a single isomorphism type. In particular the function is unchanged by dropping from $U$ the anchor roles outside $z$. Every desired first coloring on the whole diagram is available if it matches the old role diagram on $U$. When $|U|<d$ that proviso is empty. When $|U|=d$ there is only its one prescribed color. The complete lift is an actual finite ambient edge, including when there are bounds involving many columns simultaneously.

**Why finitely many kinds of switches suffice.** Take the palette equivalence construction in Theorem 11.7 using *all* total functions from proper role intersections in all the forward and reverse tables just proved to exist, for all finite $D$. This collection lies in two finite sets of functions, even though its definition quantifies over $D$. Every preimage identification is still valid on any one column, by using the specified roles just on that column and $W$ for all remaining marks. The two counting inequalities from Theorem 11.7 again make the functions bijections on the class palettes. Identify the two quotient palettes using **one fixed** empty-anchor bijection. A different family of tables can act on the empty anchor by a nonidentity global color permutation under this identification. Use that permutation for its $c_\varnothing$ in the product recursion, so that $f_U=\prod_{J\subseteq U}c_J$ with the same size-then-order convention.

For one $D$ and its forward tables use these *same tables* for every $U\subseteq F$. The recursion and the single-column transposition argument of Theorem 11.7 apply. For $|U|<d$ the correction is trivial on columns missing any member of $U$. On every column containing $U$ it is the **same permutation**: each proper-subset function there depends just on the indicated roles and the number of $W$ positions, hence is constant across these columns. For $|U|=d$ one obtains a transposition on its sole column from its actual pair of colors. Thus each available move has the form “apply $p$ to every column containing $U$” for $0\le |U|\le d$ and a permutation $p$ of the class palette. In particular an empty support denotes a global color permutation. If one such move has been obtained using particular roles, it works on *any* anchor of that cardinality: use those roles for the new anchor and put all other marks in $W$. Conversely the ordered product of these corrections for the actual subanchors of $F$ takes the entire first coloring of $D$ to its second class coloring. This verifies both directions of the orbit calculation for the group generated by the available moves. It avoids having to decide which families of lifts exist for unbounded $F$.

**Computing a bound without knowing which moves occur.** Enumerate each class-palette size $1\le v\le t$ and every subset of the finite list
$$
 \{(i,p):0\le i\le d,\ p\in\operatorname{Sym}(v)\}.
$$
For each list compute a transporter bound as in Corollary 10.8 on a generically ordered pure set. For clarity, the subgroup of $\operatorname{Sym}(v)^{[X]^d}$ used here is the closure of the group generated by the indicated uniform switches on the $i$-sets. The construction in Theorem 10.6 starts directly with the local table groups $V_I$ generated by the listed permutations supported on columns containing $I$, for $0\le|I|\le d$. Include the listed global permutations in $V_\varnothing$. Close the tables under commutators as there; each obtained table lies in the generated closed group. The collection proof on each finite set, the compact product parameterization, the fixed-table test and the recovery of the finite membership bound all apply with this possibly nontrivial empty-support group. They needed the expansion of $f_T$ only to obtain the initial groups from raw masking rules; those groups are given here. Corollary 10.8 then imposes the single-column transporter cosets for a generic source coloring and computes a bound for *all* target colorings. On each finite listing the restriction of the closed change group is exactly the group generated by the listed supports inside the listing, since supports using an outside mark act trivially there. Take $K(d,t)$ to be the maximum of all computed bounds and 1. Each computation terminates for its list, and the list actually proved to describe this input is among them. For the original (unquotiented) orbits the first-side fibers over class colorings are connected. Applying the transporter argument to a permutation preserving original orbits through $K(d,t)$ gives their preservation at every arity, just as in Theorem 11.7. The unknown class partition is unnecessary for executing the original component algorithm. ∎

The same bound applies to Corollary 11.8 if its paired diagrams have the transversal-copy property, including when that class strongly amalgamates. The old-array step uses exactly that property of a paired diagram. For the test domain with $W$, the finite extension used in compactness first realizes all desired $A$-colors on the left over the old diagram, then copies the resulting entire $B$-extension to the right using $B$-homogeneity. Thus the proof requires no joint homogeneous limit in this version. The distinction from the strong amalgamation of $M$ itself matters for paired diagrams. For example, give vertices three named unary types, with all pairs of the first type forced to be edges of a graph and all pairs of the second type forced to be nonedges. Every other pair is free. This is a finitely bounded strong amalgamation class: keep new points distinct and obey the forced pair prescriptions. Its graph reader $B$ is a Rado graph, since a fresh third-type vertex can have arbitrary incidences. The one-point paired diagram of a first-type vertex on the left and a second-type vertex on the right agrees in $B$. Two distinct copies of this role would require their pair to be simultaneously an edge and a nonedge in the common $B$-diagram. The paired diagram therefore fails even the two-copy test.

**Recognizing an alternative presentation of either reader.** The uniform-color conclusions need not depend on a preferred choice of displayed predicates. For a given promised homogeneous reader $D$ of maximum primitive arity $r$, it is decidable whether it is interdefinable, on these marks, with a generic finite coloring of unordered $d$-sets for some $d\ge2$ and at least two colors. Theorem 11.9 excludes $d>r$: the color predicate alone realizes arbitrary $d$-arrays, and no formula in an arity-$r$ homogeneous reader can do that. For each remaining $d$ enumerate the partitions of the finitely many injective $d$-tuple types in $D$. Keep partitions whose every part is invariant under reordering the entries, so each color is a parameter-free definition on unordered sets. Test whether every original $D$-primitive is a quantifier-free readout of this proposed coloring, using the displayed-arity diagrams. When this passes, any two tuples with the same proposed coloring diagram have identical $D$-diagrams. Homogeneity of $D$ then implies homogeneity of the candidate. Check that it realizes every finite coloring by the table-lift test of Theorem 11.9. These conditions are necessary too: in a generic homogeneous coloring, all first-order definitions of the old primitives have quantifier-free equivalents. This test finds the two-way definitions when a presentation exists. The recovered $d$-set colors can be used for all calculations above before returning to the supplied vocabularies.

For comparison, Thomas's classification gives an unconditional algorithm for **a single generic two-color $d$-uniform reader and any other promised reader**, without strong amalgamation anywhere. Every proper closed overgroup of its automorphism group is generated topologically by its automorphisms and the switches toggling all $d$-sets containing a selected $i$-set, for a collection of sizes $0\le i<d$. The remaining overgroup is the full symmetric group. On finite listings a single such toggle is realized by a permutation: the toggled coloring is again generic, since for a new point outside the finite support the required incidence values are obtained by inverting the toggle, and a back-and-forth isomorphism gives the switch. The empty-support operation is global complementation. Homogeneity of the color reader then gives precisely the indicated switch orbits on finite listings, and the full symmetric group allows arbitrary assignments (include the single-column toggles). Consequently the same computable $K(d,2)$ bounds every candidate from the classification. It suffices to run the original component algorithm once at that bound. This uses the classified form of the overgroups to get a uniform algorithm in $d$; Theorem 11.10 itself did not assume a classification for multiple colors. [Thomas, *Reducts of random hypergraphs*](https://doi.org/10.1016/0168-0072(95)00061-5)

### Recognizing a free amalgamation reader from its readouts

**Theorem 11.11.** On every Q45 input one can decide whether the age of a displayed reader $B$ has free amalgamation in its displayed relational signature. In the affirmative case one can recover its complete list of induced-minimal forbidden structures, up to isomorphism. Neither the ambient age nor the other reader needs a Ramsey or amalgamation hypothesis beyond the original promises.

Discard fixed nullary bits throughout. Let $b$ be the maximum of 2, the sizes of the ambient bounds, and the arities of the ambient and $B$-relations. Form $K$ by forbidding all $B$-diagrams on at most $b$ points absent from the actual reader, using Section 1. We always have $\operatorname{Age}(B)\subseteq K$.

Suppose first that the actual reader age has free amalgamation. Order all its finite members in all possible ways. This is a Fraïssé class whose ordered limit has extremely amenable automorphism group, by the ordered free amalgamation theorem used in Section 10.4. That theorem applies even before finite boundedness of the reader is known. On this ordered limit consider all assignments of the *ambient* relations avoiding the given bounds and inducing exactly its given $B$-relations via the input readouts. These are closed conditions on a product of finite discrete spaces. Every finite subset of the conditions is satisfiable because its finite reader diagram occurs in $M$. Compactness gives a point, and extreme amenability gives a fixed point. Thus each ambient primitive is given by a table on ordered $B$-types of tuples of its arity. [Evans, Hubička and Nešetřil, ordered free amalgamation theorem](https://arxiv.org/abs/1705.02379)

Take any $F\in K$ and order it arbitrarily. Interpret the ambient relations on $F$ by those tables. Every lookup is defined since all substructures on at most $b$ points occur in the actual reader with every order. Any forbidden ambient instance or incorrect readout would be visible on at most $b$ points. On that ordered subdiagram the tables already give a valid lift. Thus the entire $F$ embeds into the actual reader, proving $K=\operatorname{Age}(B)$. More generally this size bound works whenever the class of all freely ordered members of the reader age is Fraïssé and Ramsey, by precisely the same proof.

For the decision, first check free amalgamation of the *explicit* class $K$ by the induced-minimal bound test in Section 10.4. If this fails, the implication just proved excludes free amalgamation of the actual age. If it passes, $K$ has arbitrarily large members since it contains the reader age, and its free amalgams give joint embedding and amalgamation. Use its ordered limit as the test domain. Enumerate the finite ambient tables on its ordered tuple types and check the forbidden patterns and input readouts on its ordered structures through size $b$. A passing table realizes every finite member of $K$ in $B$. Conversely if $K=\operatorname{Age}(B)$ the compact fixed-point argument produces a passing table. Return its induced-minimal bounds if the test passes and a negative answer otherwise. This proves the decision without assuming that the reader age was presented separately. ∎

**Recognizing free amalgamation up to interdefinition.** A second finite test decides whether the same reader is parameter-free first-order interdefinable with *some* homogeneous free amalgamation structure in a finite relational signature on the same marks. On success it returns such a presentation and both translations. Write $r$ for the maximum of 1 and the original reader arities. Enumerate all families drawn from the finite set of $B$-definable predicates of arities $1,\ldots,r$, represented by unions of reader tuple types. For each family $D'$ test whether the original primitives are quantifier-free definable from it. This is a finite diagram comparison at their displayed arities. A passing family is homogeneous: an isomorphism on a finite set for $D'$ preserves its full $B$-diagram, and an extending $B$-automorphism preserves $D'$. Apply the free amalgamation decision above to $D'$, using the composed quantifier-free ambient readouts.

For completeness, let $D$ be any witnessing free amalgamation presentation, initially of arbitrary finite arity. Retain the exact entries of its primitives on at most $r$ distinct arguments. Encode each by a predicate on a list of those distinct points, using the original repetition pattern in the readout. Call the resulting family $D'$. By homogeneity, each original $B$-primitive is a quantifier-free formula in $D$. Evaluation on any of its tuples uses only the retained entries. Conversely every $D$-primitive is quantifier-free definable from $B$ by homogeneity of $B$. Consequently $D'$ determines the unique full $D$-diagram of every realized tuple. Given two finite $D'$-structures agreeing on an overlap, their realized $D$-expansions therefore agree there. Freely amalgamate the expansions in $D$, then retain only the indicated entries. Every positive retained tuple is supported on one of the two sides, so this is exactly the free amalgam in $D'$. All its predicates occur in the finite search up to identical definitions. This proves completeness, including presentations with different default values for a binary relation on unrelated marks. The same truncation preserves erasure at a fixed $d$ when the witnessing $D$ has it, since restriction to these entries commutes with erasure. Thus one can require this property of the free presentation in the same search, by the finite erasure test below.

### Which constrained readers can share a distinction on a Boolean array?

For $d\ge2$, the **support** of a primitive tuple is the set of its distinct marks. Write $B_{<d}$ for the finite signature retaining all readings of primitive entries of support smaller than $d$. Formally, include each primitive with its arguments identified according to a partition into fewer than $d$ positions, restricted to pairwise distinct arguments in those positions. Its atomic diagram on a labeled finite set therefore gives precisely the primitive data of support below $d$. To *erase at* a $d$-element set $U$, set to false all primitive entries whose supports contain $U$, leaving all other entries untouched.

**Theorem 11.12.** Suppose every finite reader diagram has arbitrarily many copies of each of its marks with every transversal having the prescribed diagram, as in Theorem 11.10, and the age of $B$ is closed under erasure at a $d$-set. Then **every reading in $B$ that lacks a quantifier-free definition in $B_{<d}$ realizes arbitrary Boolean $d$-arrays** with fixed additional marks in the sense of Theorem 11.9. If the test on $A$ fails at $d$, the shared language is exactly the shared first-order language of $(A,B_{<d})$. Every shared reading has a quantifier-free definition on the $B_{<d}$ side.

To prove this, take a reading $R$ with no such quantifier-free definition. At its arity there are finitely many equality and low-support diagrams, so two tuples with the same such diagram disagree on $R$. Identify their repeated positions, keeping the substitution into $R$. Homogeneity lets us evaluate $R$ on the resulting full reader diagrams. In each, successively erase at every $d$-set. Every intermediate diagram is allowed, and both sequences finish at the identical structure with only their low-support entries. Hence one erasure changes $R$ on some diagram $P$ at some $U$. Make $n$ copies of every mark of $U$ with all transversals equal to $P$, keeping one copy of each other mark as a parameter. For each transversal on which the changed value is wanted, erase at its chosen $d$ points in the enlarged diagram. These erasures all preserve admissibility. On any one transversal the only possibly effective erasure is the one using exactly its own $d$ chosen points, since every other erasure involves a point absent there. Thus the two truth values of $R$ can be assigned independently to every cell. Realization in $B$ proves the assertion for all $n$. A shared $A$-definition would realize the very same arrays in $A$. When its array test fails, all common readings consequently have the required quantifier-free definitions. Conversely every $B_{<d}$-definition is a $B$-definition. This proves the equality of languages.

For a free amalgamation reader both hypotheses hold at $d=2$. Free amalgamation gives the transversal copies by repeatedly duplicating one mark over all the others. Erasure at the pair $\{a,b\}$ is the free amalgam of the restrictions omitting $a$ and omitting $b$ over their intersection. Therefore on the decidable condition that $B$ freely amalgamates and $A$ fails the binary array test, **Q45 has a terminating positive answer**. Compute $t$, the number of realized one-mark $B$-diagrams. The lower reader is unary and homogeneous. Compute the common orbit predicates of the *original* pair through $\max(2,t-1)$ and return their two definitions and the translation of Section 2. Indeed the shared group for $(A,B_{<2})$ contains the product of full symmetric groups on those $t$ cells, precisely the hypothesis used in the transposition proof of Theorem 3.1. The language equality transfers that arity bound to the original pair. With one one-mark type equality alone suffices. By Theorem 11.11 the algorithm also detects when a different interdefinable free amalgamation presentation is needed. Its one-mark types are exactly the original reader orbits on individual marks.

For a free amalgamation reader and a given $d>2$, closure under erasure is decidable using Theorem 11.11. If erasing introduces a forbidden diagram, some entry on that forbidden copy changed, so the copy contains the erased $d$-set. Enumerating allowed structures through size $b$ and all their $d$-sets suffices. Thus a pure $d$-uniform hypergraph reader with erasure-closed free amalgamation age shares just equality with any homogeneous reader of displayed arity less than $d$. Forbidden hypergraphs are allowed. Erasure at $d>2$ requires its own check. For instance forbidding the induced three-face configuration on four points of a simple 3-uniform hypergraph gives a free amalgamation class because every two points of the bound occur together in a face. It allows the tetrahedron, on which one face erasure gives the bound.

If a higher-dimensional lower reader is homogeneous, the language equality passes the task to a smaller promised pair. If every lower primitive has an $A$-definition, the lower primitives themselves are a basis under the negative array test. In general one must distinguish the quantifier-free conclusion from an assumption of homogeneity. For example, take a simple graph $E$ and symmetric ternary hyperedges $T$, forbidding a $T$-triple with a fourth point adjacent by $E$ to all three. This positive constraint has free amalgamation because every pair in the prohibited pattern occurs together in a positive tuple. It permits erasure at a triple. In the limit, among $E$-independent triples, a $T$-triple cannot have a common $E$-neighbor, while a triple without $T$ has one by the one-point extension property. Both occur. Their $E$-diagrams agree but their first-order $E$-types differ. Thus the lower reader on its own can fail the Q45 homogeneity promise. ∎

**A shared comparison in two constrained readers.** Let $M$ be the freely ordered generic triangle-free graph with a freely assigned unary color $P$. Its finite age is specified by the order, graph and triangle constraints. Display the order and “same $P$-color” in $A$, and the graph and $P$ in $B$. The first reader is a dense order with two unnamed dense classes: any finite isomorphism extends by first choosing its induced class permutation and then using the order extension property in each successive interval. The second reader is homogeneous by free choice of order in the ambient age and has free amalgamation. The order atom misses a $2$-by-$2$ pattern as in Theorem 11.9. A same-color matrix is determined by its row and column colors and hence has at most $2^{2n}$ possibilities at side $n$. Thus $A$ fails the binary array test. The reduced pair is $A$ and the unary coloring. The unary reader allows all permutations inside the two classes and $A$ supplies a swap. Their common group consists of all permutations preserving the unnamed equivalence. Its single binary predicate gives the shared basis even with the triangle prohibition and the order in the original views.

### A bound from Ramsey properties of the common structure itself

**Proposition 11.13.** Let $r$ be the maximum of 1 and the ambient primitive arities. Either of the following hypotheses on the actual common group $H$ suffices for $C_r$ to define every common relation **without quantifiers**.

1. $H$ is extremely amenable.
2. $H$ has a homogeneous relational presentation on the marks for which freely ordering every member of its age gives a Fraïssé Ramsey class. In particular this holds if the common group has *any* finite relational homogeneous free amalgamation presentation, without an arity bound or definitions supplied for that presentation.

Here the bound is on the ambient language alone. In the second case even the size of a least forbidden diagram of the hypothetical common presentation plays no role. Under either promise return both reader definitions of the orbit predicates through $r$ by Section 1. To translate a shared reading, compute the components at its arity and express their union by the corresponding equality and $C_r$-subtuple diagrams.

To prove the first assertion, name every tuple orbit of $H$ in a structure $D$ on the actual marks. For each label $O$ fix its parameter-free quantifier-free definition $\theta_O$ in $M$, which exists by Section 1. On this set of marks consider assignments of the ambient primitives such that every finite restriction is admissible and every $\theta_O$ has exactly the prescribed truth values from $D$. These are closed conditions, including the constraints on unboundedly many distinct labels. The actual ambient assignment satisfies them. Transport of the ambient assignments by $H$ acts continuously on the compact solution space because all the prescribed labels are $H$-invariant. A fixed point gives an assignment $L$ in which each ambient relation is a union of $H$-orbits of its own arity. Two tuples agreeing on equality and subtuple orbit labels through $r$ then have the same $L$-diagram. Every $\theta_O$ is quantifier-free, so the tuples have identical full orbit labels, as claimed.

For the second assertion use the ordered Fraïssé limit of the specified presentation as test domain. Its unordered reduct is the specified homogeneous structure: an unordered finite extension over the old marks can be ordered compatibly with their existing order and realized by the ordered extension property. Thus it carries all the $H$-labels and admits an ambient assignment as above. Its ordered automorphism group fixes a solution by extreme amenability. The ambient lookups in that solution are now tables on **ordered** tuple types through $r$. On any two labeled finite tuples to be compared, realize their unordered diagrams in this same limit with the same ordering of corresponding distinct marks. This simultaneous choice of relative order uses the free ordering hypothesis. Each subtuple of size at most $r$ now has the same ordered type on both sides if its unordered $H$-label agrees: homogeneity identifies unordered tuple types with diagrams and the added order agrees on them. All ambient tables then produce identical full diagrams. The formulas $\theta_O$ give identical truth values, which are the prescribed labels of the original tuples since replacing them by these ordered copies preserved their respective unordered diagrams. This proves the second assertion.

There is a finite-orbit version of the first argument. If the compact solution space there has an $H$-orbit of size $m$, then $rm$ suffices. Fix one assignment $L$ in that orbit. For tuples $x,y$ of the same equality pattern in different $H$-orbits, the $L$-diagram of $x$ differs from the diagram of $y$ in *each* of the $m$ assignments, by applying $\theta_{Hx}$. Choose one primitive discrepancy of support at most $r$ for each assignment. If an $h\in H$ carried the subtuple of $x$ on the union of these supports to that of $y$, the transported assignment $hL$ would contradict its chosen discrepancy. This proves the bound. In particular the high-arity lower bounds of Section 4 exclude extreme amenability and every homogeneous free amalgamation presentation for those common groups whenever the lower bound exceeds the ambient arity. These implications do not furnish a test that an arbitrary common group has one of the stated properties. ∎

## 12. Status of the requested obligations

| Obligation | Result established here |
|---|---|
| Compute common relations at a specified arity | Exact terminating procedure, Section 1 |
| Give definitions in both readers for computed orbit predicates | Exact quantifier-free definitions, Section 1 |
| Translate arbitrary shared queries after a correct finite basis is given | Terminating formula search, Section 2 |
| Recover a basis from a decidable age with finite boundedness only promised | Uniform synthesis is impossible even for fixed binary readers with a finite basis on every instance, Theorem 6.1 |
| Decide whether equality suffices when both readers are unary | PSPACE-complete, already with an unrestricted unary ambient age and at most two common unary components, Proposition 6.2 |
| Prove finite-basis existence and recover it for unary $M$ | Yes, with bound $\max(2,t-1)$, Section 3 |
| Recognize monadic stability of either reader or the ambient structure | Decidable, and a positive test gives an effective homogeneous orbit basis for all shared queries, Theorem 7.3 |
| Compute a basis when one reader group is open in the common group | Finite certificate and terminating search on this subclass, Section 9 |
| Count the images of a reader under common symmetries | Total finite-versus-infinite decision and exact finite count. A finite count gives a quantifier-free basis, Theorem 9.2 |
| Decide density from transposition membership | Exact reduction on all inputs. Fixed-word certificates and a dense join escaping every such word even for a single transposition, Proposition 9.3 |
| Decide whether some uniform number of reader steps certifies a proposed common vocabulary | Exact finite test when the paired diagram class freely amalgamates. The negative branch can have an empty basis even for free amalgamation, Theorem 9.4 |
| Recognize dependencies in views related by linear switches | Exact kernel criterion and effective generator recursion for relational free amalgamation bases of arbitrary finite arity, Theorems 10.1 and 10.4 |
| Allow arbitrary Boolean functions of the local private bits in a sign change | Effective linear incidence reduction preserving every common orbit and every correct arity bound, Corollary 10.5 |
| Allow finite, possibly nonabelian group labels and arbitrary local left multiplications | Effective basis for all such tables over relational free amalgamation bases. Full projections to a nonabelian simple label group give a two-column bound on any strong amalgamation base, Theorem 10.6 |
| Allow arbitrary local permutations of a finite color set with ambiguous transporters | Effective on relational free amalgamation bases, by a uniform finite-witness theorem for systems of finite-group cosets with arbitrary right-hand sides, Theorem 10.7 and Corollary 10.8 |
| Allow two lossy local readouts of independent fresh symbols and shared private entries | Finite alphabet quotient followed by basis synthesis on relational free amalgamation bases when both conditional readouts are onto, Corollary 10.9. Reader homogeneity alone does not give this condition |
| Decide whether a linear switch leaves any common information beyond its base | Decidable for every base of Theorem 10.1, with a $2d$-mark witness when it does, Proposition 10.2 |
| Construct a basis for switches with at most two faces per column | Effective for every base of Theorem 10.1, using a computable component diameter, Proposition 10.3 |
| Reduce the unrestricted decision and synthesis problem | Strong amalgamation and any fixed degree of transitivity suffice for an equivalent problem, Section 11 |
| Recognize the full frontier from two isomorphic readers | Equivalent to unrestricted Q45, also equivalent to adjoining one specified fixed-point-free involution, Theorem 11.3 |
| Restrict Q45 to a fixed common Rado graph and one unary predicate per structure up to first-order interdefinition | Equivalent to unrestricted recognition and synthesis with the finite homogeneous presentations supplied, Theorem 11.4. Freely assigned ambient colors give the explicit bound in Proposition 11.5 |
| Normalize the largest-support readouts on every promised input | Effective reduction to conditional partial bijections preserving both homogeneity promises and every common orbit. Filling missing values can change the answer, Theorem 11.6 |
| Extract a basis for two generic uniform finite colorings in arbitrary alignment over a relational free amalgamation ambient age | Terminating recognition of the generic-coloring hypotheses and basis construction from the readouts, including partial conditional maps and forbidden sizes above the readout arity, Theorem 11.7 |
| Compare a generic uniform reader with an arbitrary homogeneous reader | A paired extension criterion constructs a basis, Corollary 11.8. A decidable Boolean-array obstruction gives equality on every alignment when it fails, including all lower-arity readers, Theorem 11.9 |
| Synthesize from two generic uniform finite-color readers over a strong amalgamation ambient age | A computable bound depending only on uniformity and palette size, also valid for jointly duplicable readout diagrams, Theorem 11.10. Thomas’s classification removes the ambient condition for one generic two-color hypergraph reader and any other reader |
| Decide free amalgamation of a displayed reader and recover its finite bounds | Terminating on all Q45 inputs, with an explicit size bound whenever the reader freely amalgamates, Theorem 11.11 |
| Compare a constrained reader admitting erasures with a reader failing the Boolean array test | Every common reading has a quantifier-free definition from entries of support below the tested dimension. A free amalgamation reader at dimension two gives a computable full basis, Theorem 11.12 |
| Bound shared arity under a Ramsey hypothesis on the actual common group | Extreme amenability or a freely ordered Ramsey presentation gives quantifier-free definitions through the ambient arity alone, Proposition 11.13 |
| Resolve the supplied control | Basis $\{E\}$, Section 3 |
| Bound the size of explicit positive output by a polynomial in the completed input | Impossible even with one forbidden singleton and unary ambient predicates, Corollary 4.2 |
| Justify stopping at the maximum input arity or after a fixed plateau | Ruled out by Section 4 |
| Replace the requested basis by a finite homogeneous presentation | Ruled out by Section 5 |
| Prove existence on the entire promised class | Not established |
| Decide existence uniformly on the entire promised class | Not established |
| Produce a negative promised instance excluding all finite bases | Not established |
| Prove promise-preserving impossibility of general recognition | Not established |

## References

1. Manuel Bodirsky, *Automorphism Groups*, lecture notes. Theorem 3.1.1, Corollary 3.1.7, and Conjecture 8.1. <https://wwwpub.zih.tu-dresden.de/~bodirsky/Automorphism-Groups.pdf>
2. Manuel Bodirsky, David Bradley-Williams, Michael Pinsker, and András Pongrácz, *The universal homogeneous binary tree*, author manuscript, September 7, 2014, introduction, page 3. <https://www.dmg.tuwien.ac.at/pinsker/papers/semilinear/pinsker_semilinear.pdf>
3. *Structures with not too fast unlabelled growth*, *The Journal of Symbolic Logic*, Section 1.3. <https://www.cambridge.org/core/journals/journal-of-symbolic-logic/article/structures-with-not-too-fast-unlabelled-growth/F96E4D6688BE25AA1DFF82321B12AA49>
4. Roman Feller and Michael Pinsker, *Decidability of Interpretability*, LICS 2026, Section 1.1, following Theorem 2. <https://drops.dagstuhl.de/storage/00lipics/lipics-vol380-lics2026/html/LIPIcs.LICS.2026.42/LIPIcs.LICS.2026.42.html>
5. Jakub Rydval, *Finitely Bounded Homogeneity Turned Inside-Out*, author manuscript, Theorems 1.4 and 1.10. <https://arxiv.org/pdf/2108.00452>

## Appendix — finite verification of the constructions

The following Python 3 program uses only the standard library. It verifies the finite quotient actions used in Section 4 for $m=5,7$, including every quotient partial map for the two readers; checks switching equivalence against cycle sums for all graphs on at most five vertices and every edge signing; and checks the cone parity identity and the chordless-cycle obstruction in the stated finite ranges. The general results are proved above; finite computations do not assert the unresolved universal conclusion.

Running it produced:

```text
m=5: group order 60, first parity split at arity 4; 1546 quotient partial maps checked
m=7: group order 2520, first parity split at arity 6; 130922 quotient partial maps checked
switching classes: 1099 graphs and 59809 signings checked against all cycle sums
cone parity identity: 21824 assignments checked; opposite cycle signs agree up to switching on every proper vertex subset for cycle lengths 4 through 8
All finite checks passed.
```

```python
"""Finite checks for the explicit constructions in Q45-analysis.md.

Run with Python 3. No third-party packages are needed.
These checks supplement, rather than replace, the general proofs.
"""

from collections import deque
from itertools import combinations, permutations
from math import factorial


def compose(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def generated_group(generators):
    identity = tuple(range(len(generators[0])))
    seen = {identity}
    pending = deque([identity])
    while pending:
        p = pending.popleft()
        for g in generators:
            q = compose(g, p)
            if q not in seen:
                seen.add(q)
                pending.append(q)
    return seen


def parity(p):
    return sum(p[i] > p[j] for i in range(len(p))
               for j in range(i + 1, len(p))) % 2


def cyclic_reader_partial_iso(source, target, m):
    return all((source[j] - source[i]) % m
               == (target[j] - target[i]) % m
               for i in range(len(source)) for j in range(len(source)))


def triple_reader_partial_iso(source, target):
    def unary_type(i):
        return 0 if i < 3 else i

    def arrow(i, j):
        return i < 3 and j < 3 and (j - i) % 3 == 1

    return (all(unary_type(x) == unary_type(y)
                for x, y in zip(source, target))
            and all(arrow(source[i], source[j]) == arrow(target[i], target[j])
                    for i in range(len(source)) for j in range(len(source))))


def check_alternating_examples():
    for m in (5, 7):
        cycle = tuple((i + 1) % m for i in range(m))
        triple = tuple((i + 1) % 3 if i < 3 else i for i in range(m))
        ga = generated_group([cycle])
        gb = generated_group([triple])
        group = generated_group([cycle, triple])
        assert len(group) == factorial(m) // 2
        assert all(parity(p) == 0 for p in group)
        for arity in range(1, m - 1):
            orbit = {p[:arity] for p in group}
            assert len(orbit) == factorial(m) // factorial(m - arity)
        assert len({p[:m - 1] for p in group}) == factorial(m) // 2
        partial_maps = 0
        for size in range(m + 1):
            for source in combinations(range(m), size):
                a_extensions = {tuple(p[i] for i in source) for p in ga}
                b_extensions = {tuple(p[i] for i in source) for p in gb}
                for target in permutations(range(m), size):
                    assert (cyclic_reader_partial_iso(source, target, m)
                            == (target in a_extensions))
                    assert (triple_reader_partial_iso(source, target)
                            == (target in b_extensions))
                    partial_maps += 1
        print(f"m={m}: group order {len(group)}, first parity split at "
              f"arity {m - 1}; {partial_maps} quotient partial maps checked")


def edge_mask(bits, edges):
    return sum((((bits >> u) ^ (bits >> v)) & 1) << j
               for j, (u, v) in enumerate(edges))


def cycle_masks(n, edges):
    result = []
    for mask in range(1 << len(edges)):
        degrees = [0] * n
        for j, (u, v) in enumerate(edges):
            if mask & (1 << j):
                degrees[u] ^= 1
                degrees[v] ^= 1
        if not any(degrees):
            result.append(mask)
    return result


def check_switching_classes():
    graph_count = 0
    sign_count = 0
    for n in range(1, 6):
        pairs = list(combinations(range(n), 2))
        for graph in range(1 << len(pairs)):
            edges = [edge for j, edge in enumerate(pairs) if graph & (1 << j)]
            cuts = {edge_mask(bits, edges) for bits in range(1 << n)}
            cycles = cycle_masks(n, edges)
            signatures = {}
            cosets = {}
            for signs in range(1 << len(edges)):
                canonical = min(signs ^ cut for cut in cuts)
                signature = tuple((signs & cycle).bit_count() % 2
                                  for cycle in cycles)
                assert signatures.setdefault(signature, canonical) == canonical
                assert cosets.setdefault(canonical, signature) == signature
                sign_count += 1
            graph_count += 1
    print(f"switching classes: {graph_count} graphs and {sign_count} signings "
          "checked against all cycle sums")


def check_cone_identity_and_local_failure():
    cone_cases = 0
    for n in range(3, 8):
        for signs in range(1 << n):
            for spokes in range(1 << n):
                triangle_sum = 0
                for i in range(n):
                    triangle_sum ^= ((signs >> i) ^ (spokes >> i)
                                     ^ (spokes >> ((i + 1) % n))) & 1
                assert triangle_sum == signs.bit_count() % 2
                cone_cases += 1
    for n in range(4, 9):
        edges = [(i, (i + 1) % n) for i in range(n)]
        assert 1 not in {edge_mask(bits, edges) for bits in range(1 << n)}
        for vertices in range((1 << n) - 1):
            restricted = [(j, edge) for j, edge in enumerate(edges)
                          if all(vertices & (1 << v) for v in edge)]
            local_edges = [edge for _, edge in restricted]
            difference = sum((j == 0) << k for k, (j, _) in enumerate(restricted))
            assert difference in {edge_mask(bits, local_edges)
                                  for bits in range(1 << n)}
    print(f"cone parity identity: {cone_cases} assignments checked; "
          "opposite cycle signs agree up to switching on every proper "
          "vertex subset for cycle lengths 4 through 8")


if __name__ == "__main__":
    check_alternating_examples()
    check_switching_classes()
    check_cone_identity_and_local_failure()
    print("All finite checks passed.")
```
