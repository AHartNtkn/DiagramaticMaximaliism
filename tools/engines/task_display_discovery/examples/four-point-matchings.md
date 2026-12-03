# How many marks does it take to edit a matching?

Pair four named points into two unordered pairs. A reader can ask who is paired with point 0. An edit exchanges any two of the other three point names throughout the matching. Can a display perform every exchange by changing at most one binary mark?

There are three matchings. Call them $A=01|23$, $B=02|13$ and $C=03|12$. Their answers to the query are 1, 2 and 3 respectively. Exchanging two names exchanges two of the matchings and fixes the third. Consequently, from any selected matching there is an edit to either of the other two. The input gives these facts as finite tables. It supplies the binary-cell access model and the budgets. The synthesizer chooses the interpretations of the marks and the query and edit programs. [Runnable input](four-point-matchings.json)

| Stored bits | Query reads | Edit reads | Writes | Prediction and checked result |
| ---: | ---: | ---: | ---: | --- |
| 2 | 2 | 2 | 2 | Feasible. Read the two-bit code, apply the exchange, then write the target code. |
| 2 | 2 | 2 | 1 | Impossible. The two-bit square has no room for every required one-step move. |
| 2 | 1 | 2 | 2 | Impossible. One bit inspection gives only two possible answers to the same query. |
| 3 | 3 | 3 | 1 | Feasible. Each matching can have several representations, all supporting the same reads and edits. |

**Why two bits cannot support one-write edits.** Regard the four bit strings as vertices of a square. The three distinguishable matchings must have disjoint, nonempty sets of representatives. At least two of those sets are singletons. Their two vertices must be adjacent because one matching can be changed directly to the other. From a representative of the third matching, one exchange must be able to reach the first singleton and another exchange the second. Adjacent vertices of a square have no common neighbor. This proof allows unused bit strings and multiple representations of the same matching.

**How three bits suffice.** Consider the cycle `000, 001, 011, 111, 110, 100, 000`. Label its six distinct vertices $A,B,C,A,B,C$ in that order. At every vertex the two neighbors represent the two other matchings. Read the bits, then flip the one bit leading to the requested neighbor. An exchange that fixes the matching leaves the bits alone. Each query returns the same answer from either representation of its matching. The extra bit lets one logical state have two positions with the right neighbors. If every matching had to have just one encoding, one-bit transitions between every pair would require a triangle, which no binary cube contains.

Run the first row from the repository root and open `matching-view/diagram.html` to inspect the encoding and its edit programs.

```sh
python3 tools/dm.py design tools/engines/task_display_discovery/examples/four-point-matchings.json --out matching-view
```

To repeat another row, change the four budget fields in a copy of the input and choose a fresh output directory. For each of the two impossible budgets, the checker verifies rejection of all 60 admissible two-bit interpretations. The three-bit certificate verifies all four requests on each of its six represented configurations. Counts measure binary cells inspected or written. The finite solver assumes free immutable controller code and temporary computation. Translating the matching rule to explicit tables and loading an initial code are separate costs.
