# Q144 — Discovering what a drawing's points represent

## Result

A point must retain the distinctions needed by the **operation algebra**, including nilpotent and mixed effects. Ordinary scalar evaluations are sufficient for a split reduced algebra. First-order packets, several independent nilpotent directions, and paired rational coordinates become necessary in the controls below. A finite, exact fallback exists for every input: the regular action, drawn with weighted arrows and addition at common endpoints.

The stronger result is constructive. From an arbitrary rational multiplication table, the producer recovers a coefficient field and two interacting direction spaces by solving **linear equations in the multiplication laws**. It recognizes every algebra

\[
 A_{K,p,q}=\mathbb Q1\oplus K^p\oplus K^q\oplus(K^p\otimes_KK^q),
 \qquad K=\mathbb Q\text{ or a quadratic number field},\quad p,q\ge1,
 \tag{1}
\]

with \(xy=x\otimes_Ky\), within-group products and all products of three radical directions zero. Explicitly,
\[
(\lambda,x,y,z)(\mu,x',y',z')=(\lambda\mu,\lambda x'+\mu x,\lambda y'+\mu y,\lambda z'+\mu z+x\otimes y'+x'\otimes y).
\]
The recovered \(K\) acts on the direction and mixed spaces; it is not an additional field of scalar operations in \(A\), whose residue field remains \(\mathbb Q\). The producer constructs a faithful rational action of dimension

\[
 [K:\mathbb Q]\,\lceil2\sqrt p\rceil\,\lceil2\sqrt q\rceil.
 \tag{2}
\]

Its diagram has a reusable composition rule: multiply the field labels along a route and add contributions with the same endpoint. For \(K=\mathbb Q(i)\), the additional primitive is the rational quarter-turn \(J(a,b)=(-b,a)\). The field is discovered from the laws; it is not a supplied scalar extension or a choice of axes.

The construction also handles dependent mixed quotients after a structural split has been recovered. Exact rank factorizations give multi-channel probes whose visible operation is a signed dot product. A separate terminating recognition procedure recovers an unbounded family with the genuinely cross-cell relations \(x_iy_i=x_jy_j\). Its repeated reading is “merge these diagonal contributions and add their coefficients.” These results and their limits are proved below.

The code makes no claim that a drawing computes more efficiently than a symbolic reader using the same discovered coordinates. It distinguishes action dimension, coefficient storage, discovery, probe selection, and reading. Small controls explicitly exhibit cases in which the regular action is smaller.

### The controls, with dimensions counted before drawing

| Source | Sufficient test | Faithful rational action dimension | What the reader needs |
|---|---|---:|---|
| \(\mathbb Q[z]/(z^2-1)\) | Evaluations at \(1,-1\) | 2 | Two exact scalar values |
| \(\mathbb Q[z]/z^2\) | Value and first variation | 2 | One directed nilpotent step |
| \(\mathbb Q[x,y]/(x^2,y^2)\) | A two-axis square | 4 | Two independent directions and their mixed endpoint |
| The preceding source with \(xy=0\) | Three-state regular action | 3 | Both formerly nonzero second steps are absent |
| Two directions per group, only \(x_1y_1=x_2y_2\) | Three rational squares | 12; regular action is 8 | Rank-one response span and exact readback |
| Also \(x_1y_2=-x_2y_1\) | One square over \(\mathbb Q(i)\) | 8; regular action is 7 | A shared rational quarter-turn |
| Independent \(p\)-by-\(q\) mixed family | Tensor of two packed square-zero actions | \(\lceil2\sqrt p\rceil\lceil2\sqrt q\rceil\) | Factor addresses and \(pq\) mixed coefficients |
| A recognized mixed quotient | Rank-factor contraction probes | Sum of the explicitly constructed probe dimensions | Multiple channels, their signs, and an aggregate sum |

These dimension claims are proved in Sections 3–7 and checked by the supplied executable. They are not claims about the number of printed labels.

## 1. Exact inputs, semantics, and source readback

The ground field is \(\mathbb Q\). All algorithms use exact rational arithmetic. A basis is a finite ordered list; its elements are linearly independent algebra elements, not independent sample responses unless that has separately been proved.

### 1.1 Multiplication tables

The input gives \(c_{ij}^k\) with \(b_ib_j=\sum_kc_{ij}^kb_k\), in any rational basis. The unit may be supplied as a coordinate vector. Otherwise solve

\[
 \sum_i u_iL_i=I,\qquad (L_i)_{kj}=c_{ij}^k.
\]

The producer checks the unit, commutativity, and every identity

\[
 L_iL_j=\sum_kc_{ij}^kL_k.
 \tag{3}
\]

Equation (3) checks associativity on all basis triples. Invalid tables are rejected. Source readback is the exact coefficient vector in the supplied basis. The command-line expression names are `b0,b1,...`; display names cannot silently change their denotation.

### 1.2 Polynomial generators and relations

For \(A=\mathbb Q[t_1,\ldots,t_g]/I\), compute a rational Gröbner basis. The quotient is finite-dimensional precisely when only finitely many monomials avoid divisibility by the leading monomials. Equivalently, the leading ideal has a pure power of every variable. Those bounds give a finite enumeration of the standard monomials. Reduce their pairwise products to obtain a table. Reduce a supplied expression by the same ideal to translate it into source coordinates.

This conversion is effective. The implementation checks finite-dimensionality rather than treating it as unverified input. It also handles the zero quotient. The certificate records the original generators and relations, normal-form basis, and exact coefficient vector; the checker recomputes the quotient from the original input. It does not accept a producer's claimed normal form on trust. No polynomial-time bound for Gröbner conversion is asserted. SymPy's documented `groebner`, `is_zero_dimensional`, and `reduce` operations are used [S1].

### 1.3 Rational operator generators

The input consists of finite square rational matrices. Check that they commute. Starting with the identity, repeatedly multiply the current basis matrices by the supplied generators and retain an independent result. For matrices of order \(h\), at most \(h^2\) independent matrices can be retained. Closure therefore terminates. Each retained matrix has a recorded polynomial word in the original generators.

Equality means equality of operators on the entire supplied rational vector space. The resulting algebra table is an equivalent presentation of that operator algebra. Readback gives both the coefficient vector and a linear combination of the recorded words. The original action remains an eligible faithful action; converting to a regular action is not required for every query.

### 1.4 Response-family input

The input gives \(p,q\), a rational spanning list for the permitted coefficient matrices \(\mathcal L\le\operatorname{Mat}_{p\times q}(\mathbb Q)\), and a finite list of permitted changes \((h,k)\). The response space is

\[
 \mathcal F_{\mathcal L}=
 \{a+b^Ts+c^Tt+s^TMt:M\in\mathcal L\}.
 \tag{4}
\]

Constants and all linear coefficients are unrestricted. An omitted matrix list means the full matrix space; omitted settings mean the separate coordinate changes. Dependent matrix lists are reduced without changing their span. The exact finite-change matrices on this whole response space are constructed, then their generated unital algebra is computed as in Section 1.3.

Thus the native equality is equality on **every permitted response**, not equality on a finite training set. If the supplied changes generate a proper subalgebra, the producer uses that subalgebra. It does not add unavailable operations. Readback includes an expression in the supplied changes and, for a nonzero difference, an actual legal polynomial response and a rational setting with a nonzero observed difference. Section 8 proves this witness construction.

An input described only by a black-box evaluator with no exact finite-dimensional law or completeness promise is outside these input formats. Finite samples alone cannot certify identities on an unrestricted family.

## 2. The universal construction and the primitive reader

For every finite-dimensional unital algebra, use

\[
 \rho(a):A\longrightarrow A,\qquad v\longmapsto av.
\]

It is faithful because \(\rho(a)1=a\). Its rational dimension is \(N=\dim_{\mathbb Q}A\). A compiled action remains faithful for operations selected after compilation.

A point in this drawing names a **basis coordinate of a rational state vector**. A probe is a specified state vector, usually \(e_j\). An arrow of weight \(r\) contributes \(r\) times its incoming value. Several arrows can contribute to the same output, where their values add. An operation may therefore split and add amplitudes. It need not send one point to one point.

The primitive operations are exact label inspection, rational addition and multiplication, copying an incoming value, and adding values at a common endpoint. Their costs are charged separately from topology. Addition of operations superposes their arrows and adds parallel weights. Composition concatenates the two arrow diagrams. For input \(j\) and output \(i\), its response is

\[
 \sum_k\rho(a)_{ik}\rho(b)_{kj}.
 \tag{5}
\]

An absent route contributes zero. Existing routes can also sum to zero. Hence “there is no route” is a sufficient zero test, not a necessary one. Eliminating intermediate coordinates by (5) and collecting parallel arrows gives a complete equality test for this reader language. It also gives a finite proof transcript.

For a post-compilation query \(a\ne b\), select a nonzero entry of \(\rho(a-b)\), say row \(i\), column \(j\). Probe \(e_j\) and read coordinate \(i\). Faithfulness guarantees that the search succeeds. The certificate gives \(a-b\) in original source coordinates, \(e_j\), the full response, and its nonzero coordinate. For equality it gives the zero source vector and the checked normalization.

An algebra-valued probe is a different, explicitly related notion: a homomorphism \(\phi:A\to B\). Its regular action gives rational matrix probes. A family \((\phi_r)\) separates all operations exactly when the intersection of its kernels is zero. The identity \(A\to A\) always works. The more informative constructions below find simpler targets and explain their multiplication.

## 3. Why the elementary point types change

### 3.1 Two scalar values versus first variation

For \(z^2=1\),

\[
 a+bz\longmapsto(a+b,a-b)
\]

is an isomorphism with \(\mathbb Q^2\). Readback is \(a=(r+s)/2\), \(b=(r-s)/2\). The executable discovers simultaneous rational evaluations whenever the source is isomorphic to \(\mathbb Q^N\), even in a hidden basis.

For \(z^2=0\), every homomorphism to \(\mathbb Q\) kills \(z\). The dual-number probe instead retains \(a+b\epsilon\), with \(\epsilon^2=0\). In the ordered basis \((1,\epsilon)\), multiplication is

\[
 \begin{pmatrix}a&0\\b&a\end{pmatrix}.
\]

The coefficient \(b\) is an exact first-order coordinate. It is not an approximation obtained by choosing a small real step.

### 3.2 Every single-axis jet misses the mixed effect

Let \(B_r=\mathbb Q[t]/(t^r)\), with \(r\ge1\). If a nonzero element has least nonzero degree \(v\), its square has least nonzero degree \(2v\) when \(2v<r\), with nonzero leading coefficient. Therefore

\[
 u^2=0\quad\Longrightarrow\quad
 u\in(t^{\lceil r/2\rceil}).
\]

Any two such elements have product zero. Every homomorphism

\[
 \mathbb Q[x,y]/(x^2,y^2)\longrightarrow B_r
\]

kills \(xy\). This remains true for an arbitrary family of these probes: \(xy\) belongs to every kernel.

The sufficient replacement is the square \(\mathbb Q[e,f]/(e^2,f^2)\). Its basis is \((1,e,f,ef)\). Sending \(x\) to \(e\) and \(y\) to \(f\) preserves the nonzero mixed response. Both routes \(1\to e\to ef\) and \(1\to f\to ef\) are visible. Imposing \(xy=0\) deletes the mixed coordinate and both second steps, leaving the three-dimensional regular action. This deletion is justified by a zero law. Identifying two **nonzero** composites instead requires retaining their common response.

The prohibition concerns algebra homomorphisms into a particular single-axis algebra. A reader who compares scalar evaluations at several independent settings is not restricted to that kind of homomorphism. Four finite samples can recover a mixed change; Section 8 explains why there is no contradiction.

![Figure 1. Scalar, first-order, and mixed probes.](figures/01-probe-controls.svg)

## 4. Faithful dimensions and what they do not measure

Let \(I\) be a square-zero ideal of rational dimension \(d\) in an algebra acting faithfully on \(V\). Put \(W=IV\). Then \(IW=0\), so each \(a\in I\) induces a map \(V/W\to W\). If that map is zero, the whole action of \(a\) is zero; faithfulness gives \(a=0\). Thus

\[
 d\le \dim W(\dim V-\dim W)
 \le\left\lfloor\frac{(\dim V)^2}{4}\right\rfloor.
 \tag{6}
\]

For \(A=\mathbb Q\oplus I\), this is sharp. Choose positive \(u,w\) with \(uw\ge d\) and minimal \(u+w\). Assign the \(d\) ideal basis vectors to distinct matrix units \(U\to W\) and make them kill \(W\). The unit is the identity. The ideal matrices are independent, and their products vanish. Since the largest product with sum \(n\) is \(\lfloor n^2/4\rfloor\),

\[
 \min\dim V=\lceil2\sqrt d\rceil\quad(d\ge1).
 \tag{7}
\]

For \(d=0\), \(\mathbb Q\) acts faithfully in dimension one. The executable discovers the square-zero ideal as the kernel of the normalized regular trace and checks that all its products vanish before using (7).

For the independent mixed family, tensor the two actions from (7). Tensoring the injective linear maps into endomorphism spaces stays injective over a field, and
\(\operatorname{End}(V)\otimes\operatorname{End}(W)\cong\operatorname{End}(V\otimes W)\).
Consequently the faithful dimension is at most

\[
 \sigma(p)\sigma(q),\quad \sigma(d)=\lceil2\sqrt d\rceil,
\]

versus regular dimension \((p+1)(q+1)\). The mixed ideal has dimension \(pq\), so (6) gives a lower bound \(\sigma(pq)\). The larger square-zero ideals \(X\oplus Z\) and \(Y\oplus Z\) strengthen it to \(\sigma(pq+\max(p,q))\). Exact minimality of the tensor action is not asserted.

Over a coefficient field of rational degree \(k\), the corresponding upper and basic lower bounds are

\[
 k\sigma(p)\sigma(q),\qquad \sigma(kpq).
 \tag{8}
\]

They give \(\Theta(\sqrt{pq})\) for fixed \(k\). The restriction to fixed field degree matters.

A generic source element still has \(1+k(p+q+pq)\) freely chosen rational coefficients. A figure of its compressed action must retain those coefficients or an encoding charged for the same information. The small number of state coordinates does not erase them. More formally, allowing each of \(N\) independent coefficients to range over \(B\)-bit nonnegative integers gives \(2^{NB}\) distinct operations; an injective binary encoding needs at least \(NB\) bits in the worst case. One large numeral cannot avoid that charge. Section 10 counts the actual translations and storage.

## 5. The exact square-probe criterion and its failure

Suppose a split has been derived, with

\[
 A=\mathbb Q1\oplus X\oplus Y\oplus Z,
 \quad Z=(X\otimes Y)/R,
 \quad X^2=Y^2=Z(X+Y+Z)=0.
\]

Let \(\mathcal L=R^\perp\) be the dual mixed-response space, using entrywise matrix pairing. A square probe

\[
 x_i\mapsto a_i e,\qquad y_j\mapsto b_j f
\]

is admissible exactly when \(ab^T\in\mathcal L\). Its mixed response is that rank-at-most-one matrix. Such probes separate the mixed ideal if and only if

\[
 \operatorname{span}_{\mathbb Q}\{ab^T:ab^T\in\mathcal L\}=\mathcal L.
 \tag{9}
\]

Indeed, the common kernel in \(Z=\mathcal L^*\) is the annihilator of the displayed span. Add first-order dual probes if the selected mixed probes miss a direction of \(X\) or \(Y\). The producer checks the joint map's rank and adds exactly the additional first-order probes needed by its greedy independence test.

For these square-zero groups, allowing all homomorphisms to the rational square does not evade the restriction. A square-zero element has form \(\alpha e+\beta f+\gamma ef\) with \(\alpha\beta=0\). The projection of a linear square-zero subspace is contained in one of the two axes: if it had a vector on each axis, their sum would have nonzero square. Thus the images of \(X,Y\) either use opposite axes, giving a rank-one mixed response, or give zero mixed response. The \(ef\) coordinates do not alter products.

### 5.1 One identification

Under only \(x_1y_1=x_2y_2\),

\[
 \mathcal L=\left\{\begin{pmatrix}u&v\\w&u\end{pmatrix}\right\}
 =\operatorname{span}\left\{E_{12},E_{21},
 \begin{pmatrix}1&1\\1&1\end{pmatrix}\right\}.
\]

All three displayed matrices have rank one. The resulting three square probes jointly separate the entire eight-dimensional algebra. They have a regular direct-sum action of dimension 12. Both identified diagonal products remain nonzero in the all-ones probe.

The code's positive discovery is not limited to this coordinate choice. For any single nonzero mixed relation matrix \(R_0\), it constructs a rank-one spanning list for the hyperplane \(\langle R_0\rangle^\perp\). Use \(a=e_i\), \(a=e_i+e_j\), and a basis of \(\ker R_0^T\); for each, use a basis of \(\ker(a^TR_0)\) for \(b\). Every \(ab^T\) is admissible. To prove spanning, suppose \(N\) annihilates every candidate. The kernel candidates give \(\ker R_0^T\subseteq\ker N^T\). Hence \(N^T=T R_0^T\) on its image. The basis and pair-sum candidates force \(T\) to have the same eigenvalue on every independent image direction; in rank one there is already only one such direction. Thus \(N\) is a multiple of \(R_0\). The candidate span has exactly the required annihilator.

### 5.2 The added law destroys this device

With \(x_1y_2=-x_2y_1\) added,

\[
 \mathcal L=\left\{\begin{pmatrix}u&v\\-v&u\end{pmatrix}:u,v\in\mathbb Q\right\},
 \qquad\det=u^2+v^2.
\]

Over \(\mathbb Q\), determinant zero forces \(u=v=0\). Every rational square probe therefore kills both mixed effects, although the source distinguishes them. This is an exact obstruction for the specified device, not a failed finite search.

Repair it with \(K=\mathbb Q(i)\) and

\[
 x_1=\epsilon,\quad x_2=i\epsilon,\quad
 y_1=\eta,\quad y_2=-i\eta
 \quad\text{in }K[\epsilon,\eta]/(\epsilon^2,\eta^2).
 \tag{10}
\]

The images of \(1,x_1,x_2,y_1,y_2,z=x_1y_1,w=x_1y_2\) are rationally independent. In four rational planes, the following equalities describe only the block from the value plane to the mixed plane. Here \(I,J\) are maps between those two planes, not the algebra unit or the global action identity:

\[
 x_1y_1=I,\quad x_2y_2=J(-J)=I,
 \qquad x_1y_2=-J,\quad x_2y_1=J
\]

at the mixed endpoint. Both \(-J\) and \(J\) are nonzero, and their sum vanishes. The new reader operation is a quarter-turn on an exact rational pair, reused along every relevant route.

For arbitrary rational \(a,b,c,d\), the same diagram proves

\[
 (ax_1+bx_2)(cy_1+dy_2)
 =(ac+bd)z+(ad-bc)w.
 \tag{11}
\]

No separate query table is needed. Under just the first relation, applying the second cancellation would be wrong: \(x_1y_2+x_2y_1\ne0\).

![Figure 2. The coupled square reuses one rational quarter-turn.](figures/02-coupled-quarter-turn.svg)

## 6. Discovering the field and the split from the laws

Here is the structural criterion, including a successful procedure rather than a search for arbitrary faithful matrices.

**Theorem 1 — intrinsic field-tensor discovery.** For every valid finite rational algebra table, the following procedure terminates. It accepts precisely the algebras (1) with \(K=\mathbb Q\) or a quadratic number field. On acceptance it returns the recovered field, a source-coordinate isomorphism, the action (2), and elementary composition rules. On rejection the regular construction remains available.

1. Form the trace pairing \(G(a,b)=\operatorname{Tr}(L_aL_b)\) and let \(\mathfrak m=\ker G\). Require codimension one, \(\mathfrak m^3=0\ne\mathfrak m^2\), and \(\operatorname{Ann}_{\mathfrak m}(\mathfrak m)=\mathfrak m^2\). All requirements are checked by rational spans and products. Set \(V=\mathfrak m/\mathfrak m^2\), \(Z=\mathfrak m^2\), and derive the symmetric multiplication \(\beta:V\times V\to Z\).
2. Solve the linear equations for the centroid

   \[
   C=\{(c,d):\beta(cv,w)=\beta(v,cw)=d\beta(v,w)\}.
   \tag{12}
   \]

   Require that \(C\) is \(\mathbb Q\) or a quadratic field \(K\). In degree two, subtract the scalar trace from a nonscalar generator to obtain \(H\) with \(H^2=\delta I\), where \(\delta\in\mathbb Q\) is not a rational square. Check the same law on \(Z\). If \(\delta\) is minus a rational square, normalize to \(\delta=-1\).
3. Independently solve the linear equations

   \[
   \mathcal S=\{T:\beta(Tv,w)+\beta(v,Tw)=0\}.
   \tag{13}
   \]

   Require \(\dim_{\mathbb Q}\mathcal S=[K:\mathbb Q]\). Select a nonzero \(T\); require that \(T^2=k^2\) in \(C\), with nonzero \(k\in K\). Compute that square root exactly, set \(S=k^{-1}T\), and verify \(S^2=I\), \(K\)-linearity, and (13).
4. Recover \(X=\ker(S-I)\), \(Y=\ker(S+I)\). Require both nonzero. Greedily construct \(K\)-bases by taking independent field orbits. Check that \(X\otimes_KY\to Z\) is an isomorphism. Lift the chosen bases to \(\mathfrak m\), retaining the exact source-coordinate matrix and its inverse.

**Sufficiency.** The two eigenspaces span \(V\). Applying (13) to two vectors in the same eigenspace gives \(2\beta=0\), so both within-group products vanish. Equation (12) makes the cross product \(K\)-bilinear. The final isomorphism specifies all mixed products. Changing a lift by an element of \(Z\) does not change multiplication because \(\mathfrak mZ=0\). Together with the actual unit, the lifts identify the source with (1).

**Necessity.** In (1), the trace pairing is \(N\lambda\mu\), so its kernel is exactly \(X+Y+Z\). The stated radical and annihilator conditions hold. Write a centroid endomorphism in blocks on \(X\oplus Y\). The zero within-group products force its off-diagonal blocks to be zero: a nonzero pure tensor over a field is nonzero. The remaining condition is

\[
 a(x)\otimes y=x\otimes b(y).
\]

Varying basis vectors and their \(K\)-multiples forces \(a,b\) to be multiplication by the same element of \(K\). Thus \(C=K\). For a skew map, evaluating (13) on \((x,0),(x,0)\) similarly kills its off-diagonal blocks, and the mixed condition gives

\[
 \mathcal S=K\operatorname{diag}(I_X,-I_Y).
\]

Every selected nonzero \(T\) consequently has the required square and gives one of the two signed splitters. This proves success for every rational change of coordinates of every member, rather than merely for the examples.

For a quadratic field the square-root step is elementary. To solve
\((u+vH)^2=a+bH\), if \(b=0\) test \(u^2=a\) or \(v^2=a/\delta\). Otherwise test the rational square root of \(a^2-\delta b^2\), use \(u^2=(a\pm\sqrt{a^2-\delta b^2})/2\), and \(v=b/(2u)\); verify the result. The test terminates in both success and failure cases.

The same theorem extends mathematically to arbitrary number fields by constructing the centroid field, identifying \(\kappa=T^2\in C\), and factoring the polynomial \(t^2-\kappa\) over \(C\). The supplied structural implementation deliberately supports degrees one and two. Arbitrary finite input algebras still have the fully implemented regular fallback.

### The family drawing obtained from the theorem

Pack \(p\) directions into distinct matrix cells \(U_X\to W_X\), and \(q\) into cells \(U_Y\to W_Y\). The rational module is the restriction of scalars of

\[
 (U_X\oplus W_X)\otimes_K(U_Y\oplus W_Y).
\]

Its four stages are \(U_X\otimes U_Y\), \(W_X\otimes U_Y\), \(U_X\otimes W_Y\), and \(W_X\otimes W_Y\). An \(X\) step changes the first stage index; a \(Y\) step changes the second. A second step of the same kind, or a third radical step, has no route.

For a discovered field coefficient \(h\), the figure supports the uniform rules

\[
 X(hx)Y(y)=X(x)Y(hy),\qquad
 X(Hx)Y(Hy)=\delta X(x)Y(y).
 \tag{14}
\]

For \(\delta=-1\), the second rule exposes additive cancellation between nonzero composites. Equation (14) holds at every interface of the connected grid \(K_{p,q}\); the quarter-turn is shared across its rows and columns. The producer records the factor addresses, the one field-multiplication rule, and the source translations. It does not store answers for selected future products.

![Figure 3. Compressed action dimension and explicit coefficient storage.](figures/03-compressed-grid.svg)

## 7. Coupled quotients: a repair and a stronger connected family

### 7.1 General exact repair after a recovered split

The preceding discovery up to the tensor-isomorphism test also recognizes a class of split mixed quotients. The executable verifies the recovered split and all its products even when the cross map has a kernel. It does not use the independent tensor action when a relation would make that action ill-defined.

Use rational bases of the recovered \(X,Y\), including both coordinates of every quadratic-field direction, and a rational dual basis of \(Z\). For each such functional \(\ell\in Z^*\), form

\[
 M_\ell(i,j)=\ell(x_iy_j),\qquad M_\ell=C_\ell F_\ell,
 \quad r_\ell=\operatorname{rank}M_\ell.
\]

Use the rational test algebra

\[
 T_r=\mathbb Q1\oplus\mathbb Q^r_e\oplus\mathbb Q^r_f\oplus\mathbb Qz,
 \qquad e_af_b=\delta_{ab}z,
 \quad e_ae_b=f_af_b=z\operatorname{rad}T_r=0.
 \tag{15}
\]

Send \(x_i\) to row \(i\) of \(C\) in the \(e\)-coordinates, \(y_j\) to column \(j\) of \(F\) in the \(f\)-coordinates, and \(z'\) to \(\ell(z')z\). Rank factorization proves multiplicativity. The \(\ell\)'s separate \(Z\); add first-order probes if needed to separate \(X,Y\). The unit is already distinguished. The joint algebra map is therefore injective, and its regular direct-sum action is faithful.

The primitive reader sees

\[
 (\alpha,u,v,w)(\alpha',u',v',w')=
 (\alpha\alpha',\alpha u'+\alpha'u,\alpha v'+\alpha'v,
 \alpha w'+\alpha'w+u\cdot v'+u'\cdot v).
 \tag{16}
\]

Each channel contributes an explicitly signed product to a common endpoint. The reader adds them. The rank-one terms of a factorization need **not** individually respect the source relations; splitting them into separately valid scalar-square probes would be an invalid inference. The aggregate rank-\(r\) probe is the additional resource. A certified left inverse of the joint probe map translates the composed marks back into the original source basis. The executable's `read_split_composition` uses (16) and that inverse; it does not use a source product lookup or a full action-matrix product to read the answer.

In the complex small control, two rank-two rational contraction probes are another attainable repair. The shared complex square is more economical than that particular direct sum and exposes the repeated quarter-turn rule. Both are available to a symbolic baseline.

### 7.2 A connected family with cross-cell identifications

For \(K=\mathbb Q\) or a quadratic field and \(m\ge2\), let \(X=K^m\), \(Y=K^m\), keep all off-diagonal products independent over \(K\), and impose

\[
 x_1y_1=x_2y_2=\cdots=x_my_m=z\ne0.
 \tag{17}
\]

Its rational dimension is \(1+[K:\mathbb Q](m^2+m+1)\), which is \(m^2+m+2\) for \(K=\mathbb Q\). Its nonzero-product incidence graph is the connected \(K_{m,m}\). The \(m-1\) independent relations identify products from different cells. This is not a direct sum of isolated test blocks.

Its mixed-response space over \(K\) is the matrices with equal diagonal entries, spanned by the off-diagonal matrix units and the all-ones matrix, all rank one over \(K\). For \(K=\mathbb Q(i)\), every rational scalar-square probe kills the entire mixed ideal: each rational two-by-two cell restriction has rank at most one and determinant \(u^2+v^2\), so it is zero. Squares over \(K\) repair this, using the same rational quarter-turn at every cell and at the common diagonal output. The diagram gives a uniform inference for every newly supplied \(a_1,\ldots,a_m\):

\[
 \sum_i a_ix_iy_i=\Bigl(\sum_i a_i\Bigr)z.
 \tag{18}
\]

For a new product \((\sum_i u_ix_i)(\sum_jv_jy_j)\), read off-diagonal coefficients \(u_iv_j\), and the common diagonal coefficient \(\sum_i u_iv_i\). Both nonzero identifications and additive cancellations are exposed on one fixed drawing. On the independent source, (18) is false: the diagonal endpoints are distinct. Deleting all those routes would also be false in (17), since each \(x_iy_i\) is nonzero.

**Theorem 2 — recovery of the merged diagonal.** From any rational presentation isomorphic to this family, the split procedure succeeds and a terminating exact procedure recovers coordinates satisfying (17), using rational or quadratic-field arithmetic as discovered. No preferred pairing of directions is supplied.

To see the split criterion, write the mixed forms as \(H_M=\left(\begin{smallmatrix}0&M\\M^T&0\end{smallmatrix}\right)\), with \(M\) ranging over the equal-diagonal space. It includes \(I\) and every off-diagonal matrix unit. Substituting these forms in (12) and (13) forces, respectively, a common scalar on the two groups and opposite scalars on them. Over \(K\), the centroid and skew space are the required one-dimensional spaces. Under restriction to \(\mathbb Q\), the centroid is precisely \(K\), and the skew space is \(K\operatorname{diag}(I,-I)\). To justify passage back to \(K\), the nondegenerate bimap makes centroid maps commute, and (12)–(13) imply that skew maps commute with the centroid. The recovered eigenspaces therefore give \(X,Y\). More explicitly, for a skew block matrix, the form \(M=I\) makes its two off-diagonal blocks skew and the diagonal blocks opposite transposes. Substitution of every \(E_{ij}\), \(i\ne j\), kills the off-diagonal blocks and makes the remaining block commute with every off-diagonal matrix unit, hence with their products \(E_{ii}\), so it is scalar. For a centroid map, the zero within-group products already kill the off-diagonal blocks; \(I\) and the same matrix units then force a common scalar. For the restriction-of-scalars assertion, balancing gives \(\beta(cdv,w)=c_Zd_Z\beta(v,w)=d_Zc_Z\beta(v,w)\); surjectivity and nondegeneracy make centroid maps commute. Also \(\beta((Th-hT)v,w)=0\) for a skew map \(T\) and centroid scalar \(h\), by (12)–(13), so \(T\) commutes with \(K\).

Here is the remaining coordinate recovery. Let \(R\le X\otimes_KY\) be the kernel, of dimension \(m-1\) over \(K\). For \(m=2\), its nonzero matrix is invertible and a left-right coordinate change sends it to \(\operatorname{diag}(1,-1)\). For \(m\ge3\), find an invertible \(R_0\in R\). Such a matrix exists; in the promised coordinates use \(\operatorname{diag}(1,\ldots,1,-(m-1))\). Testing coefficient vectors in \(\{0,\ldots,m\}^{m-1}\) is sufficient: its determinant is a nonzero polynomial of degree at most \(m\), and a nonzero polynomial of that degree cannot vanish on this whole grid.

The matrices \(RR_0^{-1}\) commute and are simultaneously diagonalizable over \(K\). Their joint eigenspaces are one-dimensional for \(m\ge3\). In promised coordinates, write \(R_0=\operatorname{diag}(r_1,\ldots,r_m)\), with every \(r_i\ne0\). The relation-operator hyperplane is \(\sum r_i d_i=0\); it separates coordinates \(i,j\), since \(e_i-e_j\) cannot be a multiple of \(r\) when \(m\ge3\). Recover the eigenspaces by characteristic-polynomial factorization over the recovered field and exact kernel intersections. If \(P\) is their basis, take the preliminary \(Y\)-basis \((P^{-1}R_0)^T\). The kernel becomes a diagonal hyperplane. Its annihilator has no zero coordinate. Scaling the \(Y\)-basis by the reciprocal annihilator coefficients turns that hyperplane into the trace-zero diagonal matrices, exactly (17). Finally verify the full claimed multiplication table in original source coordinates.

The search bound is explicit and may be exponential in \(m\); no cheap recovery is assumed. This theorem covers an unbounded connected family with dependent cross products, including arbitrary changes mixing the two groups. The module `merged.py` implements both the rational and quadratic-field versions, including hidden Gaussian inputs with \(m\ge3\). Its output is an explicit rational source-coordinate isomorphism. The quarter-turn and the common diagonal sum are then reused across an unbounded connected family with dependent cross products.

![Figure 4. Cross-cell identifications retain a common nonzero output.](figures/04-merged-diagonal.svg)

## 8. Entering from actual response laws

Let

\[
 X_hf=f(s+h,t)-f(s,t),\qquad
 Y_kf=f(s,t+k)-f(s,t).
\]

Direct substitution in (4) gives

\[
 X_hX_{h'}=0,\quad Y_kY_{k'}=0,\quad
 X_hY_kf=h^TMk.
 \tag{19}
\]

With all pure coordinate changes available, the algebra is

\[
 \mathbb QI\oplus\mathbb Q^p_X\oplus\mathbb Q^q_Y\oplus\mathcal L^*.
 \tag{20}
\]

Constants separate the identity, linear responses separate the first-order directions, and \(\mathcal L\) separates its dual. This proves faithfulness on the whole response family and identifies the mixed relations as \(\mathcal L^\perp\).

A simultaneous change satisfies

\[
 \Delta_{(h,k)}=X_h+Y_k+X_hY_k,\quad
 \Delta_{(h,k)}^2=2X_hY_k,\quad
 \Delta_{(h,k)}-\tfrac12\Delta_{(h,k)}^2=X_h+Y_k.
 \tag{21}
\]

If the supplied settings span \(\mathbb Q^{p+q}\), their truncated logarithms in (21) recover all pure axes by rational linear solving. Otherwise the finite operator-closure calculation gives the actual generated subalgebra. In either case all products of three changes are zero.

### A legal response for every nonzero query

In full normal coordinates write

\[
 D=\lambda I+\sum_i u_iX_i+\sum_jv_jY_j+\ell.
\]

If \(\lambda\ne0\), choose \(f=1\). Otherwise, if some \(u_i\ne0\), choose \(f=s_i\); if some \(v_j\ne0\), choose \(f=t_j\). In the remaining case choose a basis matrix \(M_r\in\mathcal L\) with \(\ell(M_r)\ne0\), and let \(f=s^TM_rt\). At the origin the observed difference is respectively \(\lambda,u_i,v_j,\ell(M_r)\). Every response is legal by construction. The same argument applies to the normal coordinates of an operation in a generated subalgebra.

The general executable can instead select a nonzero matrix column on the response basis and scan the finite determining grid \(s\in\{0,e_i\}\), \(t\in\{0,e_j\}\). This also terminates: zero on that grid forces every constant, linear, and mixed coefficient to be zero. The response checker rebuilds the entire family and checks membership and the actual observed value.

For the requested examples:

| Permitted matrices | Operation | Exact outcome or legal witness |
|---|---|---|
| All matrices | \(X_1Y_1-X_2Y_2\) | Nonzero on \(f=s_1t_1\), value 1 |
| \(M_{11}=M_{22}\) | Same operation | Zero on every permitted response |
| Only that diagonal constraint | \(X_1Y_2+X_2Y_1\) | Nonzero on \(f=s_1t_2\), value 1 |
| Also \(M_{12}=-M_{21}\) | Same operation | Zero on every permitted response |
| Both constraints | \(X_1Y_1\) | \(f=s_1t_1+s_2t_2\), value 1 |
| Both constraints | \(X_1Y_2\) | \(f=s_1t_2-s_2t_1\), value 1 |
| Both constraints | \((X_1+X_2)(Y_1-Y_2)\) | Last response gives \(-2\) |

These are substitutions into (19), and are reproduced in the saved transcripts. The witness \(s_1t_2\) is not permitted after the skew constraint is imposed; a witness cannot be transported across that change without checking legality.

The evaluator baseline reads a mixed coefficient with the exact stencil

\[
 f(e_i,e_j)-f(e_i,0)-f(0,e_j)+f(0,0).
 \tag{22}
\]

For supplied settings \(v,w\), the corresponding stencil uses \(0,v,w,v+w\). These are four scalar evaluator calls, plus setting construction and subtraction. They are linear observations after an operation acts, not algebra characters on the operation algebra. Scalar sampling at independent settings therefore remains sufficient even when every scalar-square algebra probe fails.

## 9. Source-to-reading transcripts and hidden presentations

The builder receives only the input laws. In the hidden polynomial fixtures define, solely for this explanatory transcript,

\[
 u_1=x_1+y_1,\ u_2=x_1-y_1,\
 u_3=x_2+y_2,\ u_4=x_2-y_2.
\]

The inverse formulas are \(x_1=(u_1+u_2)/2\), \(y_1=(u_1-u_2)/2\), \(x_2=(u_3+u_4)/2\), \(y_2=(u_3-u_4)/2\). Supply the ideal

\[
 I_0=(u_1u_2,u_3u_4,u_1^2+u_2^2,u_3^2+u_4^2,
 u_1u_3+u_2u_4,u_1u_4+u_2u_3).
\]

Then supply either \(I_0\), \(I_1=I_0+(u_1^2-u_3^2)\), or \(I_2=I_1+(u_1u_3-u_2u_4)\). Their exact quotient dimensions are 9, 8, and 7. They give the independent source, the diagonal identification, and the coupled complex source. The grouping is absent from the input, and none of the four named generators in the coupled source is square-zero. The supplied tests recover the three readings from these ideals.

In the coupled source, take the new query

\[
 D=(x_1+x_2)(y_1-y_2).
\]

1. Translate the original expression through the recorded source-to-reading matrix.
2. The first arrow has label \(I+J\); the second also has label \(I+J\), since \(y_2\) has label \(-J\).
3. Compose: \((I+J)^2=I+2J+J^2=2J\).
4. Apply to the rational pair \((1,0)\): the mixed response is \((0,2)\), so the operation is nonzero.
5. Since \(w=x_1y_2\) has label \(-J\), read back \(D=-2w\).

An explicit certificate in the original \(x,y\) polynomial coordinates is

\[
 D+2x_1y_2=(x_1y_1-x_2y_2)+(x_1y_2+x_2y_1).
 \tag{23}
\]

In the hidden coordinates, \(z=u_1^2/2\), \(w=-u_1u_4/2\), so \(D=u_1u_4\). A certificate using precisely the supplied hidden relations is

\[
 D-u_1u_4=
 \tfrac14\bigl[2(u_1^2-u_3^2)-(u_1^2+u_2^2)+(u_3^2+u_4^2)
 -2(u_1u_4+u_2u_3)\bigr].
 \tag{24}
\]

Here (24) is interpreted after substituting the four inverse linear formulas into \(D\). It can be expanded directly; its right side belongs to \(I_1\). Thus \(D=u_1u_4\) already follows from the diagonal identification. The further readback \(u_1u_4=-2w\) uses the additional skew law in \(I_2\). The executable checks the equality in the exact quotient, so no diagram label is accepted as an unchecked source assertion.

The test sources also apply invertible rational basis changes mixing the unit, first-order directions, and mixed products. The resulting multiplication tables omit the change-of-basis matrix. Discovery sees only those tables. Certificates return the recovered matrix and inverse, and query witnesses are returned in that supplied table basis.

## 10. Costs, probe selection, and comparison on the same task

Let \(N\) be source dimension, \(n\) faithful rational action dimension, \(r=\dim V\), \(s=\dim Z\), and \(B\) a bound on the bit lengths currently being operated on. Counts below are rational arithmetic counts; bit complexity additionally charges the lengths of numerators and denominators. Neither large integers nor arbitrary field elements are unit-cost hidden labels.

| Stage | Charged information and work |
|---|---|
| Read a dense multiplication table | \(N^3\) rational coefficients; bit length of each is charged |
| Normalize polynomial input | Original relations, Gröbner computation, standard monomials, and all required reductions; no polynomial-time claim |
| Normalize \(h\)-order operator input | Matrix entries and exact closure/rank calculations; at most \(h^2\) retained basis matrices |
| Recover the split | Derived \(s\) symmetric \(r\)-by-\(r\) forms; linear systems with \(r^2\) unknowns; the implementation reports its exact equation counts |
| Recover a quadratic coefficient rule | Rational centroid basis, \(\delta\), its actions on both spaces, the splitter, and exact square-root checks |
| Recover merged diagonals | The kernel, determinant search, eigenspaces, rescaling, and final source checks; determinant search has the explicit finite exponential bound in Theorem 2 |
| Source-to-reading conversion | A dense \(N\)-by-\(N\) rational matrix, plus its inverse if stored: up to \(2N^2\) coefficients; \(O(N^2)\) arithmetic per dense query conversion |
| A generic grid operation | \(1+k(p+q+pq)\) rational coefficients; \(O(p+q)\) factor addresses; the shared field rule; source translations |
| Expanded action basis | Up to \(Nn^2\) coefficient slots per stored list; every copy and every candidate is charged, and the actual nonzero counts are reported |
| A sparse individual action | Every nonzero entry, its input/output indices, and coefficient bit lengths |
| Rank-factor probes | All factor matrices, source-to-probe maps, target rules, and the source-readback left inverse; its dense and nonzero sizes are reported |
| Choose a witness after conversion | Up to \(N\) coefficient inspections in structured coordinates, or \(n^2\) entries for a materialized general matrix; a precomputed index costs its construction and maintenance |
| Read a selected isolated grid coefficient | A known input/output address and its \(k\) rational field coordinates; constant arithmetic for \(K=\mathbb Q(i)\) |
| Read a full output vector | All used nonzero arrows and additions; an isolated-coordinate bound is not a bound for this larger task |
| Compose generic grid operations | \(O(pq+p+q)\) field operations using (1), plus translations; for \(K=\mathbb Q(i)\), four rational products and two additions/subtractions suffice; direct multiplication for general \(\delta\) additionally scales by \(\delta\) |
| Read a rank-\(r_\ell\) mixed response | A dot product with \(r_\ell\) contributions; all signs and cancellations are counted |
| Check a proposed \(N\)-basis action | Every \(N^2\) product, identity, and rank of the \(n^2\)-by-\(N\) flattened matrix; after source validation, a dense bound is \(O(N^2n^3+N^3n^2+n^2N^2)\) rational operations |

The split implementation eliminates the centroid's output variables: its reported bound is \(s(r^2-s)\) equations with \(r^2\) unknowns, and the skew equations number \(sr(r+1)/2\). A dense elimination bound is the number of equations times the square of the number of unknowns. Sparsity can reduce the actual work, but it is not assumed in the bound. Computing and verifying the table itself remains charged; the implemented dense associativity check has an \(O(N^5)\) rational-arithmetic bound. The executable additionally records all serialized matrix arrays, duplicate coefficients, rational coefficient bit lengths, source-translation arrays, basis labels, and total compact-JSON bytes. This census counts the data actually stored, not an idealized factored encoding.

For structured witness selection, first test the scalar coefficient. Otherwise isolate an \(X\) coefficient by probing \(U_X\otimes W_Y\), or a \(Y\) coefficient by probing \(W_X\otimes U_Y\). If only mixed terms remain, choose the corresponding address from \(U_X\otimes U_Y\) to \(W_X\otimes W_Y\). Distinct packed matrix units give distinct addresses. After locating a nonzero field coefficient, at least one of its rational coordinates is nonzero. Selection is not free merely because the subsequent response is short.

The command-line tool validates the certificate afresh on each invocation. That verification cost is additional to the post-certification reader bounds above; a reader session retaining a verified certificate need not repeat discovery or checking. For an arbitrary expression, also charge its input length and evaluation. A straight-line expression with \(L\) arithmetic operations can be evaluated in normal coordinates using the multiplication table or the recovered formulas. The display does not get to pre-expand the expression for free.

### The symbolic competitors receive the same discoveries

| Baseline | Same-task capability and limitation |
|---|---|
| Direct evaluator | Four calls read a selected mixed effect; testing one response does not prove equality over the entire family |
| Exact finite-difference stencil | Implements (19)–(22), including simultaneous changes; can reuse the permitted matrix space and simplify zero third differences |
| Quotient-basis computation | Decides equality and produces the same normal coordinates; Gröbner preprocessing and source conversion are charged |
| Regular action | Always faithful; dimension \(N\); weighted-path reading is a complete interface |
| Primary decomposition | Exact local factors can separate an Artinian algebra; keeping only residue values loses nilpotents. Every algebra in (1) is local with residue \(\mathbb Q\), so splitting its scalar spectrum alone does not expose the mixed reading |
| Sparse matrix display | Supports the same signed path calculation; all entries and index lookups count |
| Tensor-factor recognition | May recover the same centroid, splitter, and packed tensor action; gets the same dimension bound |
| Rank-one span and higher-rank probes | Gets exactly (9), the positive span certificates, the determinant obstruction, field extensions, and contraction repairs |

No asymptotic advantage over these exact symbolic readers is claimed. The reusable content is the family rule and the correspondence between newly queried operations and its inputs. A user deciding how to work can choose the structured reading for repeated path/cancellation questions, `--prefer smallest` for the least dimension among emitted candidates, or `--prefer regular` for a uniform action. A tie is reported as a tie in the relevant costs; the mathematical answer and source witness do not depend on that choice.

## 11. Executable contract, figures, and limits

The archive supplies complete Python code, exact JSON examples, generated certificates, query/composition transcripts, SVG figures, and tests. It requires Python 3 and SymPy 1.14; no network is needed to run it once that dependency is installed.

From the extracted directory:

```sh
python -m unittest discover -s q144 -t . -p 'test_*.py' -v
python -m q144.demo results
python -m q144.producer produce q144/examples/response-coupled.json new-result --operation '(x1+x2)*(y1-y2)'
python -m q144.producer check q144/examples/response-coupled.json new-result/certificate.json
python -m q144.producer query q144/examples/response-coupled.json new-result/certificate.json --left '(x1+x2)*(y1-y2)' --right 0
python -m q144.producer compose q144/examples/response-coupled.json new-result/certificate.json --left 'x1+x2' --right 'y1-y2'
```

`produce` derives the input algebra, discovers eligible readings, emits all selected candidate data and costs, and draws the supplied operation. `check` rebuilds the original source and verifies identity, every product, faithfulness, all claimed primitive rules, and source readback. `query` can be run after compilation on an unfamiliar expression; response inputs also return a legal test polynomial. `compose` follows weighted paths, the field tensor rule, or aggregate dot products and translates the result to source coordinates.

### Verification of the delivered version

The final run passed **55 tests**, with zero failures, zero errors, and no skipped tests, using Python 3.12.16 and SymPy 1.14.0. The demo compiled **18 source inputs** and checked every emitted action certificate and all saved alternative-probe certificates. See `verification.json`, `tests.log`, and `results/summary.json`. These are exact algebraic checks; the implementation is not a Lean formalization.

| Verified input | Source dimension | Selected faithful action dimension | Reading |
|---|---:|---:|---|
| Square-zero ideal, dimension 9, hidden source basis | 10 | 6 | Optimal packed square-zero action |
| Independent 3-by-4 groups, hidden source basis | 20 | 16 | Discovered tensor action |
| Gaussian 2-by-2 field groups, hidden source basis | 17 | 18 | Shared quarter-turn tensor action; regular is smaller |
| Three identified Gaussian diagonal products, hidden source basis | 27 | 27 | Discovered shared field and common diagonal |

The checkers do not invoke discovery to validate a proposed explanation. In particular a faithful matrix action accompanied by false quarter-turn or layer labels is rejected. Altered signs, changed laws, false source maps, nonfaithful actions, and illegal response witnesses have rejection tests.

The guarantees are algebraic, not claims about unaided human perception. An exact reader is allowed the stated rational arithmetic, coordinate lookup, path tracing, and summation. The constructor does not claim a canonical orientation, a globally smallest faithful module, a shortest proof, or a universally best picture. General rational rank-one spanning is not decided by an algebraic-closure calculation: a positive rational spanning list is checkable, and the negative small control has its own proof. Other cases receive the terminating contraction or regular construction, rather than an unsupported assertion of impossibility.

The three linked project materials establish useful baselines: finite-subject coordinate discovery with a declared search policy [S2], a complete matrix-meaning graphical calculus after coordinates are selected [S3], and the requirement to return a source interpretation and retest a drawing when the laws change [S4]. The present construction supplies the missing discovery/readback for the infinite rational algebra families stated here.

### Coverage of the request

| Requested issue | Resolution |
|---|---|
| All abstract input forms and response entry | Section 1; exact converters and original-source checkers |
| Future operations, faithful action, source certificate | Section 2; injectivity and post-compilation witnesses |
| Scalar, jet, mixed-square, and changed-zero laws | Section 3 and Figure 1 |
| Square-zero minimum and growing independent dimensions | Section 4; packed actions and lower bounds |
| Rank-one criterion and the complex obstruction | Section 5; explicit span and sum-of-squares obstruction |
| Discover factors without supplied axes | Theorem 1; centroid and skew-space computation |
| Connected dependent mixed families and repairs | Section 7; general contraction probes and Theorem 2 |
| Nonzero identifications and additive cancellation | Equations (11), (14), (16), and (18) |
| Legal actual response for a nonzero query | Section 8; executable witness and legality checker |
| Hidden presentations and source-to-reading transcripts | Section 9 and saved JSON examples |
| Storage, translation, selection, reading, fair baselines | Section 10; actual counts in certificates |
| Executable producer/checker, figures, decision in a tie | Section 11 and the complete archive |

### References

- **[S1]** SymPy 1.14, [polynomial manipulation reference](https://docs.sympy.org/latest/modules/polys/reference.html), especially `groebner`, `GroebnerBasis.is_zero_dimensional`, and `GroebnerBasis.reduce`. The mathematical statements in this report are proved here; this reference identifies the implemented exact polynomial API.
- **[S2]** [Finite carrier discovery, pinned commit `cd180cd`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/cd180cd/tools/engines/algebraic_carrier_discovery), particularly `README.md` and `SCHEMA.md`.
- **[S3]** [Diagram calculus, pinned commit `cd180cd`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/cd180cd/tools/engines/diagram_calculus), `README.md`.
- **[S4]** [Develop a family of diagrams for one subject, pinned commit `cd180cd`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/cd180cd/docs/domain-problems/develop-a-subject.md).
- **Executable evidence:** `core.py`, `split_points.py`, `square_zero.py`, `structured.py`, `probes.py`, `merged.py`, `producer.py`, and the complete test suite in the accompanying archive. `verification.json` records the actual final run; the proof claims above do not depend on timing measurements.
