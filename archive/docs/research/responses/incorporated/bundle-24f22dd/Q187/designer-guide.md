# Q187: complete designer handoff

This document is the final executable mathematical procedure. The earlier, byte-for-byte frozen handoff used in the cold application remains in handoff.md; its recorded hash refers to that file. The refinements here specify algebraic labels, an integral-state preprocessing step, and the complete physical router. They do not change the exercised arithmetic rules. It contains no worked input. Its scope is deliberately partial. It promises to derive the interpretation, not to discover arbitrary mathematical proofs or to optimize every conceivable drawing.

## 1. Native inputs and the advance scope

Give an exact subject, a query, the allowed arithmetic, and any required continuity. Do not give a graphical encoding. Supported queries are:

1. Whether a target displacement is a finite sum of given rational vectors of a fixed positive dimension with unrestricted integer coefficients, unrestricted rational coefficients, or nonnegative rational coefficients. If coefficients are integer, clear the denominators of the vectors and target by the same positive integer.
2. Whether a target integer is a nonnegative integer sum of a nonempty finite list of positive integer increments. Negative targets are permitted and have no witness.
3. Whether a signed choice satisfying a compact semialgebraic relation can be made continuously over a compact semialgebraic set of dimension at most one, when projection of that relation is a surjective local homeomorphism. Rational polynomial formulas specify both sets. The recognizer below tests the premise. A useful directly calculable subclass consists of unit eigenvectors for the eigenvalue +1 of a symmetric traceless 2-by-2 polynomial matrix on the real unit circle, whose square is the identity there.

Finite lists of these queries are supported by applying the rule to each query. No claim is made for constraints coupling these lists through additional variables, arbitrary nonlinear integer equations, continuous families with singular fibers, or arbitrary real numbers given only by sampling.

The user supplies native variable domains, legal moves and quantifiers. Writing an exact equivalent formula is mathematical work and must be recorded. In particular, a rational step that must start and end at integer states is not the same law as allowing rational intermediate states. If those alternatives are not specified, deliver both readings and their separate constructions.

## 2. Resources, fixed before seeing the case

Use labels, points, rails, ticks, polygonal paths, endpoint identifications and a crossing-without-junction glyph. Labels may name native data or proved derived quantities; they may not be arbitrary codes for a verdict. Distinct ports and letters have positive separation. Specify a page width, height, minimum pitch, maximum page count and legible label size before fitting the drawing. Readers may compare labelled values exactly, perform integer/rational arithmetic, follow a continuous marked path, and compare ordered positions. Charge each activity; no unbounded precision or uncharged decoding is allowed.

For exact algebraic coordinates in the continuous branch, store rational defining polynomials and rational isolating intervals or sign conditions selecting each root. Use finite semialgebraic formulas for branches. Check equality and endpoint statements by the stated exact real-algebraic algorithms; charge their rational/sign work and all encoded lengths. Approximate decimals do not establish equality.

Use this default design policy: preserve the requested witness or obstruction; choose the applicable exact construction below; remove coordinates that cannot affect the query; use the literal construction if it fits; otherwise paginate or return its required dimensions. A symbolic certificate is a legitimate fallback, but is not reported as a successful geometric fit. Keep tied choices or use source order; do not claim aesthetic optimality.

## 3. Shared derivation rule

1. Write the admissible witness relation from the original laws. Identify exactly which witness information the question requires.
2. Normalize that relation using its native arithmetic or continuity. Eliminate choices whose variation does not alter validity. Keep both directions of the resulting equivalence.
3. Derive a residual equality, residue, order comparison or transport relation. Use the matching spatial law below. Neither the residual coordinate nor its graphical meaning is supplied in the input.
4. Print a dictionary from every mark and spatial relation back to native terms, an exact certificate for the normalization, a reading procedure, and a physical-size bound.
5. Check the recovered witness or obstruction in the original laws. A sampled plot is not a global certificate.
6. For an old portrayal, give two native possibilities it conflates, or name the inference its permitted readings cannot perform. Repair that particular loss; if its observations already determine the requested output, retain it.

## 4. Unrestricted integer and rational coefficients

Place the move vectors in the columns of A and subtract the start state from the target to form b. This follows by collecting the coefficients of a finite sequence of additions; negative coefficients are legal exactly when inverses are legal.

For integer coefficients compute integer unimodular U,V and diagonal D=UAV with positive nonzero entries d_1,...,d_r. Integer elementary row/column operations and the Euclidean algorithm compute these matrices. Record them; verify det U,det V are +/-1 and multiply to check the identity. Put c=Ub. Then a witness exists exactly when c_i is divisible by d_i for i<=r and c_i=0 for i>r. If so, set z_i=c_i/d_i for i<=r and all other z_i=0; the native coefficient vector is Vz. If not, retain a failing coordinate as a proof of impossibility. For a complete depiction of all target classes retain all nontrivial coordinates.

Spatial law: draw d_i separated cyclic positions for the residue c_i mod d_i, and ordered integer ticks for the free coordinates. Place the start at residue zero and free coordinate zero. A legal addition fixes every depicted coordinate, because UA=D V^{-1}. The cyclic order denotes repeated addition of one in the quotient; distance on the paper has no native metric meaning. Free-coordinate order can be omitted if only equality to zero is used. For a particular target, a pair of labelled quotient registers can replace a complete cycle if exact remainder arithmetic is explicitly part of the reading cost.

For rational coefficients use Gaussian elimination. A left-nullspace basis L gives the exact condition Lb=0. When it holds, solve Ac=b; draw the resulting scaled native vectors end to end, or draw coordinate rails checking their signed sums. When it fails, retain a row of L with nonzero value on b; draw its constant legal level and the target's distinct level. Divisibility has no role, since multiplication by every nonzero integer is invertible over the rationals.

If intermediate states must remain integral but one step may be a rational multiple of one nonzero integer vector a, replace that vector by a/g, where g is the gcd of its coordinates in absolute value. Precisely the integer multiples of a/g have integral endpoints: Bezout coefficients show that qa integral implies qg integral. A zero vector contributes no movement. Then apply the integer branch. This differs from allowing rational intermediate states and from allowing a rational combination of several generators in one step.

Do not copy the integer residue interpretation into the rational law. A useful prior depiction of the rational span remains adequate if the question is only span membership.

## 5. Nonnegative rational coefficients

For Ac=b with c>=0, first enumerate linearly independent subsets of at most rank(A) columns, solve their coefficient equations, and test nonnegativity. Include the empty subset for b=0. A feasible b has such a witness: if a positive-support solution has dependent columns, move along a nonzero dependence until one coefficient first becomes zero, and repeat.

If no subset works, compute a rational row y with yA>=0 and yb=-1. Rational Fourier-Motzkin elimination on these finitely many inequalities/equalities is one exact construction; the theorem of alternatives guarantees success. Verify the displayed row by exact multiplication.

Spatial law: position each move at y a_j on an ordered rail, with zero as the boundary; put b at yb. Nonnegative concatenations of the permitted displacements cannot cross to the negative side. Height or side now means order of a linear evaluation, not a residue. If all values are scaled lengths, charge the exact common scale and extent. If they are placed by rank with exact labels, the diagram preserves order only and arithmetic remains explicit.

For a positive result, draw a path of the selected nonnegative scaled vectors; its endpoint must be b. In high dimension, give one signed-sum rail per coordinate. Never draw a negative coefficient as an allowed forward step.

## 6. Nonnegative integer increments in one dimension

Let the positive increments be a_1,...,a_k and let m=min a_i. Derive the residues r=0,...,m-1 from the fact that adding the legal increment m preserves residue and advances a value by m.

Construct a directed weighted relation on those residues: for every r and i there is an edge from r to (r+a_i) mod m with weight a_i. Run Dijkstra from 0. Denote the resulting distance by w_r, using infinity for unreachable residues. Retain a predecessor path for each finite distance. This relation is constructed from the native addition law; no residue graph is supplied.

The exact test is b>=w_(b mod m), with infinity never passed. Indeed, a predecessor path attains w_r. All other values with that residue and at least w_r are obtained by adding copies of the legal m. Conversely every native sum gives a path with the same residue and weight, so cannot lie below w_r.

Spatial law: make a separate lane for each reachable residue. Draw its first permitted level at w_r and a discrete ascending ray with step m. Put a target in its computed residue lane at its native ordered height. Horizontal lane identity means congruence; vertical order means the ordinary order of integers. Those are two distinct relations. An absent lane means no legal sum has that residue.

If literal heights do not fit, sort the finite list of thresholds, targets and audit values w_r+a_i and use rank-spaced rows with exact numeric labels. Then height means order only. Do not describe the compressed gaps as lengths or as equal increments. An arrow above a threshold denotes the quantified rule w_r+q m for q in N and is justified by m being legal.

Certificate: w_0=0; predecessor paths attain all finite w_r; and w_((r+a_i) mod m)<=w_r+a_i for every finite r and every i. No edge from a finite-distance residue may lead to an infinite-distance residue. These local inequalities prove by induction that every legal sum is at least its threshold. For a requested positive witness, recover the predecessor word and append (b-w_r)/m copies of m; a printed repetition count may abbreviate the word, with arithmetic charged.

For unrestricted integer coefficients remove the threshold condition and use the gcd subgroup. For nonnegative rational coefficients every nonnegative rational target is attainable because one positive increment suffices. Thus a congruence chart and a nonnegative ray can each fail for the integer forward-only law even when each succeeds for one of its relaxations.

## 7. Continuous finite choices

Construct W={(b,z): b is an allowed setting and z satisfies the native witness equations}. Use projection p(b,z)=b. Do not identify two witnesses unless the native question identifies them.

Recognize the domain from polynomial formulas: check compactness of W and B, surjectivity of p, and dimension(B)<=1 by real quantifier elimination and semialgebraic cell algorithms. A first-order local test for a covering is this: for every w in W there are epsilon,eta>0 such that each b' in B within eta of p(w) has exactly one witness in the closed epsilon-ball about w, and that witness lies in the open epsilon/2-ball. Compactness makes this equivalent to a local homeomorphism. All quantifiers are over real numbers, so the test is effective. If it fails, this branch makes no claim; finite samples cannot replace the premise.

Triangulate B. Over each open edge, compute the maximal semialgebraically connected subsets of its inverse image. A finite covering over an interval has one continuous branch for each starting witness. The limits at the two endpoints determine a bijection between their finite witness sets. These bijections, and formulas for their branches, are computed by component and endpoint calculations. They are not input annotations.

In each connected base graph choose a root and a spanning tree. Transport root witnesses along the tree. For each non-tree edge, transport around the loop formed with the tree and compute its permutation h of the root witnesses. A continuous section exists exactly when one root witness is fixed by every such permutation. A common fixed witness extends along the tree and all remaining edges; any section must give one. Check each loop separately. A fixed point of only the product of the permutations is insufficient.

Spatial law: distinct ports denote distinct signed/native witnesses at the same setting; a continuous strand denotes continuation of one witness along a base interval; joining endpoints means equality of the actual limiting witnesses. Geometric crossings without a junction do not identify witnesses. For a loop panel, start at a root port, follow the strand for one base traversal, and compare its endpoint with that same port. For several independent loops use separate panels and require the SAME root port to return in every panel.

For the polynomial 2-by-2 subclass, write the matrix as [[a,b],[b,-a]] and check a^2+b^2=1 modulo x^2+y^2-1. With z=x+iy, substitute x=(z+z^-1)/2 and y=(z-z^-1)/(2i) into a+ib. Combine terms. A Laurent polynomial of constant unit modulus has exactly one nonzero term c z^d: the coefficient at the difference of its largest and smallest exponents would otherwise be nonzero in f times its conjugate. Thus the native equations compute c and integer d. A signed unit eigenvector has angle half the phase of c z^d. Following the setting once sends a sign to itself if d is even and to its negative if d is odd. The matrix equations, not the plot samples, justify this entire continuation. A half-phase plot or two-strand cut-and-join drawing can now be constructed without a supplied topological interpretation.

## 8. Reporting an application

Place the drawing and its reader instructions BEFORE the answer. State the mark dictionary, the crucial spatial reading, the native verification, a plausible failing portrayal, and a changed law or query where that portrayal suffices or another repair is required. Count normalization work, bridge/certificate work, marks, label bits, physical dimensions, and reader arithmetic/tracing separately. Compare with both ordinary symbolic work and the same mathematical convention authored by a human. Claim no measured human advantage without a human study.

The guarantee is total mathematical derivation on the stated native classes, followed by a finite diagram with a computable size, or an honest failure to fit the supplied physical budget. It is not a complete search over all diagrams. The role of the mathematical library is explicit: Smith/Gaussian elimination, exact rational feasibility, shortest paths, real quantifier elimination and semialgebraic decomposition. The role of the designer is to specify the native law, intended output, and physical/reader budget; no quotient, separating functional, residue threshold or continuation permutation has to be supplied.


## 9. Complete physical construction and fit check

Let sigma be a tile pitch large enough for one identifier, one nonjunction crossing, and the independently specified minimum stroke/gap resolution. Long native names and equations may use numbered identifiers plus a dictionary. Count that dictionary's actual encoded length L; it is not free.

For a finite incidence graph with N vertices and M edges, including loops and parallel edges, use the following exact router. Each vertex denotes one native datum, not merely a copy of its name.

1. Give the 2M edge incidences distinct vertical columns. Group them by incident vertex, leaving two separator columns per vertex.
2. Draw disjoint labelled vertex rectangles above those columns, with the corresponding incidence ports on each lower boundary. Use pitch sigma between consecutive ports. Isolated vertices get a rectangle and identifier as well.
3. Give edge number j its own horizontal row j*sigma below the rectangles.
4. Route it vertically from its first incidence port to its private row, horizontally to its other incidence column, and vertically back to that port.
5. At every transverse crossing of unrelated routes, draw a nonjunction bridge at pitch sigma. Vertical routes never coincide, and horizontal routes never coincide. Add directed arrowheads when direction has native meaning.

Contract the vertex rectangles and interpret each bridge as two through-connections. The result is precisely the original native incidence graph. A rectangle of width (2M+2N+2)*sigma and height (M+2)*sigma suffices, plus the dictionary. There are at most 2M^2 crossings. Each edge trace costs at most (4M+2N+4) tile lengths; including search along the visited vertex ports, a t-edge reading costs at most t*(6M+2N+6) tile transitions plus label reads. For a k-sheeted covering over n base vertices and m base edges, substitute N=k*n and M=k*m. This is an upper bound, not an optimality claim.

A full residue sequence needs d separately distinguishable positions for modulus d: a one-row arrangement has width at most (d+2)*sigma, apart from the dictionary. Stack the finite number of nontrivial coordinates. For an individual equality-to-zero query, a pair of exact labelled registers can replace a whole sequence when the declared reader can check the remainder arithmetically; it no longer provides full cyclic inspection.

For the positive-integer scalar branch, put a=min increments and let q be the number of targets. At most a*(m+1)+q+1 ordered rows are needed when compressing thresholds, audit values w_r+a_i, targets, and zero. Place each at consecutive multiples of sigma, with one residue lane per r. Thus finite width and height follow directly from the computed row and lane counts. A ray label w_r+a*n denotes only n in N. Its stem does not authorize every real height.

For a separating functional, draw the finitely many distinct evaluations at consecutive ordered positions with exact labels. At most m+2 values occur. Ordinary position then denotes order only. For a metric vector or sum drawing, clear all rational denominators by H. If R is the difference between the largest and smallest cumulative values used on a rail, including zero, sufficient metric extent is delta*H*R, plus margins and labels; if absolute values are bounded by T, use 2*delta*H*T. Do not omit the factor of two when both signs occur.

Compute these dimensions before accepting a fit. Paginating a route requires visibly matched continuation ports and a charged reference/equality check. If no permitted realization in this policy fits, return its dimension request and exact certificate. That result does not rule out every other adequate diagram. The mathematical theorem and these bounds are proved in Q187-resolution.md §§3–6 and §9.
