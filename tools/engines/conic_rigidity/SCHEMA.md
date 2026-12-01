# Q86 certificate schema, version q86-v1

All scalar rational values are JSON strings accepted by Fraction (canonical output `n` or `n/d`); integers used for dimensions, indices, exponents and ranks are JSON integers. Booleans are not rational scalars. Matrices are row arrays, including n rows of [] for n-by-zero matrices. Empty [] denotes 0-by-0 only unless a dimension is supplied by context. Rational source input may also use JSON integers. Floating-point values are forbidden.

Bundle: `{ "schema": "q86-v1", "cases": [case,...] }`. Case: `{ "id": string, "kind": "edm" | "lmi" | "rigidity", "input": ..., "certificate": ... }`. Additional descriptive fields are not proof claims.

## Factor

`{perm,L,blocks,inertia}` asserts `A[perm,perm] = L blockdiag(blocks) L^T`. perm is a bijection, L square unit lower triangular, blocks symmetric 1x1 or 2x2. inertia is `[positive,negative,zero]`. Factors on 0x0 have empty arrays and inertia [0,0,0]. Kernel bases are lists of column vectors (a list of k vectors of length n), not n-by-k arrays.

## EDM

Input `{D,target_dimension?}`: symmetric, nonnegative, hollow squared-distance matrix, n>=1. Certificate `{gram,factor,kernel,rank,euclidean,min_dimension,cayley_menger,negative_vector?,embedding?}`. min_dimension is null on non-Euclidean inputs. cayley_menger is the determinant of the full bordered distance matrix. A PSD embedding is `{W,radicands}` with G=W diag(radicands) W^T, W n-by-r, all r positive; coordinates are W_ij sqrt(radicands_j). A non-Euclidean certificate supplies a nonzero negative_vector with sum zero and v^T G v<0. A target_dimension result follows from rank and PSD; no additional boolean is trusted.

## LMI

Input `{A:[A0,A1,...,Ak],point?,curve?}`. All A symmetric, common m>=1. Certificate feasible: `{status:"strict"|"boundary",point,matrix,factor,kernel}`. Check A(point), PSD, strict iff rank m, full kernel.

Certificate infeasible: `{status:"strong"|"weak"|"infeasible",B,b,steps,final,curve?}`. B is a trace-pairing annihilator basis for span(A1,...,Ak): linearly independent, each trace(Bi Aj)=0, cardinality m(m+1)/2-rank(Aj). b_i=trace(Bi A0). Therefore the affine pencil equals `{X: trace(Bi X)=bi}`.

Start U=I_m. A reduction step `{y,Y,factor,V}` asserts `Y=sum_i y_i U^T Bi U`, Y PSD and nonzero, y·b=0; V is a matrix whose independent columns are exactly ker Y, with fewer columns than rows. Update U=UV. All B,b remain present. Terminal `{y,Y,factor}` asserts the same combination PSD and y·b<0. Y=0 is allowed at termination. status strong requires zero steps. status weak requires the curve below. status infeasible claims no distance classification.

Curve `{x,factor}`: x has k Laurent polynomials; factor is an m-by-r array of Laurent polynomials. A Laurent polynomial is a JSON map from integer exponent string to rational coefficient, with no zero coefficients in canonical output; {} is zero. For real t>=1, Z(t)=factor(t)factor(t)^T is PSD. Every nonzero coefficient of `Z(t)-A(x(t))` must have strictly negative exponent. Thus distance tends to zero. A curve plus infeasibility proves weak infeasibility. No finite samples establish this identity.

## Rigidity

Input `{points,edges,stress_weights?,alternate?}`: n>=d+1 distinct rational points in dimension d=2 or 3, edges distinct unordered pairs i<j. Certificate `{R,rank,right_kernel,left_kernel,trivial,flexes,affine_rank,conic_rank,laman,stress?,alternate?}`. The kernel fields, trivial and flexes are lists of vectors. Trivial motions include d translations and d(d-1)/2 rotations and must have full expected rank (affine span d required). flexes form a full basis of ker R intersect trivial^perp. left_kernel is the full self-stress basis. conic_rank is the rank of rows encoding `(pi-pj)^T Q (pi-pj)` on symmetric Q (off-diagonal coefficients doubled). laman is the exact subset sparsity/count predicate in d=2, null in d=3.

Optional stress `{weights,omega,factor,kernel,charpoly,universal}`. Omega off-diagonal = -edge weight, diagonal row sums; weights satisfy R^T weights=0. charpoly is descending coefficients of det(lambda I-Omega). universal is exactly PSD && rank=n-d-1 && conic_rank=d(d+1)/2, under checked affine rank d. False means this supplied stress does not certify universal rigidity; it is not a claim that universal rigidity fails. A stress need not certify universal rigidity; its actual inertia and status are still reported. Optional alternate is a rational point matrix with equal edge squared lengths and at least one differing non-edge squared length, certifying failure of global rigidity in the same d.

## Checker interface

`python3 -I checker.py bundle.json` prints `{ok:true,cases:[summary,...]}` and exits zero. Invalid proof or input prints `{ok:false,error:...}` and exits nonzero. Summaries: common id/kind; EDM rank,inertia,euclidean,min_dimension,cayley_menger; LMI status,face_dimensions (starts m, appends every reduced dimension); rigidity rank,flex_dimension,self_stress_dimension,affine_rank,conic_rank,laman,universal,stress_inertia,stress_charpoly. Absent stress gives universal false and null stress fields.

Each mathematical claim is bound to the case's input; certificates do not override input data.
