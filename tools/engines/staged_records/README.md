# What to retain before a destructive choice

A changing object can disclose information a later reader needs in order to choose an action. Supply the native rules for flashing and erasing information, which continuations destroy alternatives, what remains public at handoff, the original question and the physical record capability. The method derives what can be written while the flash is visible, how much data must survive, and which action a fresh reader can justify from the remaining record.

From the repository root run

```sh
python3 tools/dm.py run staged_records examples/corridor.json /tmp/staged-plan.json --specimen examples/specimen.json --html /tmp/staged-view.html
python3 tools/dm.py check staged_records examples/corridor.json /tmp/staged-plan.json
python3 tools/dm.py run staged_records examples/reorder.json /tmp/reordered-plan.json --specimen examples/specimen.json
```

The corridor has three destructive entries. At a replica stage the marked children preserve the original answer; entering one destroys access to the other children. In a stream stage, consumed bits determine which of two children preserves that answer. The final leaf, which initially remains sealed, is the only payload the reader reads. For the supplied instance the fresh readers recover 1 after fourteen capture reads, three entries, and one final leaf read. With three equality pairs and the fixed grouped input order, the record needs eight data positions. Permitting the native conveyor to load a different order before the first observation reduces the peak to three. Both runs recover the same specimen answer. The trace records past flashes for external inspection. Only a record and the current public phase enter the next decision.

The finite-panel input in `examples/panels.json` chooses one destructive opening after an observation of the original mode. The program derives which panel/decoder combinations work in each mode and finds a minimum cover. Put the choice before the flash with `"mode_timing": "after_commit"` and no record capacity can restore that selector decision. A panel specimen has a mode label and a `payload` dictionary of bit values.

For a Boolean stream, supply `variables`, `read_order` and a `formula` or a gate DAG; for an equality conveyor with a choice of orders, give the pre-observation `access` law. The generic construction derives residual functions on the remaining bits. Two prefixes require different retained positions exactly when some common continuation demands a different final choice. An admitted normalized matching-equality circuit also yields exact widths and a register program without enumerating all prefixes. A stream specimen supplies an `assignment` and two native `panels`. The order optimization concerns preloaded legal orders. A mixed input has a `layers` array, replicas with `ports` and `good`, and stream layers with their native source.

The mixed theorem assumes a common programmable marker, independent later inputs, homogeneous remaining interfaces and sealed entries without other surviving clues. Peak data states, public phase and printed control instructions are separate costs. A count of record positions alone cannot guarantee the required transfer operation. The finite searches may require exponential work. [Native proofs and independent checks](../../../archive/docs/research/addressed/Q163.md#round-02--retaining-an-actionable-record)
