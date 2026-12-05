# Private construction notes

Recorded before either native source table was instantiated.

## Source A

The exact algebra is the field F_3[t]/(t²+1), with two binary operations, addition and multiplication. The polynomial has no root in F_3: its values at 0, 1, and 2 are respectively 1, 2, and 2. The native name a_(3b+a) denotes the residue a+bt, for a,b in {0,1,2}. This is the coefficient enumeration; no permutation or layout-dependent relabeling is applied.

Addition maps coefficient pairs (a,b),(c,d) to ((a+c) mod 3,(b+d) mod 3). Multiplication maps them to ((ac+2bd) mod 3,(ad+bc) mod 3).

## Source B

The exact algebra consists of an absorbing zero and the nine matrix units E_ij with i,j in {1,2,3}. Multiplication sends E_ij E_kl to E_il when j=k and to zero otherwise. A product with zero is zero. The native name b0 denotes zero, and b_(1+3(i-1)+(j-1)) denotes E_ij. This is row-major index enumeration; no permutation or layout-dependent relabeling is applied.

## Isolation and retention

Only SOURCE-CONTRACT.md and the author’s own newly created files are read. DESIGN-METHOD.md, REQUEST.md, prior Q184 work, and investigator files are not read. The transport message from root fixes only public JSON shape and command syntax. Source A and source B above are the first and only native algebras to be instantiated and must be retained.

The public schema will provide nominal names, operation arities, and true defining laws. It will identify the partial-access condition explicitly. It need not identify the polynomial coordinates, matrix-unit indices, or the native name denoting a neutral or absorbing element. Complete immutable native tables and mappings remain private until root releases them.

## Anticipation and costs

The contemporaneous selection chronology records candidate considerations and anticipated mathematics before native generation. Generation will evaluate each requested operation on the Cartesian square of the fixed native enumeration exactly once. Structural validation will check JSON/table shape and native-name closure only. No theorem search, diagram generation, property scoring, investigator-output inspection, or source selection from rendered observations is authorized. The construction log will report elapsed time, CPU time, memory observed by tracemalloc, generated cells, emitted file sizes, interface work, and the observable limits of these cost measurements.
