#!/usr/bin/env python3
"""Build a dependency-free Q90 HTML explorer from input/certificate pairs.

Usage: python3 -I build_explorer.py INPUT CERT OUTPUT.html [--pair INPUT CERT ...]
This renderer binds each certificate to the input bytes. Mathematical acceptance
is the isolated checker's responsibility; use the replay pipeline before viewing.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + key)
        result[key] = value
    return result


def reject_noninteger(value):
    raise ValueError("nonintegral JSON number: " + value)


def load(path):
    raw = Path(path).read_bytes()
    return raw, json.loads(raw, object_pairs_hook=unique_object,
                           parse_float=reject_noninteger,
                           parse_constant=reject_noninteger)


def decimal_strings(value):
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return value
    if isinstance(value, int):
        return str(value)
    if isinstance(value, list):
        return [decimal_strings(item) for item in value]
    if isinstance(value, dict):
        return {key: decimal_strings(item) for key, item in value.items()}
    raise ValueError("unexpected JSON value type")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("certificate")
    parser.add_argument("output")
    parser.add_argument("--pair", nargs=2, action="append", default=[],
                        metavar=("INPUT", "CERT"))
    args = parser.parse_args()
    worlds = []
    for input_path, cert_path in [(args.input, args.certificate)] + args.pair:
        raw, source = load(input_path)
        _, certificate = load(cert_path)
        if source.get("format") != "q90-world-v1":
            raise ValueError("unsupported input format")
        if certificate.get("format") != "q90-certificate-v1":
            raise ValueError("unsupported certificate format")
        digest = hashlib.sha256(raw).hexdigest()
        if certificate.get("input_sha256") != digest:
            raise ValueError("certificate does not bind exact input bytes: " + str(input_path))
        for key in ("posets", "nets"):
            if len(source[key]) != len(certificate[key]):
                raise ValueError("input/certificate collection length mismatch")
            if [item["id"] for item in source[key]] != [item["id"] for item in certificate[key]]:
                raise ValueError("input/certificate identifier order mismatch")
        worlds.append({"input": source, "certificate": certificate,
                       "source": Path(input_path).name, "sha256": digest})
    data = json.dumps(decimal_strings(worlds), ensure_ascii=True, separators=(",", ":"))
    # User-supplied labels cannot terminate the non-executable JSON script.
    data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    template = Path(__file__).with_name("explorer_template.html").read_text(encoding="utf-8")
    if template.count("__Q90_DATA__") != 1:
        raise ValueError("template must have exactly one data insertion point")
    result = template.replace("__Q90_DATA__", data)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(result, encoding="utf-8")
    print(json.dumps({"status": "written", "output": str(output),
                      "worlds": len(worlds), "bytes": len(result.encode("utf-8"))}))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        print("explorer error: " + str(error), file=sys.stderr)
        sys.exit(1)
