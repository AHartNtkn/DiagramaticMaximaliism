# Prove a claim across a change of coordinates

A curve has two branches given by $y^2=(x^2-1)^2$, restricted to $-2\le x\le2$ and $-3\le y\le3$. On either branch the learner may flip the sign of $y$. Can a figure show why $y\ge x^2-1$ whenever $y\ge0$, and tell the learner what happens to that argument after a flip? The input gives the curve, window, hypothesis, claim and edit. It gives no branch chart or auxiliary figure. [Two-branch input](../../tools/engines/root_coordinate_proofs/examples/branches.json)

From the repository root, generate the figure and check its program against the source request.

```sh
python3 tools/dm.py run root_coordinate_proofs examples/branches.json --out /tmp/branch-proof
python3 tools/dm.py check root_coordinate_proofs examples/branches.json /tmp/branch-proof/program.json
```

Open `/tmp/branch-proof/diagram.svg` alongside `snapshot.json`. To apply the flip to the supplied initial state, start a session and enter the two commands shown below.

```sh
python3 tools/engines/root_coordinate_proofs/interact.py tools/engines/root_coordinate_proofs/examples/branches.json /tmp/branch-proof/program.json <<'EOF_COMMANDS'
{"op":"edit","id":"flip"}
{"op":"show"}
EOF_COMMANDS
```

**The mathematical reading.** On the upper branch, $y=|x^2-1|$, which is at least $x^2-1$. At the initial point $(2,3)$ the claim holds with equality. Flipping gives $(2,-3)$, still on the curve. The hypothesis fails, and the unconditional comparison $-3\ge3$ is false at that point. The theorem about points satisfying the hypothesis remains valid. The figure’s separate readings of the hypothesis, the current claim and the uniform verdict expose this distinction.

**What the tool derives.** Within a fixed language of ordered real roots and signs, it constructs a sign-invariant cylindrical algebraic decomposition. It derives the relevant polynomials, separates their roots into sections and intervening sectors, and determines which cells satisfy the original window and model. At $x=1$ the two branches meet at one root. A picture that assumes two distinct branches for every $x$ would invent a second point there. A state display stores a cell and the coordinates within its sectors. For instance, between successive roots $r<s$, the coordinate $\lambda=(y-r)/(s-r)$ recovers $y$ exactly. The cell identifier alone can represent many points with different values or edit outcomes.

**What to inspect.** Read sign from the leading coefficient and the ordered roots with their multiplicities. The sign changes across a root of odd multiplicity and agrees on the two adjacent intervals at a root of even multiplicity. The corresponding proof rows cover the legal cells. Root labels, intervals and signs carry the exact inference. Spacing and pixel distances in the SVG are schematic. The checker validates the atlas and compiled edit against the original request, including the projection levels, root coverage and the atlas embedded in the program. It shares the exact arithmetic and projection implementation with the producer and relies on the CAD delineability theorem. [Checker](../../tools/engines/root_coordinate_proofs/checker.py) · [Exact kernel](../../tools/engines/root_coordinate_proofs/exact.py)

**When the next state is ambiguous.** A polynomial map specifies the whole update, subject to its domain. A constant assignment to some coordinates instead asks for all legal completions under the input convention. On $q=c^3-6c^2+11c$, setting $q=6$ admits $c=1,2,3$. A selected $q$ supplies no branch choice. The cubic example classifies equilibria by the sign of the supplied derivative expression. There are two with positive derivative precisely for $6-2\sqrt{3}/9<q<6+2\sqrt{3}/9$. At either endpoint two roots meet and the derivative vanishes there. The input contract determines how an assignment to the feed rate treats the unassigned concentration. [Cubic input and classifiers](../../tools/engines/root_coordinate_proofs/examples/reactor.json)

The same distinction applies to a disclosure rule. Let a vote share $s$ range over $[0,1]$, and publish only its distance from the interval $[1/4,3/4]$. A published distance at most $1/8$ certifies $1/8\le s\le7/8$. The exact distance $1/8$ has two compatible shares, $1/8$ and $7/8$. A distance of zero admits the entire central interval, and $3/8$ is impossible. When the interface reports a continuum, its sample points exhibit legal cells. An explicit interior witness, such as $s=5/16$ at zero distance, is also a possible choice. [Vote-share brief](../../tools/engines/root_coordinate_proofs/examples/intake-trial.json)

Use this route for quantifier-free rational polynomial conditions on dimensionless real coordinates within finite closed rational windows. It accepts proof, polynomial-value and existential-witness tasks, plus a fibre-count task with one parameter and one remaining coordinate. The mathematical cells cover their real domains. The executable session takes rational or real-algebraic selections. General update relations, other visual languages and claims about perceptual quality require separate methods. [Choose a mathematical method](../methods.md)
