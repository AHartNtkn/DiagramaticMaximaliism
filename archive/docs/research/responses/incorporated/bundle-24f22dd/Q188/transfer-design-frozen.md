# Frozen initial transfer design

The second designer read `designer-guide.md` before reading the held-out brief.
The second designer has not inspected the primary brief, figure, or implementation.
This design is fixed before reporting the held-out subject to the primary designer.

## Derived mathematical relations

For the symmetric matrix `[[a,b],[b,d]]`, trace gives `d=3-a`.
Substituting in the determinant law gives

`(2*a-3)^2 + (2*b)^2 = 1`.

Set `u=a-d=2*a-3` and `v=2*b`. The legal family is the circle
`u^2+v^2=1`, with inverse

`a=(3+u)/2; b=v/2; d=(3-u)/2`.

Every decoded matrix has eigenvalues 1 and 2, and is positive definite;
the report will also give a direct quadratic-form proof. Initial state is
`(u,v)=(-1,0)`. All paths on the circle are authorized by the brief.
The purpose `b=2/5` is the line `v=4/5`; it has two distinct native endpoints.
No endpoint is selected automatically.

The extra native inequality `a<=d` becomes `u<=0` and removes the right
semicircle. The changed purpose `b=3/5` is impossible since `|v|<=1`.

## Derived operation and geometry

Draw the feasible circle in the plane of the two recoverable observables
`u=a-d` and `v=2*b`. The operator moves a point on this track. The marker's
horizontal coordinate determines which diagonal is larger; its vertical
coordinate determines `b`. The diagonal values move oppositely and their sum
stays 3. A horizontal task line denotes the requested `b`; it does not select
a branch or set the matrix.

The restricted brief regenerates a left semicircle, not a full circle with a
hidden repair. A pointer request on the forbidden right side is refused.
The impossible task line is reported as having no intersection with the
family; the current matrix remains unchanged.

## Exact finite device calibration

Use the two rational charts derived by setting `t=v/(1+abs(u))`:

`u = s*(1-t^2)/(1+t^2); v = 2*t/(1+t^2)`

where `s` is -1 or +1 and `-1<=t<=1`. At `t=+-1`, both signs denote the
same matrix and are identified. Set `t=k/120`, `-120<=k<=120`.
There are exactly 480 distinct native states on the unrestricted device and
241 on the restricted device. The mathematical track depicts the full real
family; every accepted device position is one of these explicitly declared
exact rational samples. This finite resolution is a design choice, not a
native restriction. The intended `2/5` is exactly attainable at this resolution.

Pointer geometry chooses the nearest displayed sample to the pointer's radial
projection. That metric and the screen calibration are added physical design
policies. Floating-point calculations choose a sample identifier only; all
native entries and invariant checks use integer/rational arithmetic. The
currently previewed matrix is visible before committing on pointer release.
A click selects and commits its sample. No matrix changes while adjusting a
target request or while moving through a guarded region.

The figure must explicitly report a target that is possible in the real
family but not exactly selectable at this finite device resolution. It must
not claim universal exact real-state reachability. The circle proof supplies
continuous authorized paths between selected endpoints; no straight chord
is interpreted as a native path.

## Added choices charged to the designer

The guide did not determine: observable selection among equivalent choices;
screen orientation; units and radius; rational chart choice; the denominator
120; pointer projection; nearest-sample selection; atomic release commit;
colors; labels; undo/reset; precise hit regions. All are to be recorded as
generic physical conventions or derived family-specific formulas. The guide
does determine that both native endpoints must remain operable and that the
extra inequality requires changed operating geometry.

## Verification plan

Independently enumerate every device state using exact fractions. Verify
trace, determinant, positive definiteness, entrywise distinctness, full
round-trip decoding, requested branch count, changed-brief half-circle count,
and rejection of the impossible purpose. Test arbitrary second starts and
transitions, the duplicate chart endpoints, exact target equality, finite
device incompleteness, and pointer guard behavior. Provide a standalone HTML
file and separate native verifier; avoid supplying target-state lookup tables.
