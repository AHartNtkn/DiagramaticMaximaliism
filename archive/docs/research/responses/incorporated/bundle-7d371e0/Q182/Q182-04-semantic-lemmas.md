# Exact semantic obligations behind the design procedure

These results establish the finite baseline and tests used by the procedure. They do not by themselves choose the independent brief's physical arrangement.

## 1. A finite strategy relation preserves permitted dependencies

Let U be a Cartesian product of finite universal-input domains, H a decidable legal-input predicate, and Y_j a finite domain for each required output y_j. Let D_j be the coordinates on which that output may depend. Write U_j for the Cartesian product of the domains indexed by D_j; the empty product has one element. A permitted strategy is a tuple of functions f_j:U_j→Y_j satisfying

    for every u with H(u), T(u, f_1(u|D_1), ..., f_m(u|D_m)).

For each pair (j,v), v∈U_j, introduce one value variable z_(j,v)∈Y_j. Instantiate each legal universal input u as the finite constraint

    T(u, z_(1,u|D_1), ..., z_(m,u|D_m)).

The conjunction of these constraints defines a finite relation R on all value variables. Then R is nonempty exactly when a permitted strategy exists.

Proof: a strategy assigns z_(j,v)=f_j(v), satisfying every constraint. Conversely, any satisfying assignment defines f_j(v)=z_(j,v), and each instantiated constraint verifies the original target at its corresponding legal u. In particular, repeated use of (j,v) refers to the same value. Duplicating that value per full input u would silently permit additional dependencies and can change the answer.

For a sequential quantified prefix over fixed nonempty finite domains, take D_j to be the preceding universal coordinates. Earlier existential outputs are already functions of those coordinates and add no independent permitted information. Nonemptiness permits arbitrary completion of strategy values at unreachable inputs. More general explicit dependency declarations are interpreted as the function semantics above, not silently converted to a different quantifier order. If empty quantified sorts are allowed, first evaluate their native vacuity rules; do not claim this prefix translation without that additional normalization. The independent test uses nonempty sorts.

There are at most the product over j of |Y_j| raised to |U_j| candidate strategies. Exhaustion therefore terminates when all input and output domains are finite and all predicates terminate. The cost can be prohibitive. An empty legal-input set creates no constraints, but an empty output domain with a nonempty U_j still prevents a total function f_j. These cases follow the declared function semantics; different vacuity conventions must be stated in a different native brief.

## 2. What local compatibility does and does not establish

Let V_i be finite coordinate sets, D_v the domain of coordinate v, and R_i a relation on V_i. Their natural join is the relation on V=union V_i consisting of the assignments a with a|V_i∈R_i for every i.

If selected rows a_i∈R_i agree on every intersection V_i∩V_j, their union is a well-defined assignment a on V and belongs to the join. Conversely, restricting a joined assignment supplies such an agreeing family. This equivalence is the precise gluing requirement.

Nonemptiness of every R_i does not assert that agreeing rows can be selected. Equality of their cardinalities does not assert that either. Even equality of all proper projections can fail to determine a joint relation: on three Boolean coordinates, the even and odd parity relations both project to the complete relation on every pair of coordinates, but are disjoint.

For a proposed decomposition of an already specified relation R, one always has R included in the natural join of its projections. The reverse inclusion is the substantive obligation. An assignment in the join but outside R is an explicit counterexample to the proposed decomposition. No theorem of independence follows merely from drawing separate panels.

## 3. Exact condition for reading through an observation map

Let I be the finite set of legal native instances, A a fixed domain of native witness handles, and W(i)⊆A the witnesses acceptable for i. Let O:I→V be all information made available to the reader. A deterministic decoder d:O(I)→A with d(O(i))∈W(i) for every i exists exactly when

    for every v∈O(I), the intersection of W(i) over O(i)=v is nonempty.

Necessity: the one value d(v) belongs to every witness set in that fibre. Sufficiency: choose one member of each nonempty intersection and define d(v) to be that member. Finiteness makes this a finite choice and an exhaustive decision procedure.

When only a truth verdict is requested, the corresponding criterion is that the truth value is constant on each observation fibre. This is weaker: all instances can have witnesses while no common witness exists for an observation fibre.

The literal intersections require common native handles. If instance-dependent domains are used instead, a specified transport or common output language is needed before forming the criterion. Additional allowed probes change O and must be charged. A decoder restricted to some inputs cannot use other inputs merely because the designer saw them.

## 4. Continuation equivalence permits compression

Let h be a partial native assignment, and let C(h) be its relation of valid completions. If two partial assignments leave the same future coordinates and C(h)=C(h'), the same future choices work for both. The completed witness is reconstructed by adjoining the corresponding stored past assignment.

More generally, an explicit bijection between future coordinate domains can identify C(h) and C(h') if it also transports the decoded native witnesses and preserves every future test. Such a transport must be part of the certificate. Equal numbers of completions or equal final truth values do not give it.

This criterion permits merging exact residual states in the earlier packing construction, but also permits other compressions. It does not assume that the future constraints concern disjoint native sets.

## 5. What remains a design choice

The finite applicability test is effective for complete finite tables or source definitions whose totality is already established in a checkable way. It cannot decide termination of arbitrary programs. If a purported test decided whether any program halts on any input, define a program that, given a program description, loops when the test says that program halts on its own description and halts otherwise. Applying the test to this new program on its own description contradicts either answer. Thus the frozen procedure's phrase about rejecting nonterminating definitions must be read with this explicit correction; unsupported or timed-out source evaluation produces no verdict. No such issue arises for the independent Boolean tables.

The results above decide whether a proposed loss of information is sound. They do not imply that a uniquely determined Euclidean shape exists, or that a short figure exists for every finite relation. A complete truth table or strategy relation remains a finite fallback.

The substantive design step must derive a smaller constructive certificate from native laws, choose a physical relationship that performs its decisive compatibility or coverage step, and prove the decoder. Local conversion to the picture must not already solve the entire common-witness problem. The independent construction is required to make this further step explicit.
