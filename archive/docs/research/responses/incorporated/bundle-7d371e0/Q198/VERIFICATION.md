# Q198 verification record

All results below were executed successfully in this response. The full mathematical claims are proved in Q198-resolution.md; the finite checks validate the implementations and examples.

## Native compiler

Command: python3 verify_engine.py

- 10,228 exhaustively enumerated native machines: every binary-output unary machine with at most four states and every binary-output two-action machine with at most three states.
- 120,292 state-pair comparisons against independently implemented backward reachability.
- 10,228 presentation-renaming comparisons.
- 1,142 shortest distinguishing-word certificate checks.
- 62 assertions covering the semantic scenarios.
- 12 members of the one-entry instability family.
- 29 checks against the independent six-state transfer fixture.

## Independent transfer oracle

Command: python3 check_transfer.py

720 seeded machine/use combinations, each checked on all state pairs by a separate product-graph reachability procedure. The two-operation law edit and the change to the a-only test language both passed. This is a separate finite-input and program check, not a human study or a blinded experimental trial.

## Native observation planner

Command: python3 q198_observe.py --self-test

192 exhaustive two-state native cases, checked against an independently implemented synchronous winning-set iteration and by replaying every initial native possibility through every returned policy. Additional checks cover original/current identity, destructive coalescence, typed output values, restricted actions and budget exhaustion.

The original four-state law cannot identify an unknown initial member 1 versus 2 using its ticks and lamp reads. The edited law needs and admits one tick followed by one read, cost 2. Uncertainty between no tick and one tick from known initial 1 is resolved by one current read, cost 1.

## Root verification

Command: python3 verify_roots.py

Exact Fraction arithmetic checks 2,250 equation/increment cases, 246 closed-path parity cases, 1,030 strict-gap sampling cases and 405 unordered angular pair comparisons. It also checks exact half-turn ambiguity and an inserted hidden full turn.

Separately, 405 floating-point Euclidean cases verify the trigonometric formulas against tolerance 2e-12. The maximum formula error was 9.99e-16 and maximum ratio error 8.44e-15. These numerical checks do not replace the continuous-path proof or the sharp global bound.

## Actual browser reader

Command: python3 verify_reader.py, with the browser argument pointing to the installed test runtime.

- Chromium 151.0.7922.34; Playwright 1.62.0.
- 180 standalone JavaScript quotient computations compared with the Python native compiler.
- 6 exact machine, class, lineage and current-answer comparisons along the complete native event word.
- 67 interface assertions, including the four root assertions below.
- 4 root-path/evidence assertions.
- No uncaught browser errors.
- Actual control interaction, exact DOM readings, and checks at widths 1440 and 390 pixels.

Specific regressions include partial selection through merging, simultaneous descendants versus alternatives, preserving learned hidden bits through reselection, literal hidden key names, safe numeric input, quoted native names, possible versus certain coalescence, and identical endpoint-only root displays for different windings.

The class and comparison figures were also inspected visually. The stored browser preview is a real screenshot of the generated before/after class panels. The static SVG is generated from the native compiler's results, parses as XML, and is accompanied by a 1600 by 1690 PNG.

## What the checks do not assert

The browser accepts a declared finite interface subset. The observer reports incomplete if its explicit search budget is exhausted. The current compiler retains exact histories and does not implement the minimum-residual-memory theorem for arbitrary law-update protocols. No human comprehension, reading-time advantage, optimal aesthetics or universal infinite-model decision procedure is claimed.
