# Compose open calculations and deductions

A reader can prepare a fragment before knowing where it will be inserted. What must the drawing expose so a later reader can license the insertion? The tool builds boundaries for two specified source languages. A guarded calculation carries the joint behavior of its inputs, returned Booleans and capped ticket counts. A typed expression carries its required declarations, their roles and the declarations offered at each opening. Identifying two inputs, resources or declaration references can change the legality of a composition.

## Follow a shared ticket

Run these commands from the repository root.

```sh
python3 tools/dm.py run open_deductions examples/stamp.json /tmp/stamp.json --html /tmp/stamp.html
python3 tools/dm.py check open_deductions examples/stamp.json /tmp/stamp.json
```

Open the HTML and expand a valuation under **Follow one run**. The first piece spends a stamp when the document is signed and returns the complementary value. The second spends the same stamp when its input calls for review. Connecting that input to the first return spends exactly one stamp on either run. In your own copy replace `["first","review"]` with the independent input `"urgent"`. The workbench now gives a refused run with both `signed` and `urgent` true. Add the source premise `"assume": ["not", ["and","signed","urgent"]]` and the connection is legal on the three remaining assignments. Supply an absolute path when running a brief located outside the engine folder. [Source and attachments](examples/stamp.json)

A `guarded` source has a nonnegative integer `capacity`, named `fragments`, ordered `steps`, and named `exports`. Each fragment has Boolean `outputs` and a list of spends with fields `ticket` and `when`. Reachable effects use the operations `not`, `and`, `or`, and `xor` on strings naming input variables or JSON Booleans. Each step names the fragment to execute, connects every input exactly once, and may rename tickets via a `tickets` mapping. A literal, an outer input name or an earlier `[step, output]` can feed an input. A second execution spends again. Reusing a returned value is free of further effects. Exports name earlier output ports. An optional Boolean `assume` restricts the final licensing judgment and can mention additional ambient variables. The figure's rows show the unrestricted boundary, while its verdict uses the stated premise.

## Attach a fragment beneath a binder

```sh
python3 tools/dm.py run open_deductions examples/choose.json /tmp/choose.json --html /tmp/choose.html
python3 tools/dm.py check open_deductions examples/choose.json /tmp/choose.json
```

Both a free declaration and a binder print as *choice*. The first opening offers the binder to a formal parameter. The second accepts a fixed external declaration from its surrounding environment. The readback is `λchoice_1. if choice_1 then choice_1 else choice`, with exactly the original external still free. Change the first route from `selector` to `fallback`. The opening offers only `selector`, so the report identifies the first refused attachment and preserves the preceding legal template. [Template and two attachments](examples/choose.json)

A `binding` source gives a `context`, named `fragments` and ordered `fills`. Contexts and fragments contain a `term` and optional `externals` and `parameters`. Each declaration is `[key, printed label, type]`. Types are `"Bool"` or `["arrow", argument, result]`. Terms are declaration keys, JSON Booleans, `["lam", declaration, body]`, `["app", function, argument]`, `["if", condition, then, else]` or `["hole", key, type, offeredKeys]`. Declaration identities of binders in one template must be distinct and fresh for its free declarations. At a fill, specify the `hole`, the completed `fragment` and a `routes` object mapping every used formal parameter to an explicitly offered declaration of the right type. A rigid external must remain available under its original key. Templates may have several openings, and the other openings survive insertion. A completed term can be reused as a filler. At the Python interface, `prepare`, `fill` and `substitute_parameters` perform these operations directly.

## What the interface establishes

Prepare each fragment using its native rules. Keep the attributes that a surrounding rule can inspect or identify. If every use of a hidden local passes through the retained attributes, compose the exact boundary relations by identifying the shared attributes before projecting the locals away. Independent ranges can lose the relation needed for a joint judgment. On guarded calculations the tool checks a composed table against the native execution obtained by substituting the actual connections and against a representative reconstructed solely from the table. Its readback preserves every returned Boolean and every count up to overflow. Counts above capacity all have the reading *overflow*. A table with $n$ independent Boolean inputs has $2^n$ rows; ordinary symbolic guards can be smaller.

For lexical templates, the source specifies which declarations the opening offers, the type rules and the intended identity of each reference. The compiler derives the required support, types, roles and attachments. It checks the readback with bound-variable indices. Deciding whether an insertion is allowed needs only the boundary. Reproducing the particular term up to renaming its bound variables also requires its retained syntax or a construction recipe. The graphical conventions for terminals, rows and references are supplied. The method guarantees exact composition in these acyclic Boolean calculations and simply typed lexical templates. A source that replenishes tickets, observes spend order or restricts the number of uses of a bound variable requires new boundary rules. [Proof and independent checks](../../../archive/docs/research/addressed/Q153.md)
