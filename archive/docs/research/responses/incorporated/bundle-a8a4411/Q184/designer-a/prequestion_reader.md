# Source A: reader-only pre-question page

Open `initial.png` first. It is the complete initial value evidence on a single working sheet. No question or answer has yet been selected by the designer.

## Native meanings

There are twelve distinct named elements, a00 through a11. `compose(x,y)` returns an element, as does `inverse(x)`. The order of the two compose arguments matters unless further work establishes an equality. The declared laws are:

1. compose(compose(x,y),z) = compose(x,compose(y,z)).
2. compose(a00,x) = x = compose(x,a00).
3. compose(inverse(x),x) = a00 = compose(x,inverse(x)).

The identifiers beyond the named identity a00 carry no further meaning. Their numerical suffixes do not denote group values or an algebraic order.

## Reading the marks

The first two panels fix the first compose argument printed above them. A top-track name supplies the second argument; an arrow head names the literal result on the bottom track. The inverse panel uses its top-track name as its only argument. The short `→ name` labels repeat the queried result at its input position so a crossing arrow can be checked. Every copy of the same printed name denotes the same element.

A `?` marks an uninspected record. Missing arrows are unknown records. Empty positions assert no value. All omitted compose rows are identified below the panels. The position of a mark follows the alphabetic order of its identifier only. Distance, slope, and an unlabelled crossing assert no native law.

## Working moves available to you

You may print the sheet or annotate a copy. Keep the original unchanged. To make a record card, copy its operation name, every argument in order, and its result; attach all these role labels. You may place copied cards side by side. You may follow an arrow, then move to another mark with the same printed name, and follow another arrow with the required operation/argument roles. You may draw a temporary mark suggesting an equality or difference and label it unproved. You may redraw all identifier positions using one explicitly written permutation, applied to every track. You may identify an extra native input tuple whose result you would want; the evaluator returns one literal result per requested cell.

Please record your first visible observation, the graphical operation that enabled it, and a mathematical question you would investigate. Identify any mathematics you recognized from the schema before reading the values. Do not infer an uninspected entry merely because a drawn path, visual symmetry, or coordinate pattern suggests it. The supplied evidence cost 24 native requests; the whole investigation permits 128. No intended question is supplied on this page.
