#!/usr/bin/env python3
"""Build the deterministic offline explorer from explicit certified declarations."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False)


def build(root=ROOT):
    worlds=[]; identities=set()
    for path in sorted((root/"worlds").glob("*.json")):
        spec=json.loads(path.read_text(encoding="utf-8"))
        if spec["id"] in identities: raise ValueError("duplicate subject ID: "+spec["id"])
        identities.add(spec["id"])
        cert=json.loads((root/"certificates"/path.name).read_text(encoding="utf-8"))
        if cert["subject_hash"]!=hashlib.sha256(canonical(spec).encode()).hexdigest():
            raise ValueError("certificate source binding mismatch: "+path.name)
        worlds.append(dict(spec=spec,certificate=cert))
    if not worlds: raise ValueError("no subjects")
    data=canonical(dict(worlds=worlds)).replace("<","\\u003c").replace("\u2028","\\u2028").replace("\u2029","\\u2029")
    js=(root/"explorer.js").read_text(encoding="utf-8")
    if re.search(r"</script\s",js,re.I) or "</script>" in js.lower():
        raise ValueError("unsafe script terminator in explorer source")
    template=(root/"explorer.html.in").read_text(encoding="utf-8")
    if template.count("__Q88_DATA__")!=1 or template.count("__Q88_JS__")!=1:
        raise ValueError("template must have exactly one data and source placeholder")
    html=template.replace("__Q88_DATA__",data).replace("__Q88_JS__",js)
    urls=re.findall(r"https?://[^\s\"'<>`]+",html)
    external=[u for u in urls if u!="http://www.w3.org/2000/svg"]
    if external: raise ValueError("non-SVG URL in offline explorer: "+repr(external))
    if re.search(r'<(?:script|img|iframe|link)\b[^>]*(?:src|href)\s*=',html,re.I):
        raise ValueError("external asset element in offline explorer")
    if "__Q88_" in html: raise ValueError("unexpanded placeholder")
    return html


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--out",default=str(ROOT/"explorer.html"))
    a=p.parse_args(); data=build().encode("utf-8"); Path(a.out).write_bytes(data)
    print(json.dumps(dict(status="built",worlds=len(list((ROOT/"worlds").glob("*.json"))),bytes=len(data),
                         sha256=hashlib.sha256(data).hexdigest(),external_resources=0)))


if __name__=="__main__":
    main()
