"""Exact JSON I/O for display-discovery inputs and certificates."""
import json
from pathlib import Path


def read(path):
    def fields(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON field {key!r}")
            result[key] = value
        return result

    def unsupported(token):
        raise ValueError(f"expected exact JSON data, found {token!r}")

    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=fields,
                      parse_float=unsupported, parse_constant=unsupported)


def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
