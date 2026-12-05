# Structural derivation before further native acquisition

All statements below use only the public B laws and the 36 acquired records. No additional native cell has yet been requested.

## Notation and directly known sets

Let S={b0,...,b9}, 0=b0, e=b1, and write xy for compose(x,y). Associativity is a public law. The complete initial b0 row and column show that 0 is absorbing. The initial table gives e²=e and

R=eS\{0}={e,b2,b3},

L=Se\{0}={e,b4,b7}.

Here eS={ex:x∈S} and Se={xe:x∈S}; these are image sets of known complete rows and columns, not semantic interpretations of native names. For each x, (ex)e is computed from initial records: ex is one of 0,e,b2,b3, and their products with e are respectively 0,e,0,0. Hence eSe={0,e}.

For x∈S let x† denote the unique y satisfying xyx=x and yxy=y. This is the public inverse law. The two displayed equations imply that x is the inverse of x†; uniqueness therefore gives (x†)†=x. In particular e†=e and 0†=0 because both e and 0 are idempotent.

## Lemma 1: inversion bijects the two three-element sets

Take r∈R. Since e²=e, er=r. Put y=r†. The element ye is also an inverse of r:

r(ye)r=ry(er)=ryr=r,

(ye)r(ye)=y(er)ye=yrye=ye.

Uniqueness gives y=ye. Since y≠0 (otherwise r=ryr=0), y∈L. Moreover ry is nonzero, because r=ryr, and

e(ry)e=(er)(ye)=ry.

Thus ry∈eSe\{0}={e}, so rr†=e.

The map r↦r† is injective by involutivity. Since R and L both have three elements, it is a bijection. It fixes e, so the inverses of b2,b3 are b4,b7 in one of exactly two pairings.

## Lemma 2: the mixed products form a Kronecker rule

Choose r0=e, r1=b2, r2=b3 and write li=ri†. Each product ri lj belongs to eSe, because eri=ri and lje=lj. It equals e when i=j by Lemma 1.

Suppose ri lj=e for any i,j. Then

ri lj ri=e ri=ri,

lj ri lj=lj e=lj.

Consequently ri is an inverse of lj. The unique inverse of lj is rj, so ri=rj and i=j. We have proved

ri lj = e when i=j, and ri lj = 0 when i≠j.

No general inverse-semigroup theorem has been invoked.

## Lemma 3: nine distinct nonzero products exhaust S\{0}

Define aij=li rj for 0≤i,j≤2. Associativity and Lemma 2 give

aij akl = aiℓ when j=k, and aij akl = 0 when j≠k.

Each aij is nonzero: ri aij lj=(ri li)(rj lj)=e, which is impossible if aij=0.

If aij=akl, multiply both sides on the left by ri and on the right by lj. The first side is e. The second side is (ri lk)(rl lj), which is nonzero only if i=k and l=j. Therefore i=k and j=l. All nine aij are distinct. S has exactly ten native names, one being 0, so S={0}∪{aij:0≤i,j≤2}.

This proves the frozen structural conjecture. Its truth was logically implied by the initial information; the uncertainty was an unresolved proof. In fact, the public law x³=x² was unnecessary for this derivation.

## Exact remaining label freedom

The native identities are a00=e, a01=b2, a02=b3, while (a10,a20) is either (b4,b7) or (b7,b4). The four distinct elements a11,a12,a21,a22 must be b5,b6,b8,b9 in some order. This gives at most 2·4!=48 labeled completions.

Conversely, choose either pairing and any permutation of the four remaining names, and define the entire operation by the rule in Lemma 3 plus absorption of 0. The resulting table agrees with all initial entries. It is associative: aij akl amn is nonzero in either association exactly when j=k and l=m, and then has value ain. Its unique inverse is aji: if aij y aij=aij and y aij y=y, then y cannot be 0 and the index equalities force y=aji. The inverse of 0 is uniquely 0 since y0y=y forces y=0. Finally aii²=aii, whereas aij²=0 for i≠j, so x³=x² holds for every x.

Different assignments yield different labeled tables. The pairing is recovered as the unique inverse of b2 among b4,b7; once it is known, each remaining label is the product li rj. Thus no two assignments can define the same operation. There are exactly 48 completions.

In particular, b2*b4 is e in the pairing l1=b4 and 0 in the other pairing. Both options have 24 valid completions. This is genuine logical underdetermination of a labeled cell, rather than an unperformed calculation.

## Consequence for partial-bijection realization

Use the state set {0,1,2}. Assign to aij the singleton partial bijection that maps j to i, and assign to native 0 the empty partial bijection. Interpret xy as ordinary functional composition x∘y, so y acts first. The composition is nonempty precisely when j=k, giving exactly the rule of Lemma 3. The ten assignments are distinct, so this is faithful.

Three states are minimal. On a set with two states there are only 1+4+2=7 partial bijections: one empty map, four singleton maps, and two maps defined on both states. A faithful realization of ten distinct semigroup elements would require at least ten distinct partial bijections. Sets with fewer states have no more partial bijections. The displayed realization attains three.

## Planned discriminating requests

The following four requests will identify one exact labeled completion:

1. b2*b4 chooses between the two inverse pairings.
2. b4*b2 assigns one of the four remaining native names.
3. b4*b3 assigns another.
4. b7*b2 assigns a third.

Each of requests 2–4 must be nonzero, the three values must be distinct, and all must lie in {b5,b6,b8,b9}. The final unused name must be b7*b3. No preference is assigned to the opaque labels. These predictions will be checked against the preserved literal responses. This experiment does not claim that four is a minimum number of further queries.
