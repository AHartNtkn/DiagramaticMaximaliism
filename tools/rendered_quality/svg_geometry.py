"""Read a deliberately small SVG painting language in native viewport pixels."""

from dataclasses import dataclass
from fractions import Fraction as F
import re
from xml.etree import ElementTree as ET

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
NUM = r"[-+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][-+]?[0-9]+)?"
ID = r"[A-Za-z_][A-Za-z0-9_.:-]*"
COLORS = {
    "black": "#000000",
    "white": "#ffffff",
    "red": "#ff0000",
    "blue": "#0000ff",
    "green": "#008000",
    "gray": "#808080",
    "grey": "#808080",
    "none": "none",
}
PAINT = {
    "fill",
    "stroke",
    "stroke-width",
    "font-family",
    "font-size",
    "text-anchor",
    "dominant-baseline",
    "display",
    "visibility",
    "opacity",
    "fill-opacity",
    "stroke-opacity",
}
COMMON = PAINT | {"id", "transform", "clip-path"}
ATTRS = {
    "svg": PAINT | {"width", "height", "viewBox"},
    "g": COMMON,
    "defs": set(),
    "clipPath": {"id", "clipPathUnits", "transform"},
    "rect": COMMON | {"x", "y", "width", "height"},
    "line": COMMON | {"x1", "y1", "x2", "y2"},
    "circle": COMMON | {"cx", "cy", "r"},
    "text": COMMON | {"x", "y"},
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def number(value):
    s = str(value)
    require(len(s) <= 50 and re.fullmatch(NUM, s), f"Expected a finite SVG number, received {s!r}")
    exponent = s.lower().partition("e")[2]
    require(not exponent or abs(int(exponent)) <= 30, "Coordinate exponent outside the admitted range")
    return F(s)


def nums(value):
    value = value.strip(" \t\r\n")
    separator = r"(?:[ \t\r\n]*,[ \t\r\n]*|[ \t\r\n]+)"
    require(re.fullmatch(NUM + "(?:" + separator + NUM + ")*", value), "Malformed SVG number list")
    return [number(x) for x in re.split(separator, value)]


def color(value):
    value = COLORS.get(value.lower(), value.lower())
    if re.fullmatch(r"#[a-f0-9]{3}", value):
        value = "#" + "".join(c * 2 for c in value[1:])
    require(value == "none" or re.fullmatch(r"#[a-f0-9]{6}", value), f"Unsupported paint {value!r}")
    return value


def contrast(a, b):
    # The declared observer distinguishes two opaque sRGB colors when at
    # least one encoded channel differs by 32. No assertion about human vision.
    if "none" in (a, b):
        return False
    return max(abs(int(a[i : i + 2], 16) - int(b[i : i + 2], 16)) for i in (1, 3, 5)) >= 32


def contains(outer, inner):
    return outer[0] <= inner[0] <= inner[2] <= outer[2] and outer[1] <= inner[1] <= inner[3] <= outer[3]


def overlap(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def expand(b, d):
    return (b[0] - d, b[1] - d, b[2] + d, b[3] + d)


def transform(base, text):
    x, y, scale = base
    rest = text.strip(" \t\r\n")
    while rest:
        m = re.match(r"(translate|scale)[ \t\r\n]*\(([^()]*)\)", rest)
        require(m is not None, "Only translations and positive uniform scales are supported")
        vals = nums(m[2])
        require(len(vals) in (1, 2), "Invalid transform argument count")
        if m[1] == "translate":
            x += scale * vals[0]
            y += scale * (vals[1] if len(vals) == 2 else 0)
        else:
            require(
                vals[0] > 0 and (len(vals) == 1 or vals[1] == vals[0]), "Scale must be positive and uniform"
            )
            scale *= vals[0]
        rest = rest[m.end() :]
        require(not rest or rest[0] in " ,\t\r\n", "Missing delimiter between transforms")
        rest = rest.lstrip(" \t\r\n")
        if rest.startswith(","):
            rest = rest[1:].lstrip(" \t\r\n")
            require(bool(rest), "Missing transform after comma")
    return x, y, scale


def point(t, x, y):
    return t[0] + x * t[2], t[1] + y * t[2]


def rect(a, t):
    x, y, w, h = (number(a.get(k, 0)) for k in ("x", "y", "width", "height"))
    require(w >= 0 and h >= 0, "Rectangle dimensions must be nonnegative")
    return (*point(t, x, y), *point(t, x + w, y + h))


@dataclass
class Mark:
    tag: str
    id: str
    box: tuple
    clip: tuple
    shown: bool
    fill: str
    stroke: str
    sw: F
    order: int
    geo: tuple
    text: str = ""
    font: F = F(0)
    anchor: str = "start"
    baseline: str = "auto"

    def visible(self, resolution, channel="fill"):
        ink = self.fill if channel == "fill" else self.stroke
        return (
            self.shown
            and ink != "none"
            and contains(self.clip, self.box)
            and (
                self.sw >= resolution
                if channel == "stroke"
                else (
                    self.font >= 3 * resolution
                    if self.tag == "text"
                    else min(self.box[2] - self.box[0], self.box[3] - self.box[1]) >= resolution
                )
            )
        )


class Drawing:
    def __init__(self, svg):
        require(isinstance(svg, str) and len(svg) <= 2_000_000, "Expected an SVG of at most 2 MB")
        require(
            "<!" not in svg and "<?" not in svg.lstrip().removeprefix('<?xml version="1.0"?>'),
            "Declarations, entities, stylesheets and comments are outside the SVG subset",
        )
        try:
            self.root = ET.fromstring(svg)
        except ET.ParseError as exc:
            raise ValueError(f"Invalid SVG XML: {exc}") from exc
        require(self.root.tag == "{" + NS + "}svg", "Expected a standalone SVG with SVG namespace")
        self.clips = {}
        ids = set()
        for e in self.root.iter():
            tag = self.tag(e)
            require(
                tag in ATTRS and set(e.attrib) <= ATTRS[tag], f"Unsupported element or attribute on <{tag}>"
            )
            require(
                not (e.tail or "").strip() and (tag == "text" or not (e.text or "").strip()),
                "Unexpected text in SVG",
            )
            require(tag in ("svg", "g", "defs", "clipPath") or not len(e), f"Unexpected child of <{tag}>")
            if "id" in e.attrib:
                ident = e.attrib["id"]
                require(
                    re.fullmatch(ID, ident) and ident not in ids, f"Invalid or duplicate SVG id {ident!r}"
                )
                ids.add(ident)
        a = self.root.attrib
        self.width, self.height = (number(a.get(k, "")) for k in ("width", "height"))
        require(0 < self.width <= 100000 and 0 < self.height <= 100000, "Invalid native viewport dimensions")
        require(
            "viewBox" not in a or nums(a["viewBox"]) == [0, 0, self.width, self.height],
            "Use a native-pixel viewBox beginning at zero",
        )
        for child in self.root:
            if self.tag(child) == "defs":
                for cp in child:
                    require(
                        self.tag(cp) == "clipPath"
                        and "id" in cp.attrib
                        and cp.get("clipPathUnits", "userSpaceOnUse") == "userSpaceOnUse"
                        and len(cp) == 1
                        and self.tag(cp[0]) == "rect",
                        "Expected one user-space rectangle per clip path",
                    )
                    require(
                        set(cp[0].attrib) <= {"x", "y", "width", "height", "transform"},
                        "Unsupported clipping rectangle",
                    )
                    self.clips[cp.get("id")] = cp
        self.marks = {}
        self.walk(self.root, (0, 0, F(1)), (0, 0, self.width, self.height), {}, True)

    @staticmethod
    def tag(e):
        require(e.tag.startswith("{" + NS + "}"), "Only standard SVG elements are accepted")
        return e.tag.split("}")[1]

    def walk(self, e, t, clip, style, shown):
        tag = self.tag(e)
        if tag == "defs":
            require(e in list(self.root), "Definitions must be at the SVG root")
            return
        require(
            tag not in ("defs", "clipPath") and (tag != "svg" or e is self.root),
            "Unexpected nested SVG definition",
        )
        t = transform(t, e.get("transform", ""))
        style = {**style, **{k: v for k, v in e.attrib.items() if k in PAINT}}
        for k, allowed in (
            ("display", {"inline", "none"}),
            ("visibility", {"visible", "hidden"}),
            ("text-anchor", {"start", "middle", "end"}),
            ("dominant-baseline", {"central", "middle", "auto", "alphabetic"}),
        ):
            require(k not in style or style[k] in allowed, f"Unsupported {k}")
        for k in ("opacity", "fill-opacity", "stroke-opacity"):
            require(
                number(style.get(k, "1")) in (0, 1), "Only completely opaque or absent paint is supported"
            )
        shown = shown and style.get("display") != "none" and number(e.get("opacity", "1")) != 0
        if "clip-path" in e.attrib:
            m = re.fullmatch(r"url\(#(" + ID + r")\)", e.get("clip-path"))
            require(m and m[1] in self.clips, "Unknown clip path")
            cp = self.clips[m[1]]
            c = rect(
                cp[0].attrib, transform(transform(t, cp.get("transform", "")), cp[0].get("transform", ""))
            )
            clip = (max(clip[0], c[0]), max(clip[1], c[1]), min(clip[2], c[2]), min(clip[3], c[3]))
        if tag in ("g", "svg"):
            for child in e:
                self.walk(child, t, clip, style, shown)
            return
        fill = color(style.get("fill", "black")) if number(style.get("fill-opacity", 1)) else "none"
        stroke = color(style.get("stroke", "none")) if number(style.get("stroke-opacity", 1)) else "none"
        sw = number(style.get("stroke-width", 1)) * t[2]
        require(sw >= 0, "Negative stroke width")
        if sw == 0:
            stroke = "none"
        ident = e.get("id")
        require(ident is not None, "Every visible primitive needs a correspondence id")
        font = F(0)
        txt = ""
        if tag == "line":
            geo = tuple(point(t, number(e.get("x" + k, 0)), number(e.get("y" + k, 0))) for k in ("1", "2"))
            (x, y), (z, w) = geo
            box = expand((min(x, z), min(y, w), max(x, z), max(y, w)), sw / 2)
        elif tag == "circle":
            x, y = point(t, number(e.get("cx", 0)), number(e.get("cy", 0)))
            r = number(e.get("r", 0)) * t[2]
            require(r >= 0, "Negative circle radius")
            geo = (x, y, r)
            box = (x - r, y - r, x + r, y + r)
        elif tag == "rect":
            geo = rect(e.attrib, t)
            box = geo
        else:
            require(stroke == "none", "Stroked text is outside the label model")
            require(
                style.get("font-family", "sans-serif") in ("sans-serif", "serif", "DejaVu Sans", "Arial"),
                "Only plain unstyled text in the declared font families is supported",
            )
            txt = e.text or ""
            require(
                txt.isascii() and txt.isprintable() and txt == txt.strip() and "  " not in txt,
                "Use printable ASCII labels without collapsed whitespace",
            )
            font = number(style.get("font-size", 16)) * t[2]
            require(font > 0, "Font size must be positive")
            x, y = point(t, number(e.get("x", 0)), number(e.get("y", 0)))
            # Conservative inspection boxes for plain ASCII labels, not font measurements.
            width = font * F(6, 5) * len(txt)
            anchor = style.get("text-anchor", "start")
            left = x if anchor == "start" else x - width if anchor == "end" else x - width / 2
            top = (
                y - font
                if style.get("dominant-baseline", "auto") in ("auto", "alphabetic")
                else y - font * F(3, 4)
            )
            geo = (x, y)
            box = (left, top, left + width, top + font * F(3, 2))
        mark = Mark(
            tag,
            ident,
            box,
            clip,
            shown and style.get("visibility") != "hidden",
            fill,
            stroke,
            sw,
            len(self.marks),
            geo,
            txt,
            font,
            style.get("text-anchor", "start"),
            style.get("dominant-baseline", "auto"),
        )
        self.marks[ident] = mark
