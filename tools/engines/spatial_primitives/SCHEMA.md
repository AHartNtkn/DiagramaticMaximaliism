# Q92 exact primitive certificate schema

The executable specification is `checker.py`. It has no sibling imports. A name in a benchmark is display metadata and never selects an algorithm.

## Requests and certificates

A request has exactly `schema`, `instance`, `target`, and optionally `hint`. Its schema is `q92.request/1`. A certificate packet has exactly `schema`, `instance`, `target`, `certificate`, with schema `q92.certificate/1`. A hint is exactly a proposed realization certificate. The synthesizer checks it; it grants no authority. Failed hints return an explicit error, never a negative mathematical conclusion.

An algebra instance is `{type:"algebra",size:n,op:T}`. A lattice instance is `{type:"lattice",size:n,meet:M,join:J}`. Tables are n by n arrays of integers in 0..n-1, n>=1. The checker verifies lattice axioms before using lattice-specific theorems. An incidence instance is `{type:"incidence",size:n,collinear:C}`, with C a duplicate-free lexicographically sorted list of increasing triples of distinct indices. Every other distinct triple is noncollinear. Permutations retain the same truth value; a triple with a repeated index is collinear. Thus C specifies the entire ternary relation, not only required incidences.

The input tables define the structure to be realized. No primitive evaluator reads a table to compute a geometric output. Verification computes the formula from coordinates and parameters, then compares with the coordinate indexed by the declared table entry. This check does not decode coordinates by looking up a nearest label.

## Exact fields and scalars

`field` is `"Q"` or an integer prime p. Prime-field entries must be integers, reduced modulo p. Rational entries are integers or strings matching an integer or numerator/positive-denominator fraction. Boolean entries, floating-point JSON numbers, nonfinite values, duplicate JSON keys, and unknown mathematical fields are rejected. Rational output scalars are reduced strings. The schema permits unbounded exact integers; time and storage remain finite resources.

## Targets

| primitive | additional target fields | instance type |
|---|---|---|
| `scalar_affine` | `coefficients`: null or [alpha,beta] | algebra |
| `matrix_affine` | `commuting`: Boolean | algebra |
| `point_reflection` | none | algebra |
| `hyperplane_reflection` | none | algebra |
| `minmax` | none; field must be Q | lattice |
| `incidence` | none | incidence |

Every target has exactly `primitive`, `field`, and the listed additional fields. Ambient vector dimensions are positive; incidence uses homogeneous vectors of length 3 and hence projective dimension 2. Hyperplane reflection requires characteristic different from 2 and a nonzero squared norm for every normal vector. Equality for normal lines and projective points is proportionality, not equality of supplied vector entries.

## Positive certificates

`{kind:"realization",coordinates:V,parameters:P}` has n equal-length nonempty vectors. For scalar affine P is exactly `{alpha,beta,c}` and the formula is alpha*x+beta*y+c. For matrix affine P is exactly `{A,B,c}` and the formula is A*x+B*y+c. Commuting targets additionally require AB=BA on the entire supplied ambient space. For other targets P is `{}`. Their formulas are 2*x-y; the projective line of y-2*dot(x,y)/dot(x,x)*x; coordinatewise min/max; and det(x,y,z)=0, respectively. Every vector, matrix size, denominator, exact closure equation, relation truth value, and pairwise injectivity condition is checked.

A minmax certificate may add `optimality:{join_irreducibles:I,chains:C,antichain:D}`. The checker recomputes I, verifies that C partitions I into chains and D is an antichain of size |C|, and requires dimension=max(1,|C|). These independently establish the minimum positive dimension.

## Negative certificates

* `law`: `{kind,law,tuple}`. Supported equations are mediality (four indices), idempotence (one), involutivity (two), left self-distributivity (three), and the two lattice distributive equations (three). A law must be forced by the selected target, and its two evaluations in the finite input must differ.
* `scalar_collision`: `{kind,pair,dual}` for fixed scalar coefficients, or point reflection with implicit coefficients (2,-1). Rows are x_(a*b)-alpha*x_a-beta*x_b-c=0 in n+1 unknowns. The checker verifies dual*rows=e_i-e_j with i!=j. This proves failure of injectivity in every dimension; it is not inconsistency of the homogeneous equations. For point reflection the linear system even permits a free c, so its failure also refutes the required c=0 subclass.
* `scalar_exhaustion`: `{kind,branches}` for unrestricted scalar coefficients. Each branch is `{coefficients,pair,dual}`. Over Q the exact coefficient list is [(0,0),(1,0),(-1,0),(0,1),(0,-1)]; over Fp it is all p^2 ordered pairs. Every branch is checked. The finite rational scalar theorem justifies the Q list when n>1.
* `matrix_collapse`: `{kind,pair,steps,dual}`. In K^(n-1), e_0=0. Let A0 e_i=e_(i*0)-e_(0*0), B0 e_i=e_(0*i)-e_(0*0). A step is `{kind:"mixed",pair:[a,b]}` giving e_(a*b)-e_(a*0)-e_(0*b)+e_(0*0), `{kind:"commutator",index:i}` giving (A0B0-B0A0)e_i for a commuting target, or `{kind:"image",operator:"A"|"B",source:j}` giving an A0/B0 image of an earlier step. The checker reconstructs these vectors, then verifies that their `dual`-weighted sum equals e_i-e_j. All these vectors vanish under every realization.
* `finite_midpoint` or `finite_point_reflection`: `{kind,pair}` over Q, with distinct indices, and the respective target formula. The finite-set proofs in PROOFS.md imply impossibility in all dimensions, also over R.
* `sublattice`: `{kind,shape:"M3"|"N5",elements:[five distinct indices]}`. The checker tests all 25 meets and all 25 joins against the displayed standard lattice. M3 order is [bottom,atom,atom,atom,top]; N5 is [bottom,lower-chain,upper-chain,side,top].
* `fano` or `non_pappus`: `{kind,points:[distinct indices]}`. The checker verifies the complete restricted incidence pattern, including nonincidences. Fano order is [e1,e2,e3,e1+e2,e1+e3,e2+e3,e1+e2+e3], and is a negative certificate only outside characteristic 2. Non-Pappus order is [A,B,C,a,b,c,X,Y,Z] with X=Ab intersect aB, Y=Ac intersect aC, Z=Bc intersect bC. All eight Pappus premises hold but X,Y,Z are noncollinear.
* `projective_capacity`: `{kind}` over Fp when n>p^2+p+1. This is specific to projective dimension 2, unlike the dimension-independent algebraic obstructions.
* `finite_projective_exhaustion`: `{kind}` over Fp. The checker independently exhausts all assignments of distinct projective points, after fixing a declared noncollinear triple to the coordinate frame. If every triple is collinear, it checks the exact p+1 bound for a projective line. This certificate uses a finite computation rather than a short dual witness; no polynomial runtime is claimed.

## Solver scope and unknown results

The engine completely decides scalar affine and matrix affine realizability over Q and prime fields, and minmax realizability over Q. It completely decides rational point-reflection realizability. It recognizes forced-law and incidence-template obstructions. For reflection-normal and rational incidence requests outside these theorems it can verify a supplied candidate; it returns `q92.result/1`, status `unknown`, when no complete method applies. The checker never accepts such a result as a realization or impossibility proof. The finite projective-plane enumerator is complete over a supplied prime field. Exact rational witness verification is not a general rational realizability decision procedure.

## Benchmark envelope

`{schema:"q92.world/1",cases:[{id,description,request,expected}]}` is runner input. Expected is `realizable`, `impossible`, or `unknown`. Neither the solver nor checker reads case IDs or expected statuses. `run_all.py` invokes them as separate isolated Python processes and compares verified outcomes with expectations.
