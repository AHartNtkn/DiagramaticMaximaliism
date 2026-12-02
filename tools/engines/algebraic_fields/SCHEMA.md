# Q93 exact instance and certificate format

The command `python3 -I synth.py INPUT.json BUNDLE.json` computes the certificate for every supplied witness. The command `python3 -I checker.py BUNDLE.json --input INPUT.json` verifies every claim and binds the ordered instances in the bundle to the supplied input file. Supplying only the bundle verifies the mathematical statements specified by that bundle. The source-binding comparison ignores JSON record key order and whitespace, and preserves array order, string contents and JSON types. Both programs use only the Python standard library. Each runs from an arbitrary working directory without any sibling module.

## Scalars and records

An input document has exactly `{"schema":"q93-input-v1","cases":[...]}`. A bundle has exactly `{"schema":"q93-v1","cases":[...]}`. The case sequence must be nonempty. An input case has four keys, `id`, `field`, `kind`, and `input`. A bundle case adds `certificate`. The identifier is a nonempty string unique in that document. Unknown keys, duplicate keys, floating-point literals and nonfinite numeric literals are rejected.

A rational scalar is the exact string produced by Python's `str(Fraction(n,d))` for integers with nonzero denominator. Thus `"-3/2"`, `"0"`, and `"2"` are valid. Fractions are reduced with positive denominator. Bare JSON integers are reserved for indices, orders, signs, block sizes and inertia. Booleans are accepted only in the explicit degree-obstruction flag.

A field declaration has exactly `polynomial` and `interval`. For example, `{"polynomial":["-2","0","1"],"interval":["1","2"]}` selects the positive square root of two. The monic rational polynomial is listed in ascending degree and has degree 1 through 6. Both programs verify squarefreeness, irreducibility, strict sign change, strict endpoint order, and exactly one root between the endpoints by Sturm variation. The ordered field of rationals can be given by `{"polynomial":["0","1"],"interval":["-1","1"]}`.

For a defining polynomial of degree m, an input field element is either a rational string or an array of 1 through m rational strings in ascending power order. Input vectors may include trailing zero coefficients. Certificate field elements always use arrays in reduced power basis with trailing zeros removed. The unique certificate encoding of zero is `["0"]`. Polynomial declarations, rational power-coordinate tables and interval endpoints use rational strings, not field elements. Vectors are arrays of elements. Matrices are rectangular row arrays of equal width. All ordinary matrices have positive dimensions. The terminal face and empty kernel have the dimension conventions below.

## Kinds

Every case of a kind has exactly the listed keys. The single optional keys appear in parentheses. The producers below accept algebraic as well as rational data wherever field elements are specified.

| Kind | Input keys | Certificate keys | Verified statement |
|---|---|---|---|
| `field` | `a,b` | `sum,difference,product,inverse,signs` | The first three values equal a+b, a−b, ab. For nonzero a the inverse multiplies to one, otherwise it is JSON null. The two signs are those of a and b in the chosen real embedding. |
| `matrix` | `matrix` | `ldl` | The given symmetric matrix has the certified inertia and kernel. |
| `lmi` | `A,point` | `matrix,ldl` | For A = [A₀,…,Aₖ] and point = [x₁,…,xₖ], the certified matrix is A₀ + Σ xᵢAᵢ and is PSD. |
| `dual` | `B,b,multipliers` | `matrix,ldl,pairing` | For the feasibility problem X PSD, tr(BᵢX)=bᵢ, the certified matrix Y=Σ yᵢBᵢ is PSD and the certified scalar is b·y < 0. |
| `facial` | `B,b,steps` (`terminal`) | `steps` (`terminal`) | For the same equality system, the nonempty sequence of multiplier vectors gives proper face reductions. An optional terminal multiplier gives a contradiction on the final face. |
| `edm` | `points,distances` (`metric`) | `gram,ldl,metric_ldl` | The coordinates realize every given squared distance with respect to the specified symmetric positive-definite metric G, defaulting to the identity. The anchored Gram has the certified rank. |
| `isometry` | `metric,map,order` | `metric_ldl,powers` | The square matrix R acts on column vectors, G is positive definite, RᵀGR=G, and R has the stated exact order, a JSON integer from 1 through 64. |
| `incidence` | `points,zero,nonzero` | `determinants` | The projective points are defined and pairwise distinct. For each triple the determinant agrees with the certified value and its stated zero/nonzero status. |
| `degree` | `element,polynomial,quadratic_tower_obstruction` | `powers` | The candidate monic rational polynomial is the minimal polynomial of the supplied element. A true obstruction flag also proves that the element cannot belong to any tower of quadratic extensions of the rationals. |

All matrices in a pencil or equality family have the same positive order and are symmetric. For `lmi`, a constant pencil has one matrix and an empty point. For `dual` and `facial`, B is nonempty and every multiplier vector and b have length equal to the number of equalities. A dual with certified matrix zero and negative pairing proves inconsistent equalities.

### LDL congruence and kernel

An `ldl` record has exactly six keys.

| Key | Type and interpretation |
|---|---|
| `perm` | Permutation of the zero-based row indices from 0 through n−1. The permuted matrix entry (i,j) is M[perm[i],perm[j]]. |
| `L` | n-by-n unit lower triangular matrix. Each diagonal pivot block of L is the identity. |
| `D` | n-by-n symmetric block diagonal matrix. |
| `blocks` | Ordered sequence of pivot sizes, each 1 or 2, summing to n. A two-dimensional pivot must be nonsingular. A one-dimensional pivot may be zero. |
| `inertia` | Three exact JSON integers giving the positive, negative and zero indices, in that order. |
| `kernel` | Independent basis vectors for ker M as rows in the original coordinate order. Each has length n. A trivial kernel is the empty array. |

The checker multiplies L D Lᵀ and compares every entry with the permuted source matrix. It checks the triangular and block constraints, classifies each pivot by exact signs, multiplies M by every kernel vector, and computes the rank of the proposed kernel rows. Their number must equal the nullity obtained from D. Any certificate satisfying these identities is accepted; the checker does not require the synthesizer's pivot choices.

### Faces

Initialize V=I so that X=V Z Vᵀ, Z PSD. A reduction step for y requires b·y=0 and C=Vᵀ(Σ yᵢBᵢ)V nonzero PSD. Each certificate step is `{"matrix":C,"ldl":dec,"basis":Vnew}`. If the kernel rows in dec are K, then Vnew=V Kᵀ, in the basis order certified by dec. The equality tr(CZ)=0 forces range Z to be a subspace of ker C. Every step preserves b and verifies this implication on the face just reached. With a zero-dimensional face, Vnew has n rows of length zero. No further reduction step is possible there.

If the input supplies `terminal`, the certificate must supply `terminal` with exactly `matrix,ldl,pairing`. Its multiplier y must give b·y < 0 and PSD compression C on the last face. The terminal matrix may be zero. On a zero-dimensional face, its encoding is `[]`, and the LDL record consists of five empty arrays and inertia `[0,0,0]`. This terminal condition proves infeasibility on the original system after the certified reductions. It does not on its own classify the original distance to the PSD cone.

### Metrics, incidence and degree

For `edm`, at least two points of the same positive coordinate dimension are required. The certificate Gram entry (i−1,j−1), for i,j≥1, is (pᵢ−p₀)ᵀG(pⱼ−p₀). The `ldl` entry refers to this Gram, and `metric_ldl` refers to G. The verifier checks the squared distance matrix has zero diagonal and uses polarization 2 Gram[i−1,j−1]=D[i,0]+D[0,j]−D[i,j] for every i,j≥1. Distinct labels may denote the same metric point. The rank gives real affine dimension. A nonidentity G gives coordinates relative to that metric and need not admit a Cartesian basis over the declared field.

For `isometry`, `powers` lists R, R², …, Rⁿ where n is the claimed order. The checker verifies every multiplication and checks that identity occurs exactly at exponent n within this range.

For `incidence`, at least three nonzero homogeneous three-vectors are required. Each zero or nonzero triple lists three strictly increasing integers i,j,k in range. The two lists partition all triples exactly once. Their order is immaterial to incidence. The certificate gives all determinants in lexicographic (i,j,k) order with the points as rows of the determinant.

For `degree`, let d be the candidate degree. The certificate gives d rows, respectively the rational coefficients of 1,a,…,aᵈ⁻¹, each padded to m coefficients. The checker computes these powers, tests rational row independence and evaluates the polynomial at a. Annihilation and independence prove minimality. A true flag adds the integer test that d is not a power of two. A false flag makes no constructibility claim. A power-of-two degree alone would not suffice for constructibility. Degree here refers to the supplied element. A lower bound for every realization of a given geometry or LMI additionally requires a forcing argument, supplied for the relevant packaged instances in the proofs.

## Independent arithmetic and scope

The synthesizer reduces polynomial products by rational division, uses extended Euclid for inversion and refines the isolating interval until the residue polynomial has constant nonzero sign there by Sturm counting. The checker reduces products by direct substitution of the monic relation and uses exact rational interval Horner evaluation with bisection for sign. In both procedures fixed nonzero residues evaluate nonzero by irreducibility. Fraction arithmetic is exact throughout.

The synthesis irreducibility test uses Eisenstein, finite-field Frobenius/GCD checks, then integer-value interpolation and exact trial division. The checker separately uses Eisenstein, modular enumeration of possible monic factors by degree, then integer divided-difference interpolation and exact trial division. Gauss's lemma ensures that some primitive integer factor has degree at most half the original polynomial degree if reducibility holds. At any integer evaluation point where the polynomial is nonzero, a factor's integer value divides the polynomial value. Sampling d+1 such points for degree d leaves finitely many possibilities. No heuristic search deadline changes the decision, though large integer divisors can make the fallback expensive.

The format certifies witnesses in a declared extension and exact linear-algebra statements. It does not search over all algebraic extensions, solve arbitrary multivariate realization problems, or infer a universal field lower bound from a coordinate witness.
