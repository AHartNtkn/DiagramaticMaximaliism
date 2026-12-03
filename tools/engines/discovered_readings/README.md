# Discover readings from operation tables

Given the operations of a finite algebra, what can a smaller state record tell you before you choose a question? This engine proposes two kinds of reading. A **quotient** distinguishes classes of states and still evaluates every given operation. An **action view** answers reachability questions about repeated uses of operations with one argument free. The input supplies the objects and operations. The engine supplies these two languages of questions and assumes addressable labels and table lookups.

From the repository root, run the six-state example using Python 3 and its standard library.

```sh
python3 tools/dm.py run discovered_readings example.json --symmetry > /tmp/readings.json
python3 tools/dm.py check discovered_readings example.json /tmp/readings.json
python3 tools/engines/discovered_readings/menu.py /tmp/readings.json --cap 2
```

The six states represent permutations of three letters in lexicographic order. The sole operation composes them. With room for two states, there is one finest operation-preserving view. Its classes are `[0,3,4]` and `[1,2,5]`, the even and odd permutations. Two parity labels suffice to compute the parity of any subsequent composition. They also hide six unordered pairs of distinct states. With arbitrary left and right multiplication, every state can reach every other. Adding a unary operation exchanging states 0 and 1 while fixing the others eliminates the parity view. The six states continue to communicate under all the available actions. The example test makes that change to the input and checks both conclusions.

## Supply an algebra

Give a JSON object with a positive state count `n` and an array `operations`. Each entry has a distinct string `name`, a nonnegative integer `arity`, and a flat `table` of `n ** arity` integers in `0..n-1`, in lexicographic argument order. A constant has arity zero and a single entry. The empty operation array is allowed. Use an absolute path for your own source when calling the toolkit. Optional `--symmetry` enumerates all permutations of the states that preserve the operations. [Example table](example.json)

## Read the result

- Each member of `quotients` lists the blocks of a congruence, the label of every source state, the operations on those labels and the source pairs it merges. Its `seeds` generate the least equivalence respecting all operations and identifying those pairs. To ask whether proposed source identifications force two terms to agree, evaluate both terms in that quotient and compare their labels. A finer view also supports this reading once its map to the coarser labels is available.
- Under a cap of $B$ labels per view, `maximal_information` identifies the finest admissible alternatives. Their common refinement describes everything multiple such views can distinguish together. The reported collection `joint_witness` obtains that refinement using at most $d-1$ views, where $d$ counts its classes. It can cost several reads and a decoding table. Its selection uses source ordering and can exceed the minimum record count or bit cost. The optional symmetry orbits show alternatives exchanged by an automorphism.
- Under `actions`, `reach[x][y]` records whether a word in the indicated one-slot operations sends $x$ to $y$, allowing the empty word. A mutual-reachability label plus the reachability relation between classes supports the same reading. A class label can fail to support an original operation, even when it supports every reachability answer. The engine examines each distinct one-slot operation by itself and their combined action. For a single bijection it also returns cycle membership and phase. For a permutation successor **oracle**, `CycleIndex(n, successor)` builds just that index with $n$ oracle calls and linear word storage. [Oracle index](cycle_index.py)
- Packed quotient label and operation tables have explicit bit counts. Search, construction, reader lookup and storage are distinct costs. The producer enumerates all congruences and stores dense reachability relations. The independent checker enumerates all set partitions and inspects operation tuples, so both suit small inputs. The method gives exact information comparisons within the two reader models. It leaves geometry, the reader's preferences, and any choice of edit open.

[Mathematical derivation and scope](../../../archive/docs/research/addressed/Q124.md)
