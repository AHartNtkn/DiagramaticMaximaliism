# Derive equilibrium views and their change points

Give a finite two-player rational payoff game to `synth.py`. Its certificate links best responses, Nash support polytopes, correlated equilibria and strict-domination witnesses. For a perfect-recall tree it also computes realization plans and pure backward-induction continuations. The example fixes one payoff matrix and checks its equilibria.

To vary payoffs, give `parameters.py` a one-parameter bimatrix game with piecewise polynomial payoffs and rational coefficients, such as [domination drag](controls/domination_drag.json). Its certificate separates open intervals from the exact boundary points and identifies where the specified equilibrium observations change. It uses algebraic event isolation for its supported payoff paths. The analysis does not classify unrestricted multiplayer games. The [dependency file](requirements.txt) specifies SymPy.

Run from the repository root.

```sh
d=tools/engines/game_bifurcations
python3 "$d/synth.py" "$d/controls/atlas_anchor_0.json" /tmp/dm-game.json
python3 "$d/checker.py" /tmp/dm-game.json
python3 "$d/parameters.py" "$d/controls/domination_drag.json" /tmp/dm-payoff-path.json
python3 "$d/checker.py" /tmp/dm-payoff-path.json
```
