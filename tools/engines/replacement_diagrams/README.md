# Find the parts of a calculation that someone can replace

Start with the complete table of a finite calculation. The program searches for groups of inputs whose contributions can be placed on ordered rails or cycles. Load a donor and a recipient separately. Select a group in the diagram to predict the effect of replacing that part of the recipient, or mark every contribution that would give a desired result. The same part can have different acceptable replacements in two different recipients. [Interactive six-level example](viewer.html)

## Use a source table

Run these commands from this directory with Python 3.10 or newer. Each position has a distinct name and a nonempty alphabet of distinct strings. `outputs` is another such alphabet. `values` lists one output index per row in the Cartesian product, with the last position varying fastest. Different positions can use the same names for their values. The meanings come from the table.

```sh
python3 engine.py produce examples/level-mask.json /tmp/replacement-design.json
python3 checker.py examples/level-mask.json /tmp/replacement-design.json
python3 render.py /tmp/replacement-design.json /tmp/replacement-reader.html
```

Open the resulting HTML in a browser. Select a region to inspect its local instruction before loading examples. Set the recipient's four coordinates `x,h,u,v` to `5,3,1,2`. Load the recipient, select the `x` leaf and the desired result `inside`, then choose **Trace acceptable family** and **List all original assignments**. The accepted values of `x` are 0 and 1. Change `v` to 3 and reload the recipient. The accepted values become 1 and 2. A donor with `x=0` now gives `outside`. State numbers in the tree refer to local contributions. Follow the key at a leaf to read the original input values. [Source table](examples/level-mask.json)

The same query runs without the HTML or the source table. `--region` is a zero-based node ID in the design. Here node 0 is the `x` leaf. `--donor` requests one actual substitution. `--enumerate` lists all matching original assignments, which may be much larger than the state mask. In these assignments a JSON key such as `"0"` identifies the original position and its integer value indexes that position's alphabet.

```sh
python3 engine.py query /tmp/replacement-design.json --recipient '[5,3,1,2]' --region 0 --desired 1 --donor '[0,0,0,0]' --enumerate
```

The answer lists the accepted states, permanent classes, the mask at each join and a witness original assignment for each accepted state. The command above also returns output index 1 for the substitution. In Python, `load_example` constructs example marks independently, `substitute` reuses them, `accepted_states` pulls back the desired output, and `enumerate_realizations` streams assignments. The HTML offers individual operations for loading, finding a family, realizing a representative and enumerating the family.

## Why the family is visible

For these example values the raw law is $v-(\min(x,h)+u)\in\{0,1,3\}$ modulo six. Fixing $h=3$ collapses the suffix $3,4,5$ onto the same contribution. Fixing $u$ and $v$ shifts a marked subset around a cycle. At $v=1$ the subset admits the collapsed value and the whole suffix qualifies along with $x=0$. The producer receives the expanded values alone. Its grouping may differ from a formula used to generate the table.

For any region, compare two assignments against every possible exterior. They can share a state permanently exactly when all these output rows agree. At a binary join the child states determine the parent state. Two constructions can replace the resulting pair table with a graphical instruction.

- **Ordered rails.** If there is a constant row and a constant column in the remaining matrix, their intersecting value gives the next profile entry. Remove both and repeat. A complete peel derives orders and a profile $p$ with $f(a_i,b_j)=p_{\min(i,j)}$. Fixing a partner at rank $j$ sends every rank at or above $j$ to the same profile mark. Repeated profile values are allowed.
- **Cyclic motion.** Find a full cycle $\alpha$ on the first input and permutations $\beta,\gamma$ on the second input and output satisfying $f(\alpha a,\beta b)=\gamma f(a,b)$. One row $p(b)=f(a_0,b)$ then determines every row. At the $i$th site on the first cycle, move back $i$ steps on the second input, follow its profile arrow and move forward $i$ steps on the output. To find all acceptable second inputs, move the desired mask backwards on the output, follow every profile arrow into it and move those inputs forward. The wrap condition $p(\beta^r b)=\gamma^r p(b)$ matters when the other cycles have different lengths from the first cycle of length $r$.

One such join can feed the other. A repeated profile target can hide a difference between contributions for the current exterior. To test permanent interchangeability the checker includes every reachable sibling state and every outer context. [Five-level example with a noninjective profile](examples/profile-mask.json) · [Derivation, figures and bounds](../../../archive/docs/research/responses/incorporated/bundle-b5f85c1/Q138/Q138-resolved.md)

## Search and cost

The default search tries different regions, both orientations of each split, and their smallest all-context state sets. `compact_quotient` certifies a complete tree found this way. A larger local state set may expose a symmetry after several of its states have become permanently interchangeable at the output. To find such a representation, use bounded complete search.

```sh
python3 engine.py produce examples/latent.json /tmp/replacement-latent.json --complete --max-states 4
python3 checker.py examples/latent.json /tmp/replacement-latent.json
```

This 16-row example gives `exact_fallback` in the fast search and `compact_refinement` in the complete search. Complete search enumerates refinements with at most the given number of reachable states per node. It is complete for binary trees with the two kinds of instructions above and an arbitrary root output decoder. Its default width is the largest input alphabet. A returned `exact_fallback` still answers both replacement questions via explicit join tables, using `engine.py query`. The compact graphical reader requires a diagram of rails and cycles. Only completing the bounded search can rule out that class at the chosen width. [Latent-state example](examples/latent.json)

For $n$ positions and $N$ table rows, constructing all the initial context signatures inspects $(2^n-1)N$ cells. Searching permutations can take factorial time in the local width. At width $w$, complete search can inspect as many as $w^{P}$ assignment maps for a region with $P$ assignments before testing its splits. For control families with at most $m$ states per node, the retained tree, profiles, coordinates, caches and witness pointers take $O(nm\log(nm))$ bits, plus the literal bytes of the input and output names. Loading an example creates $2n-1$ state marks. A point substitution then evaluates one join per ancestor. For a path of height $H$, an explicit inverse mask takes $O((H+1)m)$ indexed operations and up to that many trace entries. A source witness for a region with $s$ leaves costs $O(s)$ visits and output entries. The symbolic baseline can use the same profiles and indices and match these bounds. The author supplies the rail and cyclic vocabulary, one-word address arithmetic and the substitution task. The procedure derives the hierarchy, local coordinates, profiles, permanent classes and witnesses.

Run `python3 -m unittest discover` for the mathematical and reader checks.
