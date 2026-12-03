# Derive local edits from the readings they must preserve

An editor shows two binary settings. Changing both can be done one at a time. Suppose the editor also shows their parity, and a user wants to go from `00` to `11` while keeping the parity even. Either single-setting edit now shows a transient odd parity. A direct two-setting edit is necessary. Which such edits does an interface actually need?

## The smallest graph of edits without transient changes

Let the legal states be all solutions of a consistent system $Ax=b$ over the two-element field. Fix the readings visible during the edit, written as an affine map $r(x)=Rx+t$. An interface vertex is one attainable vector of readings. If two source states give the same readings they share a vertex. The task concerns reaching the specified *visible* state. An edit between two such vertices counts as one observable step, with no displayed intermediate state.

For every pair of visible states, require a path on which every reading that agrees at the endpoints stays fixed and each differing reading changes exactly once. This is a shortest path in Hamming distance when a step is charged the number of bits it changes. The task permits several bits to change together.

Choose any solution $x_0$. The visible states form the affine space $V=r(x_0)+C$, where $C=R(\ker A)$ is the binary linear code of attainable differences. The *support* of a codeword is the set of positions where it is 1.

**Construction.** Compute a basis of $\ker A$ by row reduction and map it through $R$. In the span of the resulting vectors, retain each nonzero codeword whose support contains no strictly smaller nonempty codeword support. At each $v\in V$, make one edge from $v$ to $v+c$ for each retained word $c$. Its changed readings are precisely the positions in the support of $c$.

**Theorem.** This is the unique smallest undirected graph, by edge inclusion, on the specified visible states that meets the path requirement for every pair. Enumeration of the finite code gives an effective construction for any finite input dimension. Its cost can grow exponentially.

*Why these edges suffice.* Let $d$ be the difference still to be traversed. If $d$ is nonzero, choose a support-minimal nonzero codeword $c$ supported within $d$. Such a choice exists since $d$ itself belongs to the code. Adding $c$ changes only readings that still have to change and removes its entire support from the remaining difference. Repetition reaches the target and changes each differing bit once. This is the disjoint-support decomposition of a binary codeword into support-minimal codewords.

*Why each edge is necessary.* Take a retained $c$ and endpoints $v$ and $v+c$. A third visible state $u$ between them on an admissible path would give a nonzero codeword $u-v$ supported on a proper subset of the support of $c$. Minimality excludes it. Every admissible graph must therefore contain the direct edge for this very pair. This argument also gives a sharp budget test. If a single observable edit may change at most $k$ bits, the task is feasible exactly when every retained codeword has support of size at most $k$. One larger support and its endpoints witness impossibility.

## Adding a name or adding a reading

Present the same four source states either by independent bits $(u,v)$ or by triples $(u,v,w)$ subject to $w=u+v$ modulo two. Forgetting $w$ and recomputing it are inverse translations.

| Readings monitored during edits | Minimal nonzero differences | Forced graph |
| --- | --- | --- |
| $u,v$ in either presentation | `10`, `01` | A square. Opposite corners can be reached by two single-bit edits. |
| $u,v,u+v$ in either presentation | `101`, `011`, `110` | The complete graph on four vertices. Every pair needs a direct edit. |

The three-bit points are the even-parity corners of a cube. Drawing them at their binary coordinates gives a regular tetrahedron. The edge theorem forces the adjacencies. It leaves projection, placement and glyph choice open.

More generally, translations carrying legal states onto the same attainable readings yield the same visible vertices and difference code. A permutation of the named readings just permutes the coordinates of the answer. Adding a definable name changes the graph only if the interface contract changes what must be observed during an edit.

**Reading and execution costs.** On independent bits, an exact parity query with access only to single raw-bit cells needs two probes in the worst case. After inspecting either bit, toggling the unread bit reverses the answer. An explicitly stored parity cell needs one probe, plus the work to initialize it and keep it correct after writes. For the affine construction, a source edit implementing $c$ can be obtained by solving $A h=0$ and $R h=c$ and translating the source by $h$. Implementing that translation as one observable action requires a suitable command or atomic update. Its source reads, writes, storage and synchronization have their own costs. If individual intermediate source writes must also appear on screen, the graph alone does not implement the promised edit.

## Integer bins and a total that must stay fixed

For two unrestricted integer counts $a,b$, replace the binary path requirement by coordinatewise monotone motion from the initial readings to the final readings. With just the counts visible, the smallest graph is the square grid generated by unit additions and removals. Each unit difference has no third integer point between its endpoints, and unit steps realize every monotone change.

Now monitor $a,b,a+b$. A unit transfer from the second bin to the first has visible difference $(1,-1,0)$. The total must stay fixed throughout this edit. Neither adding first nor removing first respects that requirement. There is no third visible integer point between these endpoints in their coordinate box. The same argument forces unit additions in either bin and their reverses. These six directions give the triangular lattice on the pairs $(a,b)$.

They suffice for every pair. When both count differences have the same sign, use the two kinds of unit additions or removals. When their signs oppose, transfer units until the smaller absolute difference is exhausted, then use single-bin steps. Every monitored coordinate moves monotonically. Thus making the sum explicit in the source leaves the square grid unchanged if only the bins are monitored. Requiring the sum to stay between its endpoint values makes transfer a primitive edit.

In integer-lattice terminology these six directions, written in the three observed coordinates, form the **Graver basis** of $\{(i,j,i+j):i,j\in\mathbb Z\}$. They are the changes that cannot be split into two nonzero lattice changes without cancellation in some monitored coordinate. The calculation assumes all integer bin pairs are legal. Additional source constraints can prohibit an intermediate state or a lift of a visible move and require their own check.

[Domain design guide](README.md) · [State, reading and edit specifications](brief.md)
