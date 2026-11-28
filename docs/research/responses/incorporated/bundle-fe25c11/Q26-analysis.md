# Q26-request-01 · Deciding finite repaint radius on branching trees

## Result

Existence of a uniform repaint radius is decidable for every total regular specification in the request. On acceptance the algorithm constructs a regular selector and computes the least feasible radius.

[Section 7](#7-deciding-the-existence-of-a-uniform-radius) gives the decision proof. It cuts the tree into zones, fixes a whole vector of states inside each zone, and describes what its parent may use by a set of states at a single root. The test for a failed certificate is one tree automaton for all zone heights. Powers of two finite functions decide which heights need testing.

Sections 1–3 establish the radius-preserving conversion to local constraints and the synthesis procedure used in the proof. Section 4 gives a separate cutoff for checking a supplied selector. Sections 5–6 compare other models and explain the boundary correlations the decision must preserve.

## 1. Setup and local dependence

Write $A_d$ and $B_d$ for the symbols of rank d, and let $\operatorname{ar}_T(v)$ be the number of children of v. A supported shape T is a finite rooted ordered tree for which $A_{\operatorname{ar}_T(v)}$ is nonempty at every node v. Its input labellings form the finite product

$$
X_T=\prod_{v\in V(T)}A_{\operatorname{ar}_T(v)}.
$$

All input changes below preserve T. Distances are undirected edge distances. Write

$$
N_R^T(v)=\{w\in V(T):d_T(v,w)\le R\}
$$

for the closed radius-R ball, and D_v for the set of descendants of v, including v itself. The input relation is denoted by $\mathcal R$. A selector f_T assigns an accepted output labelling to every x in X_T.

**Local-dependence lemma.** The single-edit condition for radius R is equivalent to

$$
x|_{N_R^T(v)}=z|_{N_R^T(v)}
\quad\Longrightarrow\quad
f_T(x)(v)=f_T(z)(v)
\tag{1}
$$

for every T, v, x and z.

**Proof.** If the two inputs agree on the ball, change the labels where they differ one at a time. Every such node has distance greater than R from v. Every intermediate input belongs to X_T, because the labels retain their ranks. The single-edit condition preserves the output at v at every step. Conversely, an edit outside the ball preserves its restriction, so (1) preserves the output at v. ∎

Thus a radius-R selector is a family of functions

$$
h_{T,v}:\prod_{w\in N_R^T(v)}A_{\operatorname{ar}_T(w)}\longrightarrow B_{\operatorname{ar}_T(v)}.
\tag{2}
$$

The indices T and v are essential. No invariance between distinct shapes or distinct positions is imposed.

The empty-input case is immediate: if there are no finite A-trees, the empty selector satisfies radius zero. The remaining statements concern the nonempty case.

## 2. Conversion to local constraints, without increasing the radius

### Theorem 1

From the automaton specifying $\mathcal R$, one can effectively construct a total relation $\mathcal R^\sharp$ with the following properties:

- Its constraints inspect only a node, its ordered children, and whether the node is the root.
- Erasing an auxiliary output label maps $\mathcal R^\sharp$ onto $\mathcal R$.
- For every integer R ≥ 0, $\mathcal R$ has a regular radius-R selector if and only if $\mathcal R^\sharp$ has a regular radius-R selector.

In particular, the feasible sets of radii, and hence their minima when nonempty, are identical.

### 2.1 Construction

Determinize and complete the given bottom-up automaton. Denote the result by

$$
\mathcal A=(Q,\delta,F).
$$

For each equal-rank pair (a,b) of rank d, its transition is a function

$$
\delta_{a,b}:Q^d\longrightarrow Q.
$$

These operations and the regular-language operations used below are effective; standard constructions are given in [1, §§1.1–1.4, 1.7, 3.3].

At a node of rank d, the new output alphabet is

$$
B_d^\sharp=B_d\times\bigl(\mathcal P(Q)\setminus\{\varnothing\}\bigr).
$$

An output label is written (b_v,S_v). For a node v with ordered children c_1,…,c_d, require

$$
\{\delta_{a_v,b_v}(q_1,\ldots,q_d):
q_i\in S_{c_i}\text{ for every }i\}
\subseteq S_v.
\tag{3}
$$

At the root ρ also require

$$
S_\rho\subseteq F.
\tag{4}
$$

For a leaf, (3) means $\delta_{a_v,b_v}()\in S_v$. All these are finite constraints. Their construction does not depend on R.

### 2.2 Projection and totality

Suppose $(x,(b,S))$ satisfies (3)–(4). Run $\mathcal A$ on (x,b), and let q_v be its state at v. Induction from the leaves gives q_v ∈ S_v. At the root, q_ρ ∈ F, so (x,b) belongs to $\mathcal R$.

Conversely, any accepted pair (x,b) has a deterministic run q. Assigning S_v={q_v} satisfies (3)–(4). Therefore projection gives exactly $\mathcal R$, and the totality promise is preserved.

Erasing S from a regular radius-R selector of $\mathcal R^\sharp$ yields a regular radius-R selector of $\mathcal R$.

Singleton run states do **not** prove the reverse selector implication: a run state may depend on distant input labels even when the selected output does not. The next construction addresses that issue.

### 2.3 Lifting a radius-R selector

Let f be a radius-R selector of $\mathcal R$. Fix T. For x ∈ X_T, let q_v(x) be the state at v in the deterministic run on $(x,f_T(x))$. Define

$$
S_v(x)=
\{q_v(z):z\in X_T,
z|_{N_R^T(v)}=x|_{N_R^T(v)}\}.
\tag{5}
$$

This set is nonempty, since z=x is permitted. It depends only on T, v and the input restriction to the radius-R ball. Consequently

$$
f_T^\sharp(x)(v)=\bigl(f_T(x)(v),S_v(x)\bigr)
\tag{6}
$$

satisfies the same radius-R bound, including R=0.

Every state in S_ρ(x) is the root state of an accepted pair $(z,f_T(z))$. Thus (4) holds. It remains to prove (3), whose universal quantification over independently chosen child states requires a splicing argument.

### 2.4 Splicing child witnesses

Fix v, x and arbitrary states s_i ∈ S_{c_i}(x). Choose witnesses x_i ∈ X_T satisfying

$$
x_i|_{N_R^T(c_i)}=x|_{N_R^T(c_i)},
\qquad q_{c_i}(x_i)=s_i.
\tag{7}
$$

Define z on the same shape by

$$
z(w)=
\begin{cases}
x_i(w),&w\in D_{c_i},\\
x(w),&w\notin\bigcup_iD_{c_i}.
\end{cases}
\tag{8}
$$

The descendant sets in (8) are pairwise disjoint.

First, z agrees with x on N_R^T(v). Indeed, if w ∈ D_{c_i} and d_T(v,w) ≤ R, then d_T(c_i,w) ≤ R−1, so (7) forces x_i(w)=x(w). Outside the child descendant sets, equality follows directly from (8). For R=0 there are no such descendant nodes. By (1),

$$
f_T(z)(v)=f_T(x)(v).
\tag{9}
$$

Second, for every w ∈ D_{c_i}, z and x_i agree on N_R^T(w). To verify this, fix t in that ball.

- If t ∈ D_{c_i}, equality follows from (8).
- If t ∉ D_{c_i}, the path from w to t passes through c_i. Hence d_T(c_i,t) ≤ R, and x_i(t)=x(t) by (7). If t is outside every child descendant set, z(t)=x(t). Otherwise t ∈ D_{c_j} for j≠i, and
  $$
  d_T(c_j,t)=d_T(c_i,t)-2\le R-2.
  $$
  Therefore x_j(t)=x(t), again by (7), and z(t)=x_i(t).

Applying (1) at every w ∈ D_{c_i} shows that the paired subtree of $(z,f_T(z))$ rooted at c_i is identical to that of $(x_i,f_T(x_i))$. Thus

$$
q_{c_i}(z)=s_i.
\tag{10}
$$

Equations (9)–(10) and z(v)=x(v) give

$$
\delta_{x(v),f_T(x)(v)}(s_1,\ldots,s_d)=q_v(z).
$$

Since z agrees with x on N_R^T(v), definition (5) puts the right-hand side in S_v(x). This proves (3). For leaves, the same conclusion follows directly from (1) and the nullary transition.

### 2.5 Regularity of the lifted selector

Assume the graph G_f of f is regular. For each q ∈ Q, consider the predicate on an input tree x with a single marked node v:

$$
P_q(x,v)\iff
\exists z,y\;\bigl[
(z,y)\in G_f\ \land\
z|_{N_R^T(v)}=x|_{N_R^T(v)}\ \land\
q_v^{\mathcal A}(z,y)=q
\bigr].
\tag{11}
$$

All tracks have shape T. This is a regular language of pointed trees: guess z, y and a run of $\mathcal A$; check G_f; check agreement on the fixed-radius ball; and check the state at the marked node. Projection removes the guessed tracks. Fixed-radius agreement is expressible in first-order logic using the parent/child relations, and hence is regular by the automata–logic correspondence [1, §3.3].

The graph of (6) is specified by $(x,b)\in G_f$, together with

$$
q\in S_v\iff P_q(x,v)
\quad\text{for every node }v\text{ and every }q\in Q.
\tag{12}
$$

For a fixed q, a violation of (12) can be recognized by marking a node and using P_q or its complement. Project the mark away, complement the violation language, and intersect over the finite set Q. This constructs a finite automaton for the graph of the lifted selector. The construction is effective from G_f and R. This completes the proof of Theorem 1. ∎

## 3. Fixed-radius synthesis and regular shape advice

Q26-request-01 supplies a fixed-radius decision procedure. Its following consequence is useful when interpreting Theorem 1:

> For a fixed R, allowing arbitrary, possibly nonregular, shape-specific tables does not enlarge the class of specifications admitting a regular radius-R selector.

Here is the complete existence argument. Because ranks are bounded and R is fixed, there are finitely many radius-R ball types when the centre, root status, parent/ordered-child ports and actual node ranks are recorded. Actual ranks are retained also at the radius boundary; they are not inferred from the induced ball graph. Each type admits finitely many input-to-output tables. Decorate each shape node with a correctly typed table.

A decoration is bad if some input labelling, evaluated through its tables, produces an output rejected by the specification. A finite automaton can guess that input, check the bounded-neighborhood table evaluations, and recognize rejection. Projecting the input and complementing gives the regular language Good_R of valid decorated shapes. Projecting the tables gives the shapes admitting radius-R tables. Comparing this projection with the regular language of all supported shapes decides coverage. [1, §§1.3–1.4, 1.7, 3.3]

If coverage holds, fix an order on the finite table alphabet. Each finite shape has a lexicographically first good decoration in preorder. The relation “another decoration of this same shape is good and lexicographically smaller” is regular: guess the alternative decoration and its first differing position, and check agreement at all earlier positions. Projecting that alternative and complementing selects exactly the least good decoration.

Evaluating the selected tables therefore gives a regular selector. The decoration depends only on the shape; its evaluation depends on input labels only within radius R.

Testing R=0,1,2,… in this way finds the least radius of every positive instance. Section 7 supplies the finite stopping test for negative instances.

## 4. A supplied regular selector has an effective radius cutoff

### Theorem 2

Let f be a selector whose graph G_f is recognized by a bottom-up finite tree automaton with m≥1 states. Then exactly one of the following holds:

1. f has no finite repaint radius.
2. Radius 2m² is valid for f.

Which case holds is decidable. In the second case, the least valid radius is computable.

### 4.1 Regular marked witnesses

A witness consists of synchronized tracks $(x,x',b,b')$ and two individually unique node marks u and v. The marks may designate the same node. Require:

$$
(x,b)\in G_f,\qquad (x',b')\in G_f,
\tag{13}
$$

$$
x(w)\ne x'(w)\iff w=u,
\tag{14}
$$

and b(v)≠b′(v). All four tracks have the same shape and equal ranks at each node. Since G_f is functional, these are exactly the selected outputs for the two inputs.

The witness language W is regular: use two copies of the graph automaton, and finite flags to enforce uniqueness of each mark. The label comparisons in (14) and at v are pointwise.

For every fixed k, the marked-tree condition d_T(u,v)>k is regular. For example, distance at most k is first-order definable as the existence of an undirected walk of at most k edges; complement it after enforcing the two unique marks. Hence it is decidable whether W has a witness of distance greater than k. [1, §§1.3, 1.7, 3.3]

### 4.2 Pumping a distant witness

Suppose an accepted witness has

$$
d_T(u,v)>2m^2.
\tag{15}
$$

Fix accepting runs of the two m-state graph automata in (13). At each node record the pair of run states, which has at most m² possible values.

Let a be the least common ancestor of u and v. One arm from a to a marked endpoint e has length ℓ>m². Write this arm as

$$
a=w_0,w_1,\ldots,w_\ell=e.
$$

Among the ℓ nodes strictly below a, two have the same pair of run states. Choose 1≤i<j≤ℓ with this property.

Let C be the synchronized tree context obtained from the subtree at w_i by replacing the subtree at w_j with one distinguished hole. This context has neither mark: the marked endpoint e is in the removed subtree, and the other marked endpoint is outside the subtree at w_i. The latter statement also holds when the other endpoint is a itself. No side subtree along this arm has a mark.

The equal pairs of states permit insertion of arbitrarily many copies of C above the original subtree at w_j. Each insertion preserves both accepting graph-automaton runs. It introduces no additional input mismatch, since the only mismatch is at the unique mark u and C has no mark. It preserves the output mismatch at v.

With k copies of C, the marked distance is

$$
d_T(u,v)+(k-1)(j-i).
\tag{16}
$$

Thus one witness satisfying (15) implies witnesses of arbitrarily large distance. Conversely, if there is no witness beyond 2m², that number is a valid radius by the definition of W. The coincident-marker case has distance zero and cannot satisfy (15). This proves the cutoff. ∎

### 4.3 Decision procedure and the functional subclass

The procedure for a supplied f is finite:

1. Construct W.
2. Test emptiness of $W\cap\{d(u,v)>2m^2\}$.
3. If it is nonempty, report that f has no finite radius.
4. Otherwise test the thresholds r=0,…,2m². The first r for which $W\cap\{d(u,v)>r\}$ is empty is the least valid radius. If W is empty, this returns zero.

If needed, the assumptions on a candidate graph can also be checked effectively. Functionality fails exactly when two accepted outputs for the same input differ at some marked node. Totality is universality of the input projection. Inclusion in $\mathcal R$ is emptiness of $G_f\setminus\mathcal R$. Each is a finite tree-automaton decision. [1, §§1.3–1.4, 1.7, 3.3]

**Corollary.** If the supplied specification is total and functional, it already is the graph of the unique selector. The procedure above decides Q26 for this subclass and returns the least radius on positive instances.

**Limit of the theorem.** In the nonfunctional case, m is the number of states of a candidate selector, not the number of states of the input specification. The proof of Theorem 2 uses the former as its parameter. Applying Theorem 2 to one unsuccessful selector cannot exclude another selector.

## 5. Exact distributed interpretation

Consider the following explicitly specified deterministic model on finite rooted ordered trees:

1. Before input labels are supplied, preprocessing sees the complete shape and assigns arbitrary advice to every position.
2. The shape and advice remain fixed while input labels vary over X_T.
3. After receiving current input labels, nodes communicate along tree edges for at most R rounds, with unrestricted messages.
4. Every output must be correct for the current input; no history from earlier input labellings is used.

This model has a radius-R algorithm exactly when the tables (2) exist for every supported shape. In one direction, induction on communication rounds shows that an output after R rounds can depend only on input labels at distance at most R, plus shape-dependent advice. In the other direction, preprocessing stores the table h_{T,v}; R rounds gather the labelled ball; and the node evaluates its table.

By Section 3, for a fixed R the table family can be chosen regularly whenever any such family exists. By Theorem 1, an arbitrary regular verifier can be replaced by finite local constraints without changing the feasible radii. Conversely, finite local constraints define a regular paired-tree language. Therefore Q26 is effectively equivalent to deciding constant-round solvability of total input-labelled local constraints in this precise topology-preprocessing model.

Theorem 3 below therefore decides constant-round solvability in this model.

### Why the cited rooted-tree classification does not finish the reduction

The rooted-tree classification in [2] studies a specified input-free local-labelling formalism, with constraints on internal-node labels and their child labels and with unconstrained leaves. Its stated information model and assumptions are not those above. [2, abstract and §1]

For Q26, every total specification that is independent of varying input labels has a radius-zero selector: for each shape, choose the lexicographically first accepted output. The choice is regular by the same comparison-and-projection construction as in Section 3, and it never changes under an input edit. Thus the input-free case cannot supply a nontrivial lower bound in the preprocessing model.

Agrawal et al. explicitly study recurring input-labelled problems with topology preprocessing. Their Theorem 17 gives the O(1)-versus-Ω(n) gap for paths. Immediately before it, they report no bound on the constant in terms of the specification size; their conclusion also lists extension of complexity-gap results to trees as unfinished work. [3, §4.2 and §5] The proof in §7 uses the full shape as advice and treats arbitrarily branching finite inputs.

## 6. Specific gaps that must not be treated as proofs

### 6.1 Unconditional state sets lose necessary dependence

Let a root input be a bit x. Compare two pairs of child-output rules:

$$
(b_1,b_2)=(x,x),
\qquad
(b_1,b_2)=(x,1-x).
$$

For both policies, the set of possible values at either child is {0,1}. Yet the local constraint b_1=b_2 accepts the first policy and rejects the second. Separate unconditional ranges do not determine validity.

The sets in (5) avoid this loss by conditioning on the actual input labelling of the node's radius-R ball. That conditioning is why the splicing proof works. The number of possible arguments to those conditional tables nevertheless grows with R, so the construction supplies no finite bound on R.

### 6.2 A height block has unboundedly many boundary positions

A complete binary block of height k has 2^k frontier positions. Its effect on a bottom-up automaton is a function of the frontier states, with type Q^(2^k)→Q. A proof for words using a fixed finite monoid of one-input transition effects does not, by itself, bound these varying-arity effects. A successful tree extension must establish a finite abstraction that also preserves the dependence needed for selecting outputs.

### 6.3 Output delay does not measure repaint distance

A synchronous top-down transducer can remember the root input bit in its finite control and output that bit at every leaf. It produces one output label at the current input position, while a root edit changes labels at arbitrarily distant leaves. Thus bounded delay or coincident input/output positions does not imply bounded repaint radius.

The uniformization results in [4] concern top-down transducer classes, including path-preserving and synchronous classes. They cannot be substituted for a repaint-radius theorem without an additional reduction controlling input dependence. [4, abstract, §2 and §4]

## 7. Deciding the existence of a uniform radius

**Theorem 3 (Q26-request-01).** For a total regular relation on equal-shape finite ranked ordered trees, existence of a regular selector of some finite repaint radius is decidable. On a positive instance one can construct a selector and compute the least feasible radius.

Use Theorem 1 to make the selected labels themselves a locally checkable run. In detail, let $D$ be the finite disjoint union of the ranked alphabets $B_d^\sharp$. Its elements are states. At a node with input $a$, the allowed tuples of its state and its ordered child states are precisely the rank-correct tuples satisfying (3). Let $E\subseteq D$ be the states satisfying (4). A legal run respects the tuple at every node and has root state in $E$. Project each state to its original output symbol. Theorem 1 ensures that a witnessing radius for the original relation also works for a choice of these **states**. This step matters because the ordinary deterministic verification state of a perfectly local output can depend on distant labels.

### 7.1 Cutting a tree at two depths per period

Fix $k\ge 1$. Mark the nodes at depths $0,2k,4k,\ldots$ as zone roots. The zone of such a root $z$ consists of its descendants at relative depths $0,\ldots,2k-1$. The descendants at relative depth $2k$ are its *child zone roots*, each starting a separate zone. The *pivots* of $z$ are the nodes at relative depth $k$. The upper part of the zone has relative depths less than $k$. The lower part consists of the remaining nodes, including the pivots. Leaves can occur at any depth.

For input $x$ on this zone and a vector $p$ assigning a state to every pivot, define $U_z(x,p)\subseteq D$ as follows. A state $d$ belongs to it if one can label the upper part with root state $d$, using $p$ as the child states on its lower boundary. Check the local tuple at every **upper** node, including each leaf there. The tuples at the pivots belong to the lower part. Thus $U_z$ gives the exact set of possible root states after the entire pivot vector is fixed.

Write $L_z(x,p,(V_c)_c)$ for the following lower-part test. Given one subset $V_c\subseteq D$ at each child zone root $c$, can one label the lower part, respecting $p$ and all its local tuples, with a choice of boundary state $d_c\in V_c$ at each $c$? This check imposes no tuple at $c$. A short zone can have no child zone roots or even no pivots. The tests then use the unique assignment on the empty boundary.

A shape certificate assigns to each zone root $z$ a nonempty family $M_z$ of nonempty subsets of $D$. It must meet two conditions.

1. Every member of the root family meets $E$.
2. At each zone $z$, for **every** labelling $x$ of that zone, choose a rank-correct pivot vector $p$ that works for **all** subsequent child choices, as expressed by
   $$
   U_z(x,p)\in M_z
   \quad\text{and}\quad
   \forall (V_c)_c\in\prod_{c} M_c\quad L_z(x,p,(V_c)_c).
   \tag{18}
   $$

The family at a zone root can be encoded by a single symbol from a finite alphabet depending only on $D$. A zone can have arbitrarily many boundary nodes as $k$ varies. In (18) the pivots are chosen jointly, and the universal choice places one set at **each** child zone root. Both vectors can be represented by node labels without bounding their lengths.

### 7.2 Equivalence with finite-radius selection

**Necessity.** Suppose the local states have a radius-$R$ selector. Take any $k>R$ and fix a shape. The ball of radius $R$ at each pivot lies wholly inside its zone. On this fixed shape the selected vector $p_z(x)$ is therefore determined by the zone input, by (1). Set
$$
M_z=\{U_z(x,p_z(x)):x\text{ labels the zone of }z\}.
$$
Each such $x$ extends to an input on the whole shape. Its selected run witnesses a member of $U_z$, and at the tree root it witnesses a member in $E$.

Fix $x$ at $z$ and choose any $V_c\in M_c$ independently for every child zone root. For each $c$, choose a labelling of its own zone yielding $V_c$. These zones and the zone of $z$ are pairwise disjoint, so combine all these inputs and fill the rest of the shape arbitrarily. The selected run on the combined input has exactly the prescribed pivot vector at $z$ and the corresponding vectors in the child zones. At each $c$ its state belongs to $V_c$, by restriction of the run to that child's upper part. Its restriction to the lower part of $z$ now witnesses $L_z$. This proves (18) on every shape. The argument allows different families at identically shaped positions.

**Sufficiency.** Suppose every supported shape admits a certificate for the same $k$. Fix one on each shape before reading any input labels. For an actual input, apply (18) independently in each zone, choosing a definite pivot vector and computing its set $U_z$. All finite choices here and below can be made by least label assignment in a fixed preorder and state order.

For every zone $z$, use its lower-part test with $V_c=U_c$. It supplies a legal lower part and one state $d_c\in U_c$ at each child zone root. Fill each child's upper part with that root state and its already chosen pivots, as allowed by the definition of $U_c$. At the tree root choose $d\in U_{\rm root}\cap E$ and fill its upper part in the same way. Each local tuple has now been checked exactly where its node lies. At each boundary the two state assignments agree. The resulting run is legal.

The lower part of $z$ and the upper parts of its child zones can all be computed from the inputs in $z$'s zone and its immediate child zones. In particular, computing $U_c$ uses the **input** in the zone of $c$ and the fixed shape certificate. The union used in this computation lies below $z$ at relative depths at most $4k-1$ and is connected. Its diameter is at most $8k-2$. The upper part at the tree root uses just the root zone. Hence these choices satisfy (1) with radius $8k$ simultaneously on all shapes. Section 3 turns the resulting existence of tables into an effective regular selector at that radius, and projection gives the original output.

Together the two directions show that some finite radius works exactly when, for some $k\ge1$, every supported shape admits a certificate. It remains to test infinitely many potential $k$'s in finite time.

### 7.3 A single automaton for failed certificates

Use four marks on the rank-labelled shape. In a period of $2k$ levels, starting at a zone root, the level marks in order are
$$
Z\ H^{k-1}\ P\ J^{k-1}.
\tag{19}
$$
Here $Z,H$ are upper and $P,J$ lower, with $Z$ marking zone roots and $P$ pivots. We construct one bottom-up automaton $\mathcal B$, **independent of $k$**, accepting a correctly marked supported shape if and only if it has no certificate.

Here are details of the regular test. In monadic second-order logic (MSO) on ordered trees one can define ancestry. On a tree marked as in (19), a node belongs to the zone of its nearest $Z$-ancestor, allowing equality. The child zone roots of $z$ are the strict $Z$-descendants with no intervening $Z$. Thus all parts and boundaries in (18) are definable using just ancestry and marks. Guess one finite family label at each $Z$. For every $Z$-node $z$, universally quantify a finite input track on its zone, then existentially quantify the pivot-state track. For each $d\in D$, membership in $U_z$ is an existential state labelling of the upper part with the specified boundaries and pointwise checks of finite tuples. To test $U_z\in M_z$, take the finite disjunction over sets in the family and test membership or nonmembership for **every** $d$. Universally quantify a set-valued track on the child zone roots to choose members of their respective families. For each such choice, existentially quantify the lower-part labelling and its boundary states to test $L_z$. Check the root condition and existentially quantify the family track outside all the input quantifiers.

A finite track is a tuple of monadic predicates with a partition condition on the specified nodes. This expresses the full certificate by one effective MSO sentence of size depending only on the local verifier. Compile its negation to a finite tree automaton on marked supported ranks by the finite-tree MSO correspondence [1, §3.3]. The next test supplies the level markings (19) from outside the automaton, which permits this MSO test to use only the fixed mark predicates.

### 7.4 A finite test over all heights

Let $S$ be the state set of $\mathcal B$, with accepting set $F_{\mathcal B}$. For each mark $t$ define a function $G_t:2^S\to2^S$. Given $X\subseteq S$, take every supported rank $d$ and every transition at a node of that rank marked $t$, with all $d$ child states in $X$. Collect the resulting parent states. Nullary transitions contribute even for $X=\varnothing$. These are finite monotone functions. For $k\ge1$ form
$$
K_k=G_Z\circ G_H^{k-1}\circ G_P\circ G_J^{k-1},
\tag{20}
$$
where the rightmost function is applied first.

By induction on the allowed number of levels, $K_k^n(\varnothing)$ is exactly the set of states reachable at the root of some correctly marked supported tree with at most $2kn$ levels. In the induction step the ordered child trees can be chosen independently from the reachable states at the next level. Nullary transitions allow branches to finish early, including in the middle of a period. Every finite tree is covered for some $n$. Iterating (20) from the empty set to its least fixed point therefore gives all reachable root states. A shape without a certificate exists exactly when this fixed point intersects $F_{\mathcal B}$.

Finally, iterate the **pair of functions** $(G_H^j,G_J^j)$, starting at $j=0$ with two identities. Each next pair is determined by the preceding one. The space of pairs of functions on the finite set $2^S$ is finite, and equality can be checked by comparing their tables. Test (20) for $k=j+1$ at each new pair. On the first repetition every subsequent test repeats a previous one. If all tested heights have a bad shape, necessity in §7.2 rules out every finite-radius selector. If a test has no bad shape, sufficiency gives radius $8k$. Use §3 for the original relation at radii $0,1,\ldots,8k$ and return the first feasible radius and its regular selector. All loops terminate. ∎

### 7.5 Controls from the request

Copying the input has least radius zero. Displaying leaf-count parity everywhere also has least radius zero, since a same-rank substitution fixes the shape and its leaf count. Requiring zero internally and the root input bit at every leaf fails on binary trees with a leaf at arbitrarily large depth. Flipping the root forces that leaf's output to change. Adding the all-zero alternative gives a regular radius-zero selector for the resulting relation. The single-root interface in (18) covers unary paths and branches of any supported finite rank, including cuts with exponentially many pivots.

A control specific to branching requires exactly one leaf to display the root bit and every other node to display a blank. A finite verifier counts marked leaves up to two and compares the unique marked bit with the root input. On each shape the minimum radius is the depth of its nearest leaf. Choosing the first nearest leaf in the shape witnesses the upper bound. Flipping the root bit forces a leaf output to change even if the selector switches to another leaf, proving the lower bound. Perfect binary trees make this depth unbounded, while arbitrarily tall binary combs with a leaf at depth one have radius one. Thus testing long combs alone could miss a negative instance.

## References

1. Hubert Comon et al., *Tree Automata Techniques and Applications*, 14 October 1999 edition. [Accessible primary text hosted at Harvard](https://www.eecs.harvard.edu/~shieber/Projects/Transducers/Papers/comon-tata.pdf). Sections cited above specify the closure, decision and logic results used. The original request links a later edition.
2. Alkida Balliu, Sebastian Brandt, Yi-Jun Chang, Dennis Olivetti, Jan Studený, Jukka Suomela and Aleksandr Tereshchenko, *Locally checkable problems in rooted trees*, Distributed Computing 36, 2023; published online in 2022. [Article](https://link.springer.com/article/10.1007/s00446-022-00435-9). [Authors' project page](https://jukkasuomela.fi/rooted-trees/).
3. Akanksha Agrawal, John Augustine, David Peleg and Srikkanth Ramachandran, *Local Recurrent Problems in the SUPPORTED Model*, OPODIS 2023, LIPIcs 286, Article 22. [Primary text](https://drops.dagstuhl.de/storage/00lipics/lipics-vol286-opodis2023/LIPIcs.OPODIS.2023.22/LIPIcs.OPODIS.2023.22.pdf).
4. Christof Löding and Sarah Winter, *Uniformization Problems for Tree-Automatic Relations and Top-Down Tree Transducers*, MFCS 2016, LIPIcs 58, Article 65. [Primary text](https://drops.dagstuhl.de/storage/00lipics/lipics-vol058-mfcs2016/LIPIcs.MFCS.2016.65/LIPIcs.MFCS.2016.65.pdf).
