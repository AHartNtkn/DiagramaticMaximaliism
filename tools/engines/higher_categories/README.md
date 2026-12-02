# Check coherence in higher-dimensional diagrams

Specify typed generators, lanes and events for a planar composite, or give a supported coherence problem such as a parenthesization complex or a finite group table with a candidate associator cochain. The synthesizer returns finite witnesses for the specified jobs. Use them to test when interchanging independent moves preserves the diagram, which associator paths bound faces, and where a cochain violates coherence.

The [example](worlds/world1.json) combines planar interchange, scalar commutation, associahedra and a defective cochain. Supply the original request to the checker to bind the certificate to those jobs. Scope is the implemented list of job languages and their size limits.

Run from the repository root.

```sh
d=tools/engines/higher_categories
python3 "$d/synthesizer.py" "$d/worlds/world1.json" /tmp/dm-coherence.json
python3 "$d/checker.py" /tmp/dm-coherence.json --request "$d/worlds/world1.json"
```
