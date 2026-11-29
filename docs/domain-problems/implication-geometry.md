# Build a figure that proves implications

Suppose a subject gives a finite, nonempty set of objects and a list of yes/no predicates on them. A learner wants to know whether every object satisfying some chosen predicates also satisfies another. The same figure can answer every such question. Draw a point for each object and arrange each predicate along a supporting face. To prove an implication, intersect the premise faces and check whether their intersection lies in the conclusion face. A failed implication has a counterexample among the original objects.

## Derive the figure from the table

For each object $x$, form the vector $p_x$ of zeros and ones recording the answers to all $m$ predicates. Take the convex hull $P$ of these vectors. For predicate $q$, mark the set $F_q$ where coordinate $q$ equals one. The coordinate is at most one throughout $P$, so this mark can be a vertex, an edge or a higher-dimensional face. A predicate true everywhere marks all of $P$. A predicate true nowhere marks the empty set.

Every point $p$ of $P$ is a convex combination of object points. Its $q$ coordinate is one exactly when every object receiving positive weight has coordinate one. Applying this test to each premise gives

$$
\bigcap_{q\in A} F_q
=\operatorname{conv}\{p_x : x\text{ satisfies every }q\in A\}.
$$

The hull of no points is empty. With no premises, the intersection is all of $P$. Thus $A$ implies $r$ on the objects exactly when this intersection is contained in $F_r$. An empty intersection certifies an impossible premise. If containment fails, inspecting the generating objects yields a row satisfying every premise and failing $r$. For an implication with several conclusions, test each one.

The hull supplies a space in which to reason. Its intermediate points need a separate domain interpretation if a learner should manipulate them as physical states, probability distributions, or other objects. A named negative predicate can have its own marked face. Even when two predicates are complementary on every object, a mixture of objects with different answers may lie on neither face.

## Draw the divisors of six

Take the objects $1,2,3,6$ and ask which are divisible by two, three and six. The table gives the three-dimensional row vectors $(0,0,0),(1,0,0),(0,1,0),(1,1,1)$. A square suffices. Place each divisor at its first two coordinates $(u,v)$.

| Predicate | Mark on the square |
| --- | --- |
| Divisible by two | Right edge, $u=1$ |
| Divisible by three | Top edge, $v=1$ |
| Divisible by six | Upper-right corner, $u+v=2$ |

Meeting the first two conditions puts the learner at the marked corner. The converse containment into either edge also holds. Following the right edge to $(1,0)$ identifies the divisor 2 as a counterexample to “divisibility by two implies divisibility by six.” A line segment cannot realize this table with faces. Its two endpoints are its only distinct nonempty proper faces, whereas the three marked sets here are distinct.

Add the predicate “is not divisible by six,” true of $1,2,3$. No supporting line of this square contains those three points. Redraw $2$ and $3$ at $(-1,0)$ and $(1,0)$, put $1$ midway between them, and place $6$ at $(0,1)$. The left and right sloping edges now mark divisibility by two and by three, their common apex marks divisibility by six, and the base marks the added predicate. All four objects retain their readings. A listed object can lie in the interior of an edge.

![Divisors on the square and triangle. The marked sides for divisibility by two and three meet at six in both drawings. The triangle also puts one, two and three on a common base.](implication-divisors.svg)

Each numbered dot denotes one divisor. Each line style or ring marks a whole predicate face. Braces in the legend list the objects on it.

## Find the least dimension for these readings

For a proposed dimension $d$, choose unknown points $p_x\in\mathbb R^d$ and an affine function $h_q(p)=b_q-a_q\cdot p$ for each predicate. Use the finite table to impose two constraints.

- At every true entry, require $h_q(p_x)=0$.
- At every false entry, require $h_q(p_x)\geq 1$.

A solution gives $P=\operatorname{conv}\{p_x\}$ and $F_q=\{p\in P:h_q(p)=0\}$. Affinity and nonnegativity give the same intersection proof as above. Conversely, any realization of the table by supporting faces has a nonnegative affine slack for each proper nonempty face, vanishing precisely on it. Divide each slack by its smallest positive value on the finite set of false rows. Constant zero and constant one accommodate full and empty marks. The constraints are polynomial, so real quantifier elimination decides feasibility and can provide real algebraic coordinates. Try $d=0,1,\dots,\min(m,|X|-1)$. The row-vector construction in its affine span guarantees termination. This is an exact existence procedure. For a small brief it can be easier to draw a low-dimensional solution and separately rule out the smaller dimensions.

Dimension can depend sharply on the intended readings. For $n\ge3$ objects with a singleton predicate for each object, an $n$-gon suffices, and a segment has too few proper faces. Replace every singleton by its complement. The table of slacks is then diagonal with a positive diagonal, hence has rank $n$. The slack table in dimension $d$ factors through rows $(1,p_x)$ and therefore has rank at most $d+1$. A simplex attains dimension $n-1$. Merely exchanging which outcome needs a visible mark changes the space required.

## Why use an extremal level?

Suppose a drawing reads three predicates by the signs $u>0$, $v>0$, and $w>0$. At the points $(2,-1,-1)$, $(-1,2,-1)$, and $(1,1,1)$, every object satisfying the first two predicates satisfies the third. The midpoint of the first two is $(1/2,1/2,-1)$ and violates the implication. An ordinary threshold can introduce a spurious counterexample when the drawing fills in the hull. At the extremal levels used above, a point on the mark can only use generators on the mark. That is the geometric step that licenses the proof.

Choosing exposed faces is a choice of visual inference. The incidence data determine which arrangements work under that choice. Other media may make the same implication easier to find, reveal more about its derivation, or support different gestures. The least dimension does not measure those differences. [Judging diagram quality](diagram-quality.md)
