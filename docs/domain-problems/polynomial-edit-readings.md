# Can a drawing show whether an edit kept a root?

Start with the polynomial $p(X)=X^2-1$, specified by coefficients. First derive ways to change it. Then ask what happens to the initially selected value $r=1$. These are separate choices. Root membership enters the second construction only after the first has proposed its gestures.

Run the example from the repository root with Python and SymPy, supplying a fresh output directory. Open the resulting `coefficient.svg` and `factor.svg` side by side. The program also writes the source, edit certificates, spatial rule and loaded point records for inspection. [Runnable example](polynomial_edit_readings.py)

```sh
python3 docs/domain-problems/polynomial_edit_readings.py /tmp/dm-polynomial-edit-readings
```

## What the edit constructor supplies

The smallest full-rank formula descriptions of a monic quadratic are $X(X+a)+b$ and $(X+a)(X+b)$, up to the stated parameter and formula equivalences. The device allows one scalar slot to move. The checker certifies segments in both descriptions, including that the polynomial stays square-free and the chosen parameters stay regular. For two such segments, write $u$ for progress from zero to one.

| Chosen motion | Polynomial along the certified path | $p_u(1)$ |
| --- | --- | --- |
| Move the constant coefficient | $X^2-1+u/2$ | $u/2$ |
| Move the factor $X+1$ while holding $X-1$ | $(X-1)(X+1+u/2)$ | $0$ |

The trial reads the increment from the checked action for each of the source directions $1$ and $X-1$. At $u=0,1/2,1$ it passes the actual coefficient pair and $r=1$ to the spatial loader. Distinct assignments of the factor slots that give the same source direction give the same polynomial path here. [Formula-derived edits](../../tools/engines/formula_edits/README.md)

## What the spatial reader supplies

Give the second compiler the *general* question $r(r+b)+c=0$ for $X^2+bX+c$, with variables $(r,b,c)$. In local coordinates it derives a triangle with vertices $O=(0,0)$, $U=(1,r+b)$ and $V=(-r,c)$. Its signed double area is $c+r(r+b)$. Collinearity therefore shows that $r$ is a root. The geometry also exposes the signed residual for a missed root. For example, halfway through the coefficient edit the signed double area is $1/4$, and at the endpoint it is $1/2$. A verdict alone would give the same “absent” answer at both settings. For the factor gesture the three points stay collinear throughout. Rendering the points uses only affine functions of the source tuple. The scene reader uses the loaded points and their orientation. [Discover spatial measurements](../../tools/engines/quadratic_spatial_warrants/README.md)

The geometric identity holds for every real tuple. The trial loads exact rational snapshots and checks the signed measurements against direct substitution. The certified path equations above establish the assertion at intermediate times. A test of whether a value is a root at the endpoint cannot identify a continuously followed root after a complex loop. The example stays on real, collision-free paths and names the value $1$ explicitly.
