# Construct diagrams for concurrent processes

Supply a world of finite event orders or Petri nets in the declared format. Describe events and causal comparisons, or places, transitions and the initial marking. The engine derives order, configuration and reachability records for the supplied subjects.

Run from the repository root.

```sh
engine=tools/engines/concurrent_processes
python3 "$engine"/synth.py "$engine"/worlds/world1.json /tmp/process-certificate.json
python3 "$engine"/checker.py "$engine"/worlds/world1.json /tmp/process-certificate.json
```

Use the order results to compare chain cover size, coordinate dimension and consistent cuts, which capture different aspects of concurrency. For nets, compare reachable markings with the larger set allowed by linear invariants. Read the domain and enumeration bounds before applying a finite verdict to a different process.

[Input formats and limits](SCHEMA.md) [Mathematical results and limits](../../../archive/docs/research/addressed/Q90.md)
