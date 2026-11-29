# Draw two objects separately and read their relation

Suppose a learner can replace either of two objects and reuse the drawing of the other. An interval and a proposed enclosing interval, for instance, can be prepared on separate sheets and superimposed. This requirement rules out putting the answer into either drawing. If the judgment is given by a formula over the real numbers using rational polynomial equalities, inequalities, Boolean operations and real quantifiers, there is a construction that always produces independent marks and an exact reading rule. Its chosen visual operation is to read the side of an oriented hyperplane occupied by a point. The requirement of independent preparation leaves other visual operations available.

## Draw interval containment

Let the first input be a closed interval $[s,t]$ and the second $[a,b]$, with their endpoints in increasing or equal order. The judgment $[s,t]\subseteq[a,b]$ asks for two signs, $s-a\geq0$ and $b-t\geq0$. Prepare a dot at $(s,t)$ for the first object. For the second, draw the vertical line at $a$ with an arrow pointing right and the horizontal line at $b$ with an arrow pointing down. Use a common coordinate system with the vertical axis increasing upward. Containment holds exactly when the dot lies on the arrow side of both lines, including their boundaries.

For the enclosing interval $[1,4]$, the dot $(1,3)$ gives slacks $(0,1)$ and establishes containment even though the left endpoints coincide. Moving just the dot to $(2,5)$ gives $(1,-1)$. The dot is above the horizontal boundary, identifying the right endpoint as the failed condition. A singleton interval uses the same rule. Changing the judgment to “the two closed intervals intersect” gives $t-a\geq0$ and $b-s\geq0$. The dot stays where it was. The lower boundary is now horizontal at $a$, and the upper bound on the first coordinate is vertical at $b$.

## Construct the marks from a formula

Let $x\in X\subseteq\mathbb R^m$ and $y\in Y\subseteq\mathbb R^n$, with rational semialgebraic domains. Real quantifier elimination rewrites the judgment on $X\times Y$ as a Boolean formula in the signs of finitely many rational polynomials $p(x,y)$. For each distinct polynomial, use the following construction.

1. Collect the $x$-monomials in a column $u(x)$ and the $y$-monomials in a column $v(y)$. Include the constant monomial as needed. The coefficients form a rational matrix $C$ with $p=u^{\mathsf T}Cv$.
2. By rational row reduction factor $C=LM$ through its rank $r$. Draw the point $A(x)=L^{\mathsf T}u(x)$ in $\mathbb R^r$. The other object supplies the oriented hyperplane through the origin with normal $B(y)=Mv(y)$.
3. The point lies on the positive side, on the hyperplane or on the negative side according to the sign of $A(x)\cdot B(y)=p(x,y)$. When $B(y)=0$, show a constant zero reading for that input. A rank-zero polynomial is identically zero and can be removed by substituting that outcome into the formula. A constant verdict needs no marks.

One panel per polynomial suffices. Substitute each observed sign into the Boolean formula to obtain the verdict. A conjunction that fails needs only one failed test to explain it. A disjunction that fails needs every alternative ruled out. The matrix products and the quantifier-elimination equivalence justify the reading for the whole domain. Pixel positions alone cannot certify equality at a boundary. For rational or real algebraic input coordinates the signs also admit an exact arithmetic check.

In the interval example the two products can share the point $(s,t,1)$. Their normals are $(1,0,-a)$ and $(0,-1,b)$. Restricting the picture to the plane where the last coordinate equals one gives the two lines above. Sharing coordinates and taking an affine slice can make the drawing smaller. The construction in general can produce many panels or a space too large for a single flat display. Any projection used to draw it needs its own sign-preservation argument.

## What the feature count measures

On full real coordinate spaces, rank $r$ is the least number of separable terms needed to reproduce the **numerical value** of that particular polynomial as $\sum_j f_j(x)g_j(y)$, even allowing arbitrary functions. Evaluations of distinct monomials span their full coefficient space, since a polynomial vanishing everywhere has every coefficient zero. Choose evaluation points giving square invertible monomial matrices on each side. The resulting table of polynomial values has rank $r$, whereas each separable term contributes at most one to that rank. On restricted domains identities among evaluated monomials can reduce the required count.

For $p(x,y)=(x-y)^3$, the four nonzero coefficients $1,-3,3,-1$ occupy different rows and columns in the monomial bases, so the numerical rank is four. Yet its sign is exactly the sign of $x-y$. Two marks on the same number line give all three outcomes, including equality. Simplifying what the task asks the learner to read can save more than compressing its polynomial values. A verdict for a given pair also differs from a diagram proving an assertion about every pair. [Deriving a visual proof](visual-proofs.md) · [Comparing diagram quality](diagram-quality.md)
