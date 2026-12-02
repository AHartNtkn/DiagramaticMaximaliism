# Compile proof rules into a dragging interface

Specify a calculus with term constructors, guarded inference rules, legal handles and a goal predicate. Each problem supplies a starting state. The compiler assigns the enabled actions to paginated drop targets. The analyzer explores the resulting proof graph and records a derivation when the goal is reachable. Node.js runs the analyzer and Python checks the result.

The guarded linear-equation example has a reachable goal and a complete 13-node search graph. To generate the interactive workbench for the supplied calculi, run the last command and open the resulting HTML file.

From the repository root, run

```sh
engine=tools/engines/proof_dragging
node "$engine/analyzer.js" --spec "$engine/worlds/w1.json" --problem linear-equation --output /tmp/proof-moves.json
python3 "$engine/checker.py" --spec "$engine/worlds/w1.json" --problem linear-equation --analysis /tmp/proof-moves.json
python3 "$engine/generate.py" --worlds "$engine/worlds" --out /tmp/proof-dragging.html
```

The generator requires effective, finitely enumerable actions in each state. Exhaustive dead-end conclusions require a closed search graph or a calculus-specific proof. Reaching a search bound yields an undetermined result. The history of handles and drops can distinguish two proofs that reach the same goal.

[Mathematical results and scope](../../../archive/docs/research/addressed/Q71.md)
