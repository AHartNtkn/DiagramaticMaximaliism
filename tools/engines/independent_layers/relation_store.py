"""Exact, charged public encodings of an explicit Boolean relation.

Names are one-based.  A sparse code stores the symmetric difference from
``b == a or b == a + 1`` in two sorted integer arrays.  A dense code stores
the complete table in little-endian packed words.  Neither format retains
the compiler's source matrix.  All public arrays occur in the returned JSON
dictionary; there is no process-global index or cache.

``storage_bits`` is the size of the specified binary serialization, not the
size of Python integers or JSON.  Its header is an eight-bit version, a
one-bit mode, Elias-gamma(n), and a fixed-width exception count.  Array
lengths, key widths and word widths follow from that header.  The JSON
also exposes those derived quantities and operation counters for auditing.

Work counters count the named events, not CPU cycles.  ``temporary_peak_bits``
is a conservative bound on materialized packed payloads during the operation,
excluding the caller's source matrix and Python object/allocator overhead.
Immutable edit snapshots are charged separately from logical array edits.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any


FORMAT = "independent-layers-relation-v1"
WORK_KEYS = (
    "source_entry_reads", "source_entry_validations", "base_tests",
    "key_comparisons", "exception_keys_read", "exception_keys_written",
    "dense_word_reads", "dense_word_writes", "bit_tests",
    "candidate_names_tested", "result_names_written",
    "snapshot_keys_copied", "snapshot_words_copied", "list_items_shifted",
    "rebuild_entry_tests", "representation_switches", "temporary_peak_bits",
)


def _work() -> dict[str, int]:
    return dict.fromkeys(WORK_KEYS, 0)


def _add(work: dict[str, int] | None, name: str, amount: int = 1) -> None:
    if work is not None:
        work[name] = work.get(name, 0) + amount


def _peak(work: dict[str, int], amount: int) -> None:
    work["temporary_peak_bits"] = max(work["temporary_peak_bits"], amount)


def _integer(value: Any, label: str, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{label} must be an integer >= {minimum}")
    return value


def _bit(value: Any) -> int:
    if not isinstance(value, (bool, int)) or value not in (0, 1):
        raise ValueError("relation entries must be Boolean or integer 0/1")
    return int(value)


def _mode(prefer: str) -> str:
    aliases = {"auto": "auto", "sparse": "successor_xor",
               "successor_xor": "successor_xor", "dense": "dense"}
    if not isinstance(prefer, str) or prefer not in aliases:
        raise ValueError("prefer must be auto, sparse, successor_xor, or dense")
    return aliases[prefer]


def _parameters(n: int) -> tuple[int, int, int, int]:
    total = n * n
    key_bits = max(1, (total - 1).bit_length())
    word_bits = max(64, (total + 1).bit_length())
    header_bits = 9 + (2 * n.bit_length() - 1) + max(1, total.bit_length())
    return total, key_bits, word_bits, header_bits


def _choose(n: int, exceptions: int, prefer: str) -> str:
    chosen = _mode(prefer)
    if chosen != "auto":
        return chosen
    total, key_bits, word_bits, _ = _parameters(n)
    dense_bits = ((total + word_bits - 1) // word_bits) * word_bits
    return "successor_xor" if 2 * exceptions * key_bits <= dense_bits else "dense"


def _base(a: int, b: int, work: dict[str, int] | None = None) -> int:
    _add(work, "base_tests")
    return int(b == a or b == a + 1)


def _lower_bound(values: list[int], key: int,
                 work: dict[str, int] | None) -> int:
    lo, hi = 0, len(values)
    while lo < hi:
        mid = (lo + hi) // 2
        _add(work, "exception_keys_read")
        _add(work, "key_comparisons")
        if values[mid] < key:
            lo = mid + 1
        else:
            hi = mid
    return lo


def _member(values: list[int], key: int,
            work: dict[str, int] | None) -> bool:
    index = _lower_bound(values, key, work)
    if index == len(values):
        return False
    _add(work, "exception_keys_read")
    _add(work, "key_comparisons")
    return values[index] == key


def _sort_keys(values: list[int], work: dict[str, int]) -> list[int]:
    """Bottom-up merge sort with comparisons and destination writes counted."""
    size = len(values)
    if size < 2:
        return values
    scratch = [0] * size
    _add(work, "exception_keys_written", size)
    width = 1
    current, other = values, scratch
    while width < size:
        for start in range(0, size, 2 * width):
            middle = min(start + width, size)
            stop = min(start + 2 * width, size)
            left, right = start, middle
            for dest in range(start, stop):
                if right == stop:
                    item = current[left]
                    left += 1
                    _add(work, "exception_keys_read")
                elif left == middle:
                    item = current[right]
                    right += 1
                    _add(work, "exception_keys_read")
                else:
                    _add(work, "exception_keys_read", 2)
                    _add(work, "key_comparisons")
                    if current[left] <= current[right]:
                        item = current[left]
                        left += 1
                    else:
                        item = current[right]
                        right += 1
                other[dest] = item
                _add(work, "exception_keys_written")
        current, other = other, current
        width *= 2
    return current


def _make_code(n: int, mode: str, exception_count: int,
               work: dict[str, int], *, row: list[int] | None = None,
               column: list[int] | None = None,
               words: list[int] | None = None) -> dict[str, Any]:
    total, key_bits, word_bits, header_bits = _parameters(n)
    payload_bits = (2 * exception_count * key_bits if mode == "successor_xor"
                    else ((total + word_bits - 1) // word_bits) * word_bits)
    code: dict[str, Any] = {
        "format": FORMAT, "mode": mode, "n": n,
        "exception_count": exception_count,
        "key_bits": key_bits, "word_bits": word_bits,
        "header_bits": header_bits, "payload_bits": payload_bits,
        "storage_bits": header_bits + payload_bits,
        "construction_work": dict(work),
    }
    if mode == "successor_xor":
        if row is None or column is None:
            raise ValueError("sparse code needs both exception arrays")
        code["row_exceptions"] = row
        code["column_exceptions"] = column
    else:
        if words is None:
            raise ValueError("dense code needs packed words")
        code["words"] = words
    return code


def _dimension(code: Mapping[str, Any]) -> int:
    if not isinstance(code, Mapping) or code.get("format") != FORMAT:
        raise ValueError("unknown public relation format")
    n = _integer(code.get("n"), "n", 1)
    if code.get("mode") not in ("successor_xor", "dense"):
        raise ValueError("unknown public relation mode")
    return n


def _name(n: int, name: int) -> int:
    _integer(name, "name", 1)
    if name > n:
        raise ValueError("name exceeds relation dimension")
    return name


def compile_relation(matrix: Sequence[Sequence[int]],
                     prefer: str = "auto") -> dict[str, Any]:
    """Read each explicit source entry once and return a standalone JSON code.

    The compiler temporarily packs the table before choosing a representation.
    Those words are discarded when the returned representation is sparse.
    """
    _mode(prefer)
    if isinstance(matrix, (str, bytes)) or not isinstance(matrix, Sequence):
        raise ValueError("relation must be a nonempty square sequence")
    n = len(matrix)
    _integer(n, "n", 1)
    total, key_bits, word_bits, _ = _parameters(n)
    work = _work()
    words = [0] * ((total + word_bits - 1) // word_bits)
    _add(work, "dense_word_writes", len(words))
    row_exceptions: list[int] = []
    for a, row in enumerate(matrix, 1):
        if isinstance(row, (str, bytes)) or not isinstance(row, Sequence) or len(row) != n:
            raise ValueError("relation must be square")
        for b, raw in enumerate(row, 1):
            _add(work, "source_entry_reads")
            _add(work, "source_entry_validations")
            bit = _bit(raw)
            key = (a - 1) * n + b - 1
            if bit:
                index, offset = divmod(key, word_bits)
                _add(work, "dense_word_reads")
                words[index] |= 1 << offset
                _add(work, "dense_word_writes")
            if bit != _base(a, b, work):
                row_exceptions.append(key)
                _add(work, "exception_keys_written")
    exception_count = len(row_exceptions)
    chosen = _choose(n, exception_count, prefer)
    _peak(work, len(words) * word_bits + exception_count * key_bits)
    if chosen == "dense":
        return _make_code(n, chosen, exception_count, work, words=words)
    column_exceptions = []
    for key in row_exceptions:
        _add(work, "exception_keys_read")
        a, b = divmod(key, n)
        column_exceptions.append(b * n + a)
        _add(work, "exception_keys_written")
    _peak(work, len(words) * word_bits + 3 * exception_count * key_bits)
    column_exceptions = _sort_keys(column_exceptions, work)
    return _make_code(n, chosen, exception_count, work,
                      row=row_exceptions, column=column_exceptions)


def _lookup_value(code: Mapping[str, Any], a: int, b: int,
                  work: dict[str, int] | None = None) -> int:
    n = _dimension(code)
    _name(n, a)
    _name(n, b)
    key = (a - 1) * n + b - 1
    if code["mode"] == "dense":
        index, offset = divmod(key, code["word_bits"])
        _add(work, "dense_word_reads")
        _add(work, "bit_tests")
        return (code["words"][index] >> offset) & 1
    return _base(a, b, work) ^ int(_member(code["row_exceptions"], key, work))


def value(code: Mapping[str, Any], a: int, b: int,
          work: dict[str, int] | None = None) -> int:
    """Return R(a,b), charging public lookup operations if a counter is supplied."""
    return _lookup_value(code, a, b, work)


def _sparse_names(code: Mapping[str, Any], name: int, incoming_side: bool,
                  work: dict[str, int] | None) -> list[int]:
    n = code["n"]
    keys = code["column_exceptions" if incoming_side else "row_exceptions"]
    first = _lower_bound(keys, (name - 1) * n, work)
    last = _lower_bound(keys, name * n, work)
    base = ([name - 1, name] if incoming_side and name > 1 else
            [name] if incoming_side else
            [name, name + 1] if name < n else [name])
    removed: set[int] = set()
    extras: list[int] = []
    for index in range(first, last):
        _add(work, "exception_keys_read")
        other = keys[index] % n + 1
        _add(work, "candidate_names_tested")
        if other == name or other == name + (-1 if incoming_side else 1):
            removed.add(other)
        else:
            extras.append(other)
    kept = []
    for other in base:
        _add(work, "candidate_names_tested")
        if other not in removed:
            kept.append(other)
    result: list[int] = []
    i = j = 0
    while i < len(kept) and j < len(extras):
        _add(work, "key_comparisons")
        if kept[i] < extras[j]:
            result.append(kept[i])
            i += 1
        else:
            result.append(extras[j])
            j += 1
    result.extend(kept[i:])
    result.extend(extras[j:])
    _add(work, "result_names_written", len(result))
    return result


def neighbors(code: Mapping[str, Any], a: int,
              work: dict[str, int] | None = None) -> list[int]:
    """Sorted right names adjacent to the given left name."""
    n = _dimension(code)
    _name(n, a)
    if code["mode"] == "successor_xor":
        return _sparse_names(code, a, False, work)
    result = []
    for b in range(1, n + 1):
        _add(work, "candidate_names_tested")
        if value(code, a, b, work):
            result.append(b)
            _add(work, "result_names_written")
    return result


def incoming(code: Mapping[str, Any], b: int,
             work: dict[str, int] | None = None) -> list[int]:
    """Sorted left names adjacent to the given right name."""
    n = _dimension(code)
    _name(n, b)
    if code["mode"] == "successor_xor":
        return _sparse_names(code, b, True, work)
    result = []
    for a in range(1, n + 1):
        _add(work, "candidate_names_tested")
        if value(code, a, b, work):
            result.append(a)
            _add(work, "result_names_written")
    return result


def _reencode(code: Mapping[str, Any], target: str,
              work: dict[str, int]) -> dict[str, Any]:
    """Paid representation switch; source entries come from the old code."""
    n = code["n"]
    total, key_bits, word_bits, _ = _parameters(n)
    words = [0] * ((total + word_bits - 1) // word_bits)
    row_exceptions: list[int] = []
    _add(work, "dense_word_writes", len(words))
    for a in range(1, n + 1):
        for b in range(1, n + 1):
            _add(work, "rebuild_entry_tests")
            bit = value(code, a, b, work)
            key = (a - 1) * n + b - 1
            if bit:
                index, offset = divmod(key, word_bits)
                _add(work, "dense_word_reads")
                words[index] |= 1 << offset
                _add(work, "dense_word_writes")
            if bit != _base(a, b, work):
                row_exceptions.append(key)
                _add(work, "exception_keys_written")
    e = len(row_exceptions)
    _add(work, "representation_switches")
    _peak(work, 2 * code["payload_bits"] + len(words) * word_bits + 3 * e * key_bits)
    if target == "dense":
        return _make_code(n, target, e, work, words=words)
    column = []
    for key in row_exceptions:
        _add(work, "exception_keys_read")
        a, b = divmod(key, n)
        column.append(b * n + a)
        _add(work, "exception_keys_written")
    column = _sort_keys(column, work)
    return _make_code(n, target, e, work, row=row_exceptions, column=column)


def edit(code: Mapping[str, Any], a: int, b: int, value: int,
         prefer: str | None = None) -> tuple[dict[str, Any], dict[str, int]]:
    """Return a code for an addressed R-entry assignment and its paid work.

    ``prefer=None`` preserves the existing representation.  Passing ``auto``
    re-evaluates the packed-space choice.  An immutable host snapshot copies
    the current packed arrays; those copies are additional to logical edits.
    The old code is never modified, including its diagnostic counters.
    """
    n = _dimension(code)
    _name(n, a)
    _name(n, b)
    new_bit = _bit(value)
    if prefer is not None:
        _mode(prefer)
    work = _work()
    old_bit = _lookup_value(code, a, b, work)
    base_bit = _base(a, b, work)
    old_e = code["exception_count"]
    new_e = old_e + int(new_bit != base_bit) - int(old_bit != base_bit)
    mode = code["mode"]
    key = (a - 1) * n + b - 1
    if mode == "dense":
        words = list(code["words"])
        _add(work, "snapshot_words_copied", len(words))
        if old_bit != new_bit:
            index, offset = divmod(key, code["word_bits"])
            _add(work, "dense_word_reads")
            words[index] ^= 1 << offset
            _add(work, "dense_word_writes")
        revised = _make_code(n, mode, new_e, work, words=words)
    else:
        row = list(code["row_exceptions"])
        column = list(code["column_exceptions"])
        _add(work, "snapshot_keys_copied", len(row) + len(column))
        if old_bit != new_bit:
            for keys, changed_key in ((row, key),
                                      (column, (b - 1) * n + a - 1)):
                index = _lower_bound(keys, changed_key, work)
                if old_bit != base_bit:
                    shifted = len(keys) - index - 1
                    keys.pop(index)
                    _add(work, "list_items_shifted", shifted)
                    _add(work, "exception_keys_written", shifted)
                else:
                    shifted = len(keys) - index
                    keys.insert(index, changed_key)
                    _add(work, "list_items_shifted", shifted)
                    _add(work, "exception_keys_written", shifted + 1)
        revised = _make_code(n, mode, new_e, work, row=row, column=column)
    _peak(work, code["payload_bits"] + revised["payload_bits"])
    target = mode if prefer is None else _choose(n, new_e, prefer)
    if target != mode:
        revised = _reencode(revised, target, work)
    revised["construction_work"] = dict(work)
    return revised, dict(work)


def validate(code: Mapping[str, Any]) -> None:
    """Check a code fully.  Query helpers assume a genuine compiled code.

    This convenience validator is not the independent evidence checker.
    It performs complete scans, so callers should not invoke it per lookup.
    """
    n = _dimension(code)
    total, key_bits, word_bits, header_bits = _parameters(n)
    e = _integer(code.get("exception_count"), "exception_count")
    if e > total:
        raise ValueError("exception count exceeds matrix size")
    common = {"format", "mode", "n", "exception_count", "key_bits", "word_bits",
              "header_bits", "payload_bits", "storage_bits", "construction_work"}
    expected = common | ({"row_exceptions", "column_exceptions"}
                         if code["mode"] == "successor_xor" else {"words"})
    if set(code) != expected:
        raise ValueError("unexpected or missing public relation fields")
    if code["key_bits"] != key_bits or code["word_bits"] != word_bits:
        raise ValueError("incorrect derived packing width")
    payload = (2 * e * key_bits if code["mode"] == "successor_xor" else
               ((total + word_bits - 1) // word_bits) * word_bits)
    if (code["header_bits"], code["payload_bits"], code["storage_bits"]) != (
            header_bits, payload, header_bits + payload):
        raise ValueError("incorrect packed public storage accounting")
    work = code["construction_work"]
    if not isinstance(work, dict) or set(work) != set(WORK_KEYS):
        raise ValueError("invalid work-counter fields")
    for count in work.values():
        _integer(count, "work counter")
    if code["mode"] == "successor_xor":
        row, column = code["row_exceptions"], code["column_exceptions"]
        for keys in (row, column):
            if not isinstance(keys, list) or len(keys) != e:
                raise ValueError("exception-array length mismatch")
            for key in keys:
                _integer(key, "exception key")
                if key >= total:
                    raise ValueError("exception key exceeds matrix size")
            if any(x >= y for x, y in zip(keys, keys[1:])):
                raise ValueError("exception keys must be strictly increasing")
        transposed = sorted((key % n) * n + key // n for key in row)
        if column != transposed:
            raise ValueError("column exception index differs from transpose")
    else:
        words = code["words"]
        if not isinstance(words, list) or len(words) != (total + word_bits - 1) // word_bits:
            raise ValueError("dense word-array length mismatch")
        for word in words:
            _integer(word, "packed word")
            if word >= 1 << word_bits:
                raise ValueError("packed word exceeds word width")
        used = total % word_bits
        if used and words[-1] >> used:
            raise ValueError("nonzero high padding in dense matrix")
        actual = sum(value(code, a, b) != _base(a, b)
                     for a in range(1, n + 1) for b in range(1, n + 1))
        if actual != e:
            raise ValueError("dense exception count is incorrect")
