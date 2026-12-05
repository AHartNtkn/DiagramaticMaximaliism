"""Derive records that preserve initial facts across a destructive release."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterable


def parity(value: int) -> int:
    return value.bit_count() & 1


def evaluate(rows: Iterable[int], x: int) -> list[int]:
    return [parity(row & x) for row in rows]


def xor_selected(rows: Iterable[int], coefficients: int) -> int:
    result = 0
    for i, row in enumerate(rows):
        if coefficients >> i & 1:
            result ^= row
    return result


class RowBasis:
    """Gaussian elimination retaining coefficients in the original rows."""

    def __init__(self, rows: Iterable[int] = ()) -> None:
        self.pivots: dict[int, tuple[int, int]] = {}
        for i, row in enumerate(rows):
            self.add(row, 1 << i)

    def reduce(self, row: int, coefficients: int = 0) -> tuple[int, int]:
        while row:
            pivot = row.bit_length() - 1
            if pivot not in self.pivots:
                break
            base_row, base_coefficients = self.pivots[pivot]
            row ^= base_row
            coefficients ^= base_coefficients
        return row, coefficients

    def add(self, row: int, coefficients: int = 0) -> bool:
        row, coefficients = self.reduce(row, coefficients)
        if not row:
            return False
        self.pivots[row.bit_length() - 1] = row, coefficients
        return True

    def express(self, row: int) -> int | None:
        remainder, coefficients = self.reduce(row)
        return None if remainder else coefficients

    def __len__(self) -> int:
        return len(self.pivots)


def rank(rows: Iterable[int]) -> int:
    return len(RowBasis(rows))


def solve_equations(rows: list[int], rhs: list[int], n: int) -> int | None:
    """Return one h satisfying row.h=rhs, setting free variables to zero."""
    if len(rows) != len(rhs):
        raise ValueError("equation and right-hand-side lengths differ")
    pivots: dict[int, tuple[int, int]] = {}
    for row, bit in zip(rows, rhs):
        while row:
            p = row.bit_length() - 1
            if p not in pivots:
                pivots[p] = row, bit
                break
            old_row, old_bit = pivots[p]
            row ^= old_row
            bit ^= old_bit
        if not row and bit:
            return None
    h = 0
    for p in sorted(pivots):
        row, bit = pivots[p]
        if parity(row & h) ^ bit:
            h |= 1 << p
    if h >= 1 << n or evaluate(rows, h) != rhs:
        raise AssertionError("equation solver failed its own equation check")
    return h


@dataclass(frozen=True)
class CompiledSource:
    n: int
    gate_rows: dict[str, int]
    probes: tuple[str, ...]
    sensor_rows: tuple[int, ...]
    release_rows: tuple[int, ...]
    target_rows: tuple[int, ...]


def _integer(value: Any, label: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{label} must be an integer >= {minimum}")
    return value


def compile_source(source: dict[str, Any]) -> CompiledSource:
    """Derive every observable row from the source's topologically ordered DAG."""
    n = _integer(source["n"], "n")
    gate_rows: dict[str, int] = {}
    for gate in source["gates"]:
        name = gate["id"]
        if not isinstance(name, str) or not name or name in gate_rows:
            raise ValueError("gate identifiers must be unique nonempty strings")
        op = gate["op"]
        if op == "input":
            index = _integer(gate["index"], "input index")
            if index >= n:
                raise ValueError("input index is out of range")
            row = 1 << index
        elif op == "zero":
            row = 0
        elif op in ("copy", "xor"):
            args = gate["args"]
            expected = 1 if op == "copy" else 2
            if not isinstance(args, list) or len(args) != expected:
                raise ValueError(f"{op} needs {expected} arguments")
            if any(arg not in gate_rows for arg in args):
                raise ValueError("gate arguments must name earlier gates")
            row = gate_rows[args[0]]
            if op == "xor":
                row ^= gate_rows[args[1]]
        else:
            raise ValueError(f"unsupported native gate: {op}")
        gate_rows[name] = row
    probes = source["probes"]
    if not isinstance(probes, list) or len(set(probes)) != len(probes):
        raise ValueError("probes must be a list of distinct gate identifiers")
    if any(name not in gate_rows for name in probes):
        raise ValueError("probe names an unknown gate")

    def checked_rows(key: str) -> tuple[int, ...]:
        rows = source[key]
        if not isinstance(rows, list):
            raise ValueError(f"{key} must be a list")
        for row in rows:
            _integer(row, key)
            if row >= 1 << n:
                raise ValueError(f"{key} uses an out-of-range input index")
        return tuple(rows)

    return CompiledSource(n, gate_rows, tuple(probes),
                          tuple(gate_rows[name] for name in probes),
                          checked_rows("release_rows"),
                          checked_rows("target_rows"))


def synthesize(source: dict[str, Any]) -> dict[str, Any]:
    """Generate a minimum-retention fixed-release protocol or an obstruction."""
    compiled = compile_source(source)
    a, b, t = (list(compiled.sensor_rows), list(compiled.release_rows),
               list(compiled.target_rows))
    available = RowBasis(a + b)
    base = {"n": compiled.n, "sensor_gates": list(compiled.probes),
            "sensor_rows": a, "release_rows": b, "target_rows": t}
    for target_index, target in enumerate(t):
        if available.express(target) is None:
            h = solve_equations(a + b + [target], [0] * (len(a) + len(b)) + [1],
                                compiled.n)
            if h is None:
                raise AssertionError("a missing target row has no dual witness")
            result = dict(base, status="impossible", obstruction=h,
                          changed_target_index=target_index,
                          witness_sources=[0, h])
            check_certificate(source, result)
            return result

    required = rank(b + t) - rank(b)
    records: list[dict[str, int]] = []
    # When all obtainable dimensions are requested, raw probe values give an
    # optimal record and make tree-edge receipts immediately inspectable.
    if rank(a + b) == rank(t + b):
        chosen = RowBasis(b)
        for i, row in enumerate(a):
            if chosen.add(row):
                records.append({"row": row, "sensor_coefficients": 1 << i})
    else:
        chosen = RowBasis(b)
        for row in t:
            if chosen.add(row):
                coefficients = available.express(row)
                if coefficients is None:
                    raise AssertionError("a feasible target became unavailable")
                sensor_coefficients = coefficients & ((1 << len(a)) - 1)
                records.append({"row": xor_selected(a, sensor_coefficients),
                                "sensor_coefficients": sensor_coefficients})

    record_rows = [record["row"] for record in records]
    decoding_basis = RowBasis(record_rows + b)
    decoding = [decoding_basis.express(row) for row in t]
    if any(coefficients is None for coefficients in decoding):
        raise AssertionError("generated record does not decode every target")
    acquisition = sorted({i for record in records for i in range(len(a))
                          if record["sensor_coefficients"] >> i & 1})
    result = dict(base, status="possible", records=records,
                  acquisition=acquisition, decoder_coefficients=decoding,
                  retained_bits=required,
                  acquisition_count=len(acquisition), release_count=1,
                  acquisition_optimality="not claimed")
    check_certificate(source, result)
    return result


def check_certificate(source: dict[str, Any], certificate: dict[str, Any]) -> bool:
    """Check equations from the native DAG, independent of the constructor."""
    compiled = compile_source(source)
    a, b, t = (list(compiled.sensor_rows), list(compiled.release_rows),
               list(compiled.target_rows))
    expected = {"n": compiled.n, "sensor_gates": list(compiled.probes),
                "sensor_rows": a, "release_rows": b, "target_rows": t}
    if any(certificate.get(key) != value for key, value in expected.items()):
        raise ValueError("certificate is not for this native source and task")
    if certificate["status"] == "impossible":
        h = _integer(certificate["obstruction"], "obstruction", 1)
        if h >= 1 << compiled.n:
            raise ValueError("obstruction is out of range")
        if any(evaluate(a + b, h)) or not any(evaluate(t, h)):
            raise ValueError("invalid indistinguishable-source certificate")
        index = certificate["changed_target_index"]
        if not isinstance(index, int) or not 0 <= index < len(t) or not parity(t[index] & h):
            raise ValueError("obstruction does not change its named target")
        if certificate["witness_sources"] != [0, h]:
            raise ValueError("obstruction sources do not match its difference")
        return True
    if certificate["status"] != "possible":
        raise ValueError("unknown certificate status")
    records = certificate["records"]
    rows: list[int] = []
    support: set[int] = set()
    for record in records:
        coefficients = _integer(record["sensor_coefficients"], "sensor coefficients")
        if coefficients >= 1 << len(a):
            raise ValueError("record uses an unavailable sensor")
        if record["row"] != xor_selected(a, coefficients):
            raise ValueError("record provenance equation is false")
        rows.append(record["row"])
        support.update(i for i in range(len(a)) if coefficients >> i & 1)
    if certificate["acquisition"] != sorted(support):
        raise ValueError("acquisition schedule does not match record provenance")
    decoder = certificate["decoder_coefficients"]
    if len(decoder) != len(t):
        raise ValueError("decoder length differs from target length")
    for target, coefficients in zip(t, decoder):
        _integer(coefficients, "decoder coefficients")
        if coefficients >= 1 << (len(rows) + len(b)):
            raise ValueError("decoder refers to an unavailable value")
        if target != xor_selected(rows + b, coefficients):
            raise ValueError("readback equation is false")
    minimum = rank(t + b) - rank(b)
    if certificate["retained_bits"] != minimum or len(records) != minimum:
        raise ValueError("record does not attain the proved retention minimum")
    if certificate["acquisition_count"] != len(support) or certificate["release_count"] != 1:
        raise ValueError("incorrect acquisition/release cost")
    return True


def decode(certificate: dict[str, Any], record_bits: list[int],
           release_bits: list[int]) -> list[int]:
    """Fresh-reader API: no original input or native-state argument exists."""
    if certificate["status"] != "possible":
        raise ValueError("cannot decode an impossible task")
    if len(record_bits) != certificate["retained_bits"]:
        raise ValueError("incorrect retained record length")
    if len(release_bits) != len(certificate["release_rows"]):
        raise ValueError("incorrect release result length")
    bits = record_bits + release_bits
    if any(type(bit) is not int or bit not in (0, 1) for bit in bits):
        raise ValueError("record and release values must be bits")
    packed = sum(bit << i for i, bit in enumerate(bits))
    return evaluate(certificate["decoder_coefficients"], packed)


class NativeDevice:
    """One initial assignment; release destroys all future probe access."""

    def __init__(self, source: dict[str, Any], x: int) -> None:
        self.contract = compile_source(source)
        _integer(x, "initial assignment")
        if x >= 1 << self.contract.n:
            raise ValueError("initial assignment is out of range")
        self.__x: int | None = x

    def probe(self, gate: str) -> int:
        if self.__x is None:
            raise ValueError("probe after destructive release is unlawful")
        if gate not in self.contract.probes:
            raise ValueError("this gate is not a permitted native probe")
        return parity(self.contract.gate_rows[gate] & self.__x)

    def release(self) -> list[int]:
        if self.__x is None:
            raise ValueError("second release/reset/copy is unavailable")
        result = evaluate(self.contract.release_rows, self.__x)
        self.__x = None
        return result


def execute(source: dict[str, Any], certificate: dict[str, Any], device: NativeDevice,
            audit_sink: Callable[[dict[str, Any]], None] | None = None) -> dict[str, Any]:
    """Execute a static legal schedule using k persistent binary accumulators.

    audit_sink is optional verification instrumentation.  If enabled, its
    full history is ADDITIONAL retained information; it is not passed to the
    decoder and is not included in the protocol's minimum-memory claim.
    """
    check_certificate(source, certificate)
    if device.contract != compile_source(source):
        raise ValueError("native device law differs from the certified source contract")
    if certificate["status"] != "possible":
        raise ValueError("there is no executable winning protocol")
    record = [0] * certificate["retained_bits"]
    for index in certificate["acquisition"]:
        gate = certificate["sensor_gates"][index]
        bit = device.probe(gate)
        for i, description in enumerate(certificate["records"]):
            if description["sensor_coefficients"] >> index & 1:
                record[i] ^= bit
        if audit_sink is not None:
            audit_sink({"action": "probe", "gate": gate, "bit": bit,
                        "accumulators_after": record.copy()})
        # The native flash disappears. No uncharged final sensor value is
        # retained in the execution frame when the destructive action runs.
        del bit
    release = device.release()
    if audit_sink is not None:
        audit_sink({"action": "release", "bits": release.copy(),
                    "record_at_erasure": record.copy()})
    answer = decode(certificate, record, release)
    return {"record_bits": record, "release_bits": release, "answer": answer,
            "native_probe_count": certificate["acquisition_count"],
            "native_release_count": 1,
            "retained_bits_at_erasure": certificate["retained_bits"],
            "transient_probe_display_bits": 1 if certificate["acquisition"] else 0}


def check_trace(source: dict[str, Any], certificate: dict[str, Any],
                events: list[dict[str, Any]], readback: dict[str, Any]) -> bool:
    """Check a witnessed receipt/update history without reading the old input.

    This checks lawful ordering, record arithmetic, native linear consistency,
    and readback. The measurement contract provides the link between the
    witnessed observations and the original specimen.
    """
    check_certificate(source, certificate)
    schedule = certificate["acquisition"]
    if len(events) != len(schedule) + 1:
        raise ValueError("trace length is not the permitted schedule")
    record = [0] * certificate["retained_bits"]
    for event, index in zip(events[:-1], schedule):
        if event.get("action") != "probe" or event.get("gate") != certificate["sensor_gates"][index]:
            raise ValueError("trace probes are missing, reordered, or unlawful")
        bit = event.get("bit")
        if type(bit) is not int or bit not in (0, 1):
            raise ValueError("probe receipt is not a bit")
        for i, description in enumerate(certificate["records"]):
            if description["sensor_coefficients"] >> index & 1:
                record[i] ^= bit
        if event.get("accumulators_after") != record:
            raise ValueError("record update does not follow witnessed receipts")
    release = events[-1]
    if release.get("action") != "release" or release.get("record_at_erasure") != record:
        raise ValueError("erasure happened with a different retained record")
    answer = decode(certificate, record, release["bits"])
    if (readback.get("record_bits") != record or
            readback.get("release_bits") != release["bits"] or
            readback.get("answer") != answer):
        raise ValueError("returned answer differs from witnessed readback")
    observed_rows = [certificate["sensor_rows"][i] for i in schedule]
    observed_bits = [event["bit"] for event in events[:-1]]
    if solve_equations(observed_rows + certificate["release_rows"],
                       observed_bits + release["bits"], certificate["n"]) is None:
        raise ValueError("claimed observations have no lawful initial assignment")
    return True


def graph_source(n: int, edges: list[tuple[int, int]], root: int,
                 targets: list[int] | None = None, title: str = "graph") -> dict[str, Any]:
    if not 0 <= root < n:
        raise ValueError("root is out of range")
    gates: list[dict[str, Any]] = [{"id": f"x{i}", "op": "input", "index": i}
                                  for i in range(n)]
    probes = []
    for i, (u, v) in enumerate(edges):
        if not (0 <= u < n and 0 <= v < n) or u == v:
            raise ValueError("graph edges must join distinct valid vertices")
        name = f"edge_{u}_{v}_{i}"
        gates.append({"id": name, "op": "xor", "args": [f"x{u}", f"x{v}"]})
        probes.append(name)
    targets = list(range(n)) if targets is None else targets
    if any(not 0 <= target < n for target in targets):
        raise ValueError("target vertex is out of range")
    return {"title": title, "n": n, "gates": gates, "probes": probes,
            "release_rows": [1 << root], "target_rows": [1 << q for q in targets],
            "graph": {"edges": [list(edge) for edge in edges], "root": root,
                      "targets": targets}}
