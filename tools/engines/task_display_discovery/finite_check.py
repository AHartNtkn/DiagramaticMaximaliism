#!/usr/bin/env python3
"""Independent verifier for finite_synth.py; never imports the synthesizer."""
import json
import sys


def fail(message):
    raise ValueError(message)


def canon(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def all_decoders(n, cells):
    """An iterative odometer enumerates every partial surjective decoder."""
    if n > cells:
        return
    values = [-1] * cells
    counts = [0] * n
    missing = n
    while True:
        if not missing:
            yield tuple(values)
        position = cells - 1
        while position >= 0 and values[position] == n - 1:
            old = values[position]
            if old >= 0:
                counts[old] -= 1
                if not counts[old]:
                    missing += 1
            values[position] = -1
            position -= 1
        if position < 0:
            return
        old = values[position]
        if old >= 0:
            counts[old] -= 1
            if not counts[old]:
                missing += 1
        new = old + 1
        values[position] = new
        if not counts[new]:
            missing -= 1
        counts[new] += 1


def validate_spec(spec):
    if type(spec) is not dict or set(spec) != {"states", "queries", "updates", "budget"}:
        fail("expected states, queries, updates and budget")
    states = spec["states"]
    if type(states) is not list or not states or any(type(state) is not str or not state for state in states):
        fail("states must be a nonempty list of nonempty names")
    if len(set(states)) != len(states):
        fail("state names must be distinct")
    n = len(states)
    budgets = {"bits", "query_reads", "update_reads", "update_writes"}
    if type(spec["budget"]) is not dict or set(spec["budget"]) != budgets:
        fail("missing or unknown finite-cell budget")
    if any(type(value) is not int or value < 0 for value in spec["budget"].values()):
        fail("invalid budget")
    for kind in ("queries", "updates"):
        if type(spec[kind]) is not dict:
            fail("expected named command tables")
        for name, row in spec[kind].items():
            if type(name) is not str or not name or type(row) is not list or len(row) != n:
                fail("invalid command name or table")
            if kind == "updates" and any(type(state) is not int or not 0 <= state < n for state in row):
                fail("invalid update")
            if kind == "queries" and any(type(value) not in (str, int, bool) for value in row):
                fail("invalid answer alphabet")
    return n


def decode_ok(dec, n, cells):
    if type(dec) is not list or len(dec) != cells or any(type(x) is not int or x < -1 or x >= n for x in dec):
        fail("invalid decoder")
    if any(s not in dec for s in range(n)):
        fail("decoder omits a semantic state")


def check_program_tree(program, kind, bits):
    """Check the instruction grammar even on paths unreachable from the decoder."""
    pending = [program]
    while pending:
        node = pending.pop()
        if type(node) is not list or not node:
            fail("invalid instruction")
        tag = node[0]
        if kind == "query" and tag == "return" and len(node) == 2 and type(node[1]) in (str, int, bool):
            continue
        if kind == "update" and node == ["done"]:
            continue
        if len(node) != 4 or type(node[1]) is not int or not 0 <= node[1] < bits:
            fail("invalid instruction or address")
        if tag == "read":
            pending.extend(node[2:])
        elif kind == "update" and tag == "write" and type(node[2]) is int and node[2] in (0, 1):
            pending.append(node[3])
        else:
            fail("instruction outside the command grammar")


def execute(program, memory, bits):
    reads = writes = 0
    node = program
    while True:
        if not isinstance(node, list) or not node:
            fail("invalid instruction")
        tag = node[0]
        if tag == "return" and len(node) == 2:
            return tag, node[1], memory, reads, writes
        if tag == "done" and len(node) == 1:
            return tag, None, memory, reads, writes
        if tag not in ("read", "write") or len(node) != 4:
            fail("invalid program node")
        i = node[1]
        if type(i) is not int or not 0 <= i < bits:
            fail("invalid cell address")
        if tag == "read":
            reads += 1
            node = node[2 + ((memory >> i) & 1)]
        else:
            b = node[2]
            if type(b) is not int or b not in (0, 1):
                fail("invalid written bit")
            writes += 1
            memory = (memory & ~(1 << i)) | (b << i)
            node = node[3]


def verify_positive(spec, cert, n, cells):
    dec = cert["decoder"]
    decode_ok(dec, n, cells)
    loader = cert["loader"]
    if type(loader) is not list or len(loader) != n or any(type(c) is not int or not 0 <= c < cells or dec[c] != s
                               for s, c in enumerate(loader)):
        fail("loader is not a section of the interpretation")
    b = spec["budget"]
    checked = 0
    if type(cert["programs"]) is not dict or set(cert["programs"]) != {"query", "update"}:
        fail("expected exactly query and update routines")
    for kind, field in (("query", "queries"), ("update", "updates")):
        if type(cert["programs"][kind]) is not dict or set(cert["programs"][kind]) != set(spec[field]):
            fail("programs do not match source commands")
        for name, table in spec[field].items():
            check_program_tree(cert["programs"][kind][name], kind, b["bits"])
            for memory, state in enumerate(dec):
                if state == -1:
                    continue
                tag, answer, after, reads, writes = execute(cert["programs"][kind][name], memory, b["bits"])
                checked += 1
                if kind == "query":
                    if tag != "return" or canon(answer) != canon(table[state]):
                        fail("wrong answer for original input")
                    if reads > b["query_reads"] or writes:
                        fail("query exceeds its resource contract")
                else:
                    if tag != "done" or dec[after] != table[state]:
                        fail("edit violates the source transition or persistent invariant")
                    if reads > b["update_reads"] or writes > b["update_writes"]:
                        fail("edit exceeds its resource contract")
    return {"checked_source_cases": checked}


def verify_refutation(spec, entry, n, cells):
    dec = entry["decoder"]
    decode_ok(dec, n, cells)
    kind, name = entry["kind"], entry["name"]
    if kind not in ("query", "update") or type(name) is not str or name not in spec["queries" if kind == "query" else "updates"]:
        fail("unknown refuted command kind")
    table = spec["queries" if kind == "query" else "updates"][name]
    b = spec["budget"]
    # Independent normalization proof: a read-only query needs each cell at
    # most once. For an edit, possible (old state,current memory) pairs never
    # increase under writes, and each informative read reduces their number
    # on its selected branch. Start with <= cells pairs, hence <= cells-1
    # reads. A block between reads needs only its final write to each cell.
    # Thus these bounds preserve existence under the original
    # budgets. They do not preserve immutable code size, which is free here.
    if kind == "query":
        r, w = min(b["query_reads"], b["bits"]), 0
    else:
        r = min(b["update_reads"], cells - 1)
        w = min(b["update_writes"], b["bits"] * (r + 1))
    expected_root = tuple((state, memory) for memory, state in enumerate(dec) if state != -1)
    nodes = entry["proof"]["nodes"]
    if type(nodes) is not list:
        fail("expected an array of proof nodes")
    seen = set()
    pending = [(entry["proof"]["root"], expected_root, r, w)]
    while pending:
        ident, expected, reads, writes = pending.pop()
        if type(ident) is not int or not 0 <= ident < len(nodes):
            fail("missing proof node")
        node = nodes[ident]
        if type(node) is not dict or set(node) != {"pairs", "reads", "writes", "actions"}:
            fail("invalid proof node")
        if type(node["pairs"]) is not list or any(type(p) is not list or len(p) != 2 or
                                                  any(type(x) is not int for x in p) for p in node["pairs"]):
            fail("invalid source-state/memory pair")
        pairs = tuple(tuple(p) for p in node["pairs"])
        if (pairs != expected or type(node["reads"]) is not int or node["reads"] != reads
                or type(node["writes"]) is not int or node["writes"] != writes):
            fail("incorrect refutation state or budget")
        key = (ident, expected, reads, writes)
        if key in seen:
            continue
        seen.add(key)
        if kind == "query":
            if len({canon(table[s]) for s, _ in pairs}) <= 1:
                fail("refutation rejects a valid answer leaf")
        elif all(dec[c] == table[s] for s, c in pairs):
            fail("refutation rejects a valid completed edit")
        required = set()
        if reads:
            required.update(("read", i) for i in range(b["bits"]))
        if kind == "update" and writes:
            required.update(("write", i, value) for i in range(b["bits"]) for value in (0, 1))
        present = set()
        if type(node["actions"]) is not list:
            fail("invalid instruction cases")
        for action in node["actions"]:
            if type(action) is not list or len(action) != 4:
                fail("malformed refutation action")
            tag, i, value, child = action
            if type(i) is not int or not 0 <= i < b["bits"] or type(value) is not int or value not in (0, 1):
                fail("invalid refutation address or bit")
            if tag == "read" and reads:
                action_key = (tag, i)
                after = tuple((s, c) for s, c in pairs if ((c >> i) & 1) == value)
                next_r, next_w = reads - 1, writes
            elif tag == "write" and kind == "update" and writes:
                action_key = (tag, i, value)
                after = tuple(sorted(set((s, (c & ~(1 << i)) | (value << i)) for s, c in pairs)))
                next_r, next_w = reads, writes - 1
            else:
                fail("unavailable action in refutation")
            if action_key in present:
                fail("duplicate action instead of exhaustive action coverage")
            present.add(action_key)
            pending.append((child, after, next_r, next_w))
        if present != required:
            fail("refutation does not rule out every next instruction")
    if len(seen) != len(nodes):
        fail("refutation includes unreachable nodes")
    return len(seen)


def verify(spec, cert):
    n = validate_spec(spec)
    cells = 1 << spec["budget"]["bits"]
    header = {"schema", "source", "status"}
    if type(cert) is not dict or cert.get("schema") != "finite-cell-display/1" or canon(cert.get("source")) != canon(spec):
        fail("certificate is not bound to this original specification")
    if cert.get("status") == "feasible":
        if set(cert) != header | {"decoder", "loader", "programs"}:
            fail("unexpected feasible certificate fields")
        return dict(status="verified_feasible", **verify_positive(spec, cert, n, cells))
    if cert.get("status") != "infeasible":
        fail("unknown certificate verdict")
    if cert.get("obstruction") == "capacity":
        if (set(cert) != header | {"obstruction", "states", "configurations"} or n <= cells
                or type(cert["states"]) is not int or cert["states"] != n
                or type(cert["configurations"]) is not int or cert["configurations"] != cells):
            fail("invalid capacity obstruction")
        return {"status": "verified_infeasible", "obstruction": "capacity"}
    if cert.get("obstruction") != "all_interpretations" or set(cert) != header | {"obstruction", "refutations"}:
        fail("unknown obstruction")
    entries = cert["refutations"]
    if type(entries) is not list:
        fail("expected all refutations")
    by_decoder = {}
    for entry in entries:
        if (type(entry) is not dict or set(entry) != {"decoder", "kind", "name", "proof"} or
                type(entry["proof"]) is not dict or set(entry["proof"]) != {"root", "nodes"}):
            fail("invalid decoder refutation")
        decode_ok(entry["decoder"], n, cells)
        key = tuple(entry["decoder"])
        if key in by_decoder:
            fail("duplicate interpretation")
        by_decoder[key] = entry
    count = nodes = 0
    for decoder in all_decoders(n, cells):
        if decoder not in by_decoder:
            fail("missing admissible interpretation")
        nodes += verify_refutation(spec, by_decoder.pop(decoder), n, cells)
        count += 1
    if by_decoder:
        fail("extraneous invalid interpretations")
    return {"status": "verified_infeasible", "interpretations": count, "losing_nodes": nodes}


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: finite_check.py SPEC.json CERT.json")
    from display_json import read
    try:
        print(json.dumps(verify(read(sys.argv[1]), read(sys.argv[2])), sort_keys=True))
    except (ValueError, OSError) as error:
        raise SystemExit(str(error)) from error


if __name__ == "__main__":
    main()
