#!/usr/bin/env python3
"""Embed a Q76 catalogue and engine in one offline HTML document."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def unique_record(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def invalid_number(value):
    raise ValueError(f"noninteger literal {value}")


def safe_integer(literal):
    value = int(literal)
    if abs(value) > 9_007_199_254_740_991:
        raise ValueError(f"integer requires a tagged decimal encoding: {literal}")
    return value


def load_bytes(source):
    return json.loads(
        source.decode("utf-8"), object_pairs_hook=unique_record,
        parse_int=safe_integer, parse_float=invalid_number, parse_constant=invalid_number,
    )


def semantic_key(value):
    """Typed equality, normalizing safe raw integers and canonical tagged integers."""
    if type(value) is int:
        return ("integer", str(value))
    if isinstance(value, list):
        return ("list", tuple(map(semantic_key, value)))
    if isinstance(value, dict):
        if "$z" in value:
            digits = value["$z"]
            if set(value) != {"$z"} or not isinstance(digits, str) or not re.fullmatch("0|-?[1-9][0-9]*", digits):
                raise ValueError("invalid integer tag")
            return ("integer", digits)
        return ("record", tuple((k, semantic_key(v)) for k, v in sorted(value.items())))
    return (type(value).__name__, value)


def embed(catalogue, output):
    records = load_bytes(catalogue.read_bytes())
    trusted = {}
    for path in (catalogue.parent / "specs").glob("*.json"):
        source = path.read_bytes()
        trusted[sha256(source).hexdigest()] = load_bytes(source)
    if not isinstance(records, list) or not records:
        raise ValueError("a nonempty catalogue array is required")
    digests = set()
    for entry in records:
        if not isinstance(entry, dict) or set(entry) != {"spec", "spec_sha256", "examples"}:
            raise ValueError("invalid catalogue entry fields")
        digest = entry["spec_sha256"]
        if not re.fullmatch("[0-9a-f]{64}", digest) or digest in digests:
            raise ValueError("invalid or duplicate specification SHA-256")
        if digest not in trusted or semantic_key(entry["spec"]) != semantic_key(trusted[digest]):
            raise ValueError("embedded specification differs from its trusted source")
        if semantic_key(entry["examples"]) != semantic_key(trusted[digest]["examples"]):
            raise ValueError("catalogue examples differ from the trusted specification")
        if entry["spec"]["format"] != "q76-spec-v1" or not entry["examples"]:
            raise ValueError("each specification requires at least one example")
        digests.add(digest)
    data = json.dumps(records, ensure_ascii=True, allow_nan=False, separators=(",", ":"))
    # The HTML parser recognizes closing script tags even in application/json.
    data = data.replace("<", r"\u003c").replace(">", r"\u003e").replace("&", r"\u0026")
    engine = (HERE / "engine.js").read_text(encoding="utf-8")
    if re.search(r"</script\b", engine, re.I):
        raise ValueError("unexpected script terminator in engine")
    template = (HERE / "workbench-template.html").read_text(encoding="utf-8")
    markers = {"__Q76_CATALOGUE__": data, "__Q76_ENGINE__": engine}
    if any(template.count(marker) != 1 for marker in markers):
        raise ValueError("workbench template must have one slot per embedded resource")
    document = re.sub("__Q76_(CATALOGUE|ENGINE)__", lambda m: markers[m[0]], template)
    output.write_text(document, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path, help="catalogue JSON with sibling specs/ directory of trusted source files")
    parser.add_argument("output", type=Path, help="destination HTML")
    args = parser.parse_args()
    embed(args.catalogue, args.output)
