# The attempted quotient fails

The frozen prediction was that `meet(b02,b03)` and `join(b02,b03)` would both belong to `{b02,b03}`. The actual native results were b00 and b04, respectively. Both predictions failed. The source was retained.

The completed b01 row gives

`s(b02) = (b00,b04) = s(b03)`.

Native idempotence gives `meet(b02,b02)=b02`, whereas the requested cell gives `meet(b03,b02)=b00` by declared commutativity. But

`s(b02) = (b00,b04)` and `s(b00) = (b00,b01)`

are different, since b04 and b01 are distinct native identifiers. Replacing b02 by the equal-signature representative b03 therefore changes the output signature in the context `meet(-,b02)`. The proposed meet operation on signature pairs is not well-defined.

There is also a join failure. `join(b02,b02)=b02`, while `join(b03,b02)=b04`. Their signatures are `(b00,b04)` and `(b01,b04)`, respectively. The proposed join operation on signature pairs is not well-defined either. Every signature used here is determined by a requested cell or idempotence/commutativity applied to one.

## What the test resolved

The repeated two-result pairs are a valid compression of the b01 row, but they cannot serve as representatives for all native lattice computations. Their equality does not permit substitution in arbitrary native contexts. This distinguishes two precise uses of the same paired records. Both uses were mathematically possible before the test: the explicit chain-branch continuation supports the stronger use, while the fork-branch continuation does not.

The test also makes a concrete distributivity witness available:

`meet(b01,join(b02,b03)) = meet(b01,b04) = b01`,

but

`join(meet(b01,b02),meet(b01,b03)) = join(b00,b00) = b00`.

The two native labels are distinct, so the distributive identity fails.

The five labels `{b00,b01,b02,b03,b04}` are closed under both operations. Each different pair drawn from `{b01,b02,b03}` has meet b00 and join b04. The b00 identities were proved in the first step. Absorption gives each middle label's meet with b04 as that middle label and its join with b04 as b04. Idempotence handles equal arguments. Thus every operation on these five labels is determined without a full native-table inspection. This is the familiar five-element diamond lattice, a recognized name attached after the concrete facts were obtained.

## Disclosure about prior recognition

While considering the signature collision and constructing the live alternatives, I recognized that a collision itself rules out distributivity. I do not claim the two native probes first established the existence of some distributive-law failure. The new probes resolve the proposed quotient, and they supply a specific simple failure of the distributive identity.

Here is the recognition's entire required argument. Suppose meet distributes over join and `s(y)=s(z)`. Then

`y = meet(y,join(b01,y)) = meet(y,join(b01,z))`

`  = join(meet(y,b01),meet(y,z))`.

Similarly

`z = join(meet(z,b01),meet(z,y))`.

Equality of the first signature coordinates and commutativity make the right sides equal, giving y=z. Thus distinct labels with identical signatures cannot occur under that distributive identity. This algebraic argument, including its choice of definition, is designer mathematical work; it is not a consequence computed by the drawing code.
