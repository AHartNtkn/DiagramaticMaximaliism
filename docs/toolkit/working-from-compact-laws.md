# Build a model before the reader chooses a particular request

A compact law can yield a drawing that answers many later questions. In the constructions below, the useful step is identifying what must remain visible when the other native choices are hidden. The two entry points accept different mathematical inputs and make different graphical commitments.

## Which requests admit one choice that satisfies all the laws?

Suppose a distribution is supported on the values 0, 1 and 2. Its probabilities p, q and r are nonnegative and sum to one. A user wants to request both a mean m and a second moment s. Some individually attainable requests cannot be met together. The laws m = q + 2r and s = q + 4r imply that r = (s−m)/2, q = 2m−s, and p = 1−(3m−s)/2. Consequently the whole set of joint requests is the triangle with vertices (0,0), (1,1), and (2,4). A point inside it yields all three probabilities. A point outside fails at least one native constraint. [Native laws](../../tools/affine_inspections/moments.json) · [Generated diagram](../../tools/affine_inspections/moments.svg)

Give the program the original equations, the quantities that vary with a request and those the operator may choose afterward. For each adjustable quantity it pairs lower bounds with upper bounds. The resulting inequalities carry the native constraints and nonnegative multipliers from which they follow. The program can work backward through the eliminated intervals to construct a native witness. It can also give a native obstruction for a rejected request. This applies to closed rational affine laws over real quantities. The picture uses the two requested quantities as axes. Its viewport clips the mathematical feasible set for display. The query command uses the exact inequalities.

```sh
python3 tools/affine_inspections/draw.py tools/affine_inspections/moments.json /tmp/moments.svg --window -1 3 -1 5
python3 tools/affine_inspections/inspect_affine.py derive tools/affine_inspections/moments.json /tmp/moments.json
python3 tools/affine_inspections/inspect_affine.py query /tmp/moments.json '{"mean":"1","square":"2"}'
```

The last request is feasible with p = r = 1/2 and q = 0. Add the native law q ≥ 1/4 and the upper edge moves to s ≤ 2m−1/4, excluding that same point. The useful inspection couples m and s even though no observation list was supplied. Deciding whether the native permission really allows q to be chosen after both requests is a modeling judgment. If the choice must be made in advance, eliminating it separately at each point would answer a different question. [Construction and conditions](../../archive/docs/research/addressed/Q187-round-03.md)

## Which presses produce a later requested state?

On a cyclic binary register, a command applied at site i flips sites at specified offsets from i. A native program can translate a command, execute commands in sequence, or execute a command and its delayed echo. Pairs of flips cancel. The compiler works out the surviving offsets before it knows the register length, initial state or target. It records enough earlier press bits on a tile's incoming edge to determine the local result when a new press bit is chosen. Equal labels on adjoining edges ensure agreement about those shared bits. A closed row of tiles implements a cyclic register, including for registers shorter than the memory. Each valid row gives concrete native press positions.

The [example law](../../tools/cyclic_pulse_figures/neighbors.json) flips both neighbors of the pressed site. These commands build the working figure and read one target.

```sh
python3 tools/cyclic_pulse_figures/compile_model.py tools/cyclic_pulse_figures/neighbors.json -o /tmp/neighbors.json
python3 tools/cyclic_pulse_figures/build_viewer.py /tmp/neighbors.json -o /tmp/neighbors.html
python3 tools/cyclic_pulse_figures/read_model.py /tmp/neighbors.json reach 0101 --summary
```

Open the HTML locally. Starting from 0000, enter 0101 and select **Thread all seeds**. There are four closed selections. One selection presses just site 0, which flips sites 3 and 1. The target 1000 has no closed selection because opposite sites always flip in pairs on a four-site ring. Add a flip at offset 0 to the native program, recompile, and 1000 acquires a unique press selection at this length. The tile model covers all positive finite register lengths. Resource limits of the delivered compiler include at most eight bits of boundary memory. It derives which bits and transitions matter within a supplied pulse grammar. A new subject can require a different notion of boundary. [Generality, native controls and limits](../../archive/docs/research/addressed/Q191-round-02.md)

## Turn a compact register law into a geometric calculator

Suppose a history changes two integer registers. In the [cubic accumulation example](examples/model-views/cubic-accumulation.json), A decreases x by one, a increases it by one, B adds x³ to y, and b subtracts x³. All four updates are given as native polynomial maps. The two histories `a B A` and `B` use the same net number of each kind of command. In the first, however, accumulation occurs one unit to the right. From (2,−5) they give (2,22) and (2,3). An endpoint that counts only commands would hide the difference.

Build the offline reader with Python and SymPy, open the output and enter those two histories. After each one, enter the initial registers and choose **Read value**. A row of the path trace shows where the accumulation occurred. Horizontal movement at a nonzero height sweeps a signed strip. The retained measurements weight its columns by successive binomial coefficients. For a degree-d shear the endpoint counts and d column moments suffice to recover the whole polynomial transformation. For construction in the other direction, enter a target shift and polynomial. The calibrated integer heights yield a native boundary history, or a failed divisibility or shape condition explains why the target cannot be built.

```sh
python3 tools/model_views/strip_model.py docs/toolkit/examples/model-views/cubic-accumulation.json --output /tmp/accumulation.html
```

The constructor tries A as an integral translation and B as a polynomial shear in a common integral chart. It derives the chart by coefficient and integer-lattice tests and checks the native identities before publishing the model. The designer supplies the interpretation of the two named commands and the reason to try this model family. The polynomial degree determines the number of measurement layers. Large coefficients and long witnesses require correspondingly large labels or traces. The same native calculation can be faster symbolically. [Operate the worked models](../../archive/docs/research/responses/incorporated/bundle-5d0d3e2/Q191/Q191-request-03-models.html) · [Geometric proof, native translations and costs](../../archive/docs/research/responses/incorporated/bundle-5d0d3e2/Q191/Q191-request-03-resolved.md)

There is a different, decidable design question on any collection of explicit integer-polynomial maps on all of ℤᵈ. Fix a rank budget for a model that uses polynomial feature values, linear updates over the rationals, and linear readback of the coordinates and constant 1. Close the coordinate and constant functions under substitution of the native commands. If the span stabilizes, its basis is a sufficient model. If its rank exceeds the budget, *every* model with that contract exceeds it. For the cubic example the least rank is five: the functions 1, x, y, x² and x³ are jointly necessary and sufficient. Replacing the cubic with a square reduces the rank to four. The rank test makes no lower-bound claim about diagrams using nonlinear updates or a different reading. [Run the closure and certificate reader](../../archive/docs/research/responses/incorporated/bundle-5d0d3e2/Q191/feature_closure.py) · [Input and certificate conventions](../../archive/docs/research/responses/incorporated/bundle-5d0d3e2/Q191/FEATURE_CLOSURE.md)
