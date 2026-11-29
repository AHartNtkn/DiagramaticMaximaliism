# Run a diagram analysis

Use Python 3.10 or later and run these commands from the repository root. Each program accepts finite mathematical data and prints JSON. All four use the Python standard library.

| What do you have? | What do you want to find? | Program |
| --- | --- | --- |
| Operation tables for a model and a system | Which measurements distinguish states and which proposed readings can coexist? | [Finite measurements](#derive-and-check-state-measurements) |
| Finite Boolean relations with a clockwise port order | How many pinned terminals can a user need to explain an impossible setting? | [Pin conflicts](#bound-the-size-of-a-conflict-explanation) |
| Relations on wires with unary boxes or scalars | What is the smallest wire alphabet that preserves the family's diagram equalities? | [Unary wire models](#minimize-a-wire-alphabet) |
| One-value wire models with boxes of arbitrary arity | Can one model express exactly the common equations? | [Singleton wire models](#compare-singleton-wire-models) |

## Derive and check state measurements

Take a bit with addition modulo two as the measuring device and a pair of independently varying bits as the system. A measurement is a function from the four system states to the two device values that preserves addition.

```sh
python3 tools/finite_measurements.py hom tools/examples/bit.json tools/examples/bit_pair.json
python3 tools/finite_measurements.py diagram tools/examples/bit.json tools/examples/bit_pair.json tools/examples/bit_sum.json
python3 tools/finite_measurements.py check tools/examples/bit.json tools/examples/bit_pair.json tools/examples/bit_sum.json tools/examples/odd_labels.json
```

The first command returns four measurements in order: zero, the first bit, the second bit, and their sum. The second returns a labelled incidence diagram as JSON. Each triple lists three measurement indices whose readings always satisfy the supplied sum relation. The third tests readings `[0,1,1,1]`. It reports `attainable: false` and identifies the violated sum at marks 1, 2, and 3. For a vocabulary that misses a constraint, a label can respect every listed relation and still be unattainable. The checker reports both outcomes.

To use another model, give its carrier size and one output table per named operation. Elements are numbered from zero. Table entries follow lexicographic argument order. The system uses the same operation names and arities. The `relations` command generates compatible relations through a supplied arity bound, and `search` tests that bound on subalgebras of finite powers. For example, the following command finds a counterexample in the second power. An exhausted bounded search returns `inconclusive`. [Program and input formats](finite_measurements.py)

```sh
python3 tools/finite_measurements.py search tools/examples/bit.json 2 --max-power 2
```

## Bound the size of a conflict explanation

A user pins terminal values on an initially satisfiable planar diagram. A conflict explanation is a subset of the pins that already makes completion impossible. The classifier computes the least uniform size bound across all diagrams built from a supplied Boolean library, or gives a construction with arbitrarily large minimal conflicts.

```sh
python3 tools/boolean_pin_conflicts.py --example equality
python3 tools/boolean_pin_conflicts.py --example OR_negative --pump 3
```

Equality has sharp bound two. An OR output pinned to one above leaves pinned to zero can require every pin in the explanation. The second command constructs a concrete conflict, checks infeasibility, and checks that deleting each individual pin restores a solution. Supply a JSON file in place of `--example` to classify your own library. List allowed rows of each relation in its clockwise port order. [Program and input format](boolean_pin_conflicts.py)

## Minimize a wire alphabet

Specify a family of models interpreting the same unary boxes as binary relations, and scalar boxes as truth values. Two wirings are equivalent in the family if they have equal interpretations in every model. A proposed palette must preserve this equivalence at all boundaries.

```sh
python3 tools/unary_wires.py verify tools/examples/flip.json
python3 tools/unary_wires.py minimize tools/examples/flip.json
```

The example model swaps two wire values. Its one-value candidate equates the swap with an identity wire. Verification returns this pair of diagrams as a witness. Minimization returns a two-value palette and its relation table. The `--max-size` option caps exhaustive enumeration when working on larger inputs. A failed search below the proven upper bound leaves the optimum unresolved. [Input](examples/flip.json) · [Program and API](unary_wires.py)

## Compare singleton wire models

Each source model supplies a Boolean value for every box, indicating whether its one possible boundary tuple is allowed. Give each box's input and output arities. The solver checks whether one interpretation captures all common equalities. A negative result supplies distinguishing diagrams encoded as repeated generator applications.

```sh
printf '%s\n' '{"signature":{"red":[1,1],"blue":[1,1]},"models":[{"red":true,"blue":false},{"red":false,"blue":true}]}' | python3 tools/singleton_wires.py
```

The result is `exists: false`. The identity wire, the red box, and the blue box give three distinct pairs of truth values across the two models, while any one-value interpretation has only two unary relation tables. [Program and input format](singleton_wires.py)
