# Blind post-freeze holdout construction

## Scope and chronology

The independent holdout agent received only the frozen schema, protocol, mathematical task and freeze digest. It chose the following two mathematical designs after reading `SCHEMA.md` and `HOLDOUT-PROTOCOL.md`, before inspecting any training specification and before invoking either frozen executable. This note records that choice. The expected SHA-256 of the complete `FREEZE.json` bytes is `51c4968da81f3b628a93a0d12d13fc2f7bf270f794c6d559fbabaa329eb95bc0`.

The planned order is: (1) write this mathematical choice and expectations; (2) inspect training signatures solely to establish novelty; (3) generate the finished opaque source files and record their byte digests; (4) run the frozen engine once per source and preserve its exact stdout, stderr and return code; (5) run the frozen checker once per resulting certificate, explicitly bound to its source; (6) write the attempt-one receipt. No candidate is tested with either executable before step (4). No source or frozen file will be repaired after the first execution. The root agent performs the subsequent replay gates.

## Positive design: a rectangular band with an involutive automorphism

Let A = {0,1} x {0,1}. Define the binary operation m((a,b),(c,d)) = (a,d) and the unary operation t(a,b) = (1-a,b).

The first independently stated signature is a rectangular band: m(x,x)=x, m(m(x,y),z)=m(x,z), and m(x,m(y,z))=m(x,z). The second is an involutive automorphism: t(t(x))=x and t(m(x,y))=m(t(x),t(y)). These signatures are independent: an arbitrary rectangular band need not have a specified involutive automorphism; a set with an involution need not have a rectangular-band multiplication. All five displayed equations will be supplied.

The serialized state order will be [(1,0),(0,1),(1,1),(0,0)], with opaque labels and operation symbols. This mathematical identification is present only in this separate note, never in the source.

### Expectations recorded before execution

The two coordinate projections are separating homomorphisms. In each coordinate, m is a projection and t is either reflection or identity. Thus affine, euclidean and wiring each admit a faithful two-coordinate realization. A surjective homomorphism from the four-state rectangular band to a Boolean operation in any of those languages must be one of the two coordinate projections or their complements: the identities force the induced binary operation to be a projection, and its choice forces dependence on precisely the corresponding source coordinate. There are four observations in each of those profiles.

For order, the first-coordinate maps would induce the decreasing unary complement and are inadmissible. The second-coordinate maps and their complements are admissible. Order therefore has exactly two observations and cannot distinguish the two state pairs that have equal second coordinate: serialized indices (0,3) and (1,2). With no relations, these are its exact uncovered obligations. The combined suite is realizable.

Injectivity on four states requires at least two Boolean coordinates, and one observation of each coordinate type suffices. Consequently the exact nondominated cost vectors, in lexicographic order, are [(0,0,8),(0,1,4),(0,2,0),(1,0,4),(1,1,0),(2,0,0)]. Every vector absorbs all five supplied equations. No observation costs zero.

## Negative design: a majority algebra with an antipodal involution

Let B = {0,1} x {0,1}. Define the ternary operation q by coordinatewise Boolean majority, and let c(a,b)=(1-a,1-b).

The first independently stated signature is a majority algebra: q(x,x,y)=x, q(x,y,x)=x, and q(y,x,x)=x. The second is an involutive automorphism: c(c(x))=x and c(q(x,y,z))=q(c(x),c(y),c(z)). Their interaction additionally satisfies q(x,c(x),y)=y. These six equations all hold coordinatewise. The majority operation alone has faithful order realizations. The involution alone has faithful affine, euclidean and wiring realizations. Thus each independent structural requirement has realizations within the fixed suite, while their combined requirements will obstruct every profile.

The serialized state order will be [(0,1),(1,1),(0,0),(1,0)], again with opaque labels and operation symbols.

### Expectations recorded before execution

There are no admissible observations in any profile, by the following exact obstruction.

* In affine and euclidean, a Boolean native ternary operation is a constant or one input literal. A constant violates q(x,x,x)=x. For a literal, the majority identities force no negation and simultaneously rule out each of the three possible input positions.
* In wiring, write a native ternary operation as e XOR alpha*x XOR beta*y XOR gamma*z. The first majority identity implies e=0, alpha XOR beta=1 and gamma=0. The second implies beta=0 and alpha XOR gamma=1. Therefore alpha=1 and beta=gamma=0, contradicting the third majority identity. Hence no wiring observation exists.
* In order, the induced unary c is monotone and satisfies c(c(b))=b on both bits. It must therefore be identity. The first majority identity then gives q(b,c(b),d)=q(b,b,d)=b, while the interaction equation gives q(b,c(b),d)=d. A surjective coordinate permits b=0 and d=1, a contradiction.

The exact observation list is empty. Each profile and the combined suite is impossible. With no relations, all six unordered distinct state pairs are uncovered, and the exact Pareto frontier is empty. This is impossibility in the four frozen native profile languages and their finite direct products.

## Blindness and audit limits

The agent has not been given a previously designed holdout source. It reasons from the frozen public schema; the mathematical descriptions above disclose the hidden construction for review but are never supplied as compiler input. Training signatures will be inspected only after this design choice to rule out duplicates. Source labels and indices are deliberately scrambled. No source JSON field supplies coordinates, domain labels, operation-role tags or preferred profiles.

File digests establish byte identity, not externally authenticated timestamps or a cryptographic proof of ignorance. The separate-agent dispatch and tool transcript establish the recorded workflow. The observation proofs and expected frontiers above precede all engine/checker execution on these inputs.

## Novelty check after the design choice, before execution

The frozen manifest has the expected digest, and the agent subsequently inspected all 15 frozen training specifications. Their operation-arity multisets are: [2] (probes 01, 02, 04 and 11); [0,2] (03); [2,2] (05, 06 and 07); [] (08, 09 and 13); [1] (10); [1,2] (12); [0,0,1] (14); and [3] (15).

The positive design has the same arity multiset as training probe 12, but different semantics: probe 12's unary table has two distinct outputs and is a nonidentity idempotent retraction. The holdout unary table is a bijective fixed-point-free involution with four distinct outputs. A state relabeling preserves image cardinality and bijectivity, so these algebras are not isomorphic even after symbol renaming. The negative design's arity multiset [1,3] appears in no training input. The chosen designs were retained without alteration after this inspection.

The positive file stem is `h37`: labels [vx9,kp2,sz7,bd4], binary symbol `nu8`, unary symbol `qe3`, and equation IDs [e6k,r2p,v9c,g4m,b7q] in the equation order above. The negative file stem is `h82`: labels [hx6,mr1,ct8,wf3], ternary symbol `du5`, unary symbol `za7`, and equation IDs [p8a,n3z,s6d,k1v,f9r,u4h], where the fifth equation is the involutive automorphism law and the sixth is the interaction law. Source files have exactly the allowed five top-level fields.

`construct_sources.py` writes each finished source once and records the source-file digests, the frozen executable digests, the manifest digest and this note's digest in `pre-execution.json`. It computes tables directly from the definitions; it does not invoke the engine/checker or test any candidate. `run_attempt.py` verifies those digests, writes an exclusive start marker, performs exactly one engine and one source-bound checker invocation per case, and writes `attempt-1.receipt.json`. It refuses to run if either the start marker or the receipt already exists. Supplemental per-command receipt files preserve results immediately. The source-writing and invocation order is h37, then h82.
