"""Draw the generated marks, one-round gates and transport tests as SVG."""

from html import escape
from textwrap import wrap


PAPER = "#fbfaf5"
NAVY = "#172f40"
INK = "#314b5a"
TEAL = "#006a61"
AMBER = "#a14d00"
GRAY = "#dae2df"
FAINT = "#f0f3ef"
WIDTH = 880
LIMIT = 12


def _bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask -= low


def _safe(value):
    # XML 1.0 excludes control characters and lone surrogates. Make them visible.
    return "".join(ch if (ord(ch) in (9, 10, 13) or 32 <= ord(ch) <= 0xd7ff
                           or 0xe000 <= ord(ch) <= 0xfffd or 0x10000 <= ord(ch) <= 0x10ffff)
                   else ascii(ch)[1:-1] for ch in str(value))


class _Page:
    def __init__(self):
        self.body = []
        self.y = 22

    def line(self, x1, y1, x2, y2, color=GRAY, arrow=False):
        end = ' marker-end="url(#arrow)"' if arrow else ''
        self.body.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
                         f'stroke="{color}" stroke-width="1.6"{end}/>')

    def text(self, x, y, value, size=15, color=INK, bold=False, align="start"):
        weight = 700 if bold else 400
        self.body.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                         f'font-weight="{weight}" text-anchor="{align}">'
                         f'{escape(_safe(value))}</text>')

    def paragraph(self, value, size=15, bold=False, color=INK, x=28):
        # Monospace fallback and conservative column count allow long supplied labels.
        chars = max(4, int((WIDTH - x - 30) / (size * .72)))
        for line in wrap(_safe(value), width=chars) or [""]:
            self.y += size + 6
            self.text(x, self.y, line, size, color, bold)
        self.y += 2

    def section(self, title):
        self.y += 15
        self.line(28, self.y, WIDTH - 28, self.y)
        self.y += 7
        self.paragraph(title, 21, True, NAVY)

    def circle(self, x, y, state):
        fill = {"selected": TEAL, "added": PAPER, "off": PAPER}[state]
        stroke = {"selected": TEAL, "added": AMBER, "off": INK}[state]
        self.body.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{fill}" '
                         f'stroke="{stroke}" stroke-width="1.7"/>')
        if state == "added":
            self.line(x - 4, y, x + 4, y, AMBER)
            self.line(x, y - 4, x, y + 4, AMBER)

    def trim(self, shown, total, what):
        if shown < total:
            self.paragraph(f"Showing {shown} of {total} {what}. "
                           f"The JSON lists the other {total - shown}.", 13)

    def finish(self, title):
        height = self.y + 28
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" '
                f'width="100%" role="img" aria-labelledby="title">'
                f'<title id="title">{escape(_safe(title))}</title>'
                '<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" '
                'refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7 Z" '
                f'fill="{INK}"/></marker></defs><rect width="{WIDTH}" height="{height}" '
                f'fill="{PAPER}"/><g font-family="ui-monospace,monospace">'
                + "".join(self.body) + "</g></svg>\n")


def _default_selection(codes, size):
    # The first missing code is at most len(codes), even for a very wide basis.
    for k, code in enumerate(sorted(codes)):
        if k != code:
            return k
    if len(codes) < (1 << size):
        return len(codes)
    return codes[-1]


def _rule_diagram(page, premise, head, selection):
    inputs = list(_bits(premise))
    row_height = 23
    y0 = page.y + 19
    middle = y0 + max(0, len(inputs) - 1) * row_height / 2
    for pos, bit in enumerate(inputs):
        y = y0 + row_height * pos
        page.circle(48, y, "selected" if selection & (1 << bit) else "off")
        page.text(66, y + 5, f"g{bit}", 14, INK, True)
        page.line(170, y, 293, middle, INK, True)
    if not inputs:
        page.text(48, y0 + 5, "empty premise", 14)
    page.body.append(f'<rect x="300" y="{middle-12}" width="56" height="25" '
                     f'rx="5" fill="{FAINT}" stroke="{INK}"/>')
    page.text(328, middle + 5, "AND", 14, INK, True, "middle")
    page.line(357, middle, 415, middle, INK, True)
    page.text(426, middle + 5, f"g{head}", 15, NAVY, True)
    active = selection & premise == premise
    page.text(555, middle + 5, "fires" if active else "idle", 14,
              TEAL if active else INK, active)
    page.y = y0 + (max(1, len(inputs)) - 1) * row_height + 16
    page.line(34, page.y, WIDTH - 34, page.y)


def render_svg(artifact, selection=None):
    """Draw one raw selection, the simultaneous closure rules, and legal selections."""
    source, basis = artifact["source"], artifact["basis"]
    labels, codes, rules = source["labels"], artifact["codes"], artifact["rules"]
    nbits = len(basis)
    if selection is None:
        selection = _default_selection(codes, nbits)
    if type(selection) is not int or not 0 <= selection < (1 << nbits):
        raise ValueError(f"selection must be a nonnegative {nbits}-bit mask")
    closed = selection
    for rule in rules:
        if selection & rule["premise"] == rule["premise"]:
            closed |= 1 << rule["conclusion"]
    title = f"Selection language · {source.get('name', 'finite lattice')}"
    page = _Page()
    page.paragraph(title, 24, True, NAVY)
    page.paragraph(f"{len(labels)} lattice elements   ·   {nbits} marks   ·   {len(rules)} rules")
    page.paragraph("Meet of legal selections = overlap. " +
                   ("Join of legal selections = union (distributive)."
                    if artifact["distributive"] else
                    "Join of legal selections = union followed by closure."))
    page.section("Raw selection and its closure")
    page.y += 24
    for x, state, caption in [(40, "selected", "selected"), (230, "added", "added by closure"),
                              (590, "off", "absent")]:
        page.circle(x, page.y, state)
        page.text(x + 17, page.y + 5, caption, 14)
    page.y += 10
    for bit, index in enumerate(basis):
        top = page.y
        page.paragraph(f"g{bit}  ·  x{index} ({labels[index]})", x=64)
        state = "selected" if selection >> bit & 1 else "added" if closed >> bit & 1 else "off"
        page.circle(42, top + 16, state)
    if not basis:
        page.paragraph("This lattice has zero marks. Its selection is empty.")
    value = codes.index(closed)
    page.paragraph(f"The closed selection depicts x{value} ({labels[value]}).", 15, True, NAVY)
    page.section("One-round closure rules")
    if rules:
        page.paragraph("Read each premise in the raw selection. Add every conclusion whose gate fires.")
        shown = rules[:LIMIT]
        page.trim(len(shown), len(rules), "rules")
        for rule in shown:
            _rule_diagram(page, rule["premise"], rule["conclusion"], selection)
    else:
        page.paragraph("There are no closure rules. Every raw selection is legal.")
    page.section("Legal selections")
    page.paragraph("Each row names a lattice element. A filled circle marks membership.")
    limit = len(codes) if len(codes) <= 16 else LIMIT
    page.trim(limit, len(codes), "legal selections")
    for index, code in enumerate(codes[:limit]):
        page.y += 3
        page.paragraph(f"x{index} ({labels[index]})", 15, True, NAVY)
        if nbits:
            step = max(67, (len(str(nbits - 1)) + 2) * 10 + 27)
            per_row = max(1, (WIDTH - 70) // step)
            for start in range(0, nbits, per_row):
                page.y += 23
                for pos, bit in enumerate(range(start, min(start + per_row, nbits))):
                    x = 44 + pos * step
                    page.circle(x, page.y - 4, "selected" if code >> bit & 1 else "off")
                    page.text(x + 14, page.y, f"g{bit}", 13)
        else:
            page.paragraph("∅", 14)
        page.y += 10
        page.line(34, page.y, WIDTH - 34, page.y)
    return page.finish(title)


def _mask_text(mask, prefix):
    return "{" + ", ".join(f"{prefix}{bit}" for bit in _bits(mask)) + "}"


def render_map_svg(domain, codomain, map_data, reading=None):
    """Draw mark bundles and conjunctions for target membership on legal source masks."""
    name = f"{domain['source'].get('name', 'finite lattice')} → {codomain['source'].get('name', 'finite lattice')}"
    page = _Page()
    page.paragraph(name, 24, True, NAVY)
    page.paragraph("Transport between selection languages", 16)
    if reading is not None:
        page.section("Reading carried across the map")
        for key, model, prefix in (("domain", domain, "g"), ("codomain", codomain, "h")):
            index = reading[key]["element"]
            label = model["source"]["labels"][index]
            code = reading[key]["mask"]
            page.paragraph(f"{key.title()} element {index} ({label}): " + _mask_text(code, prefix))
    page.section("Forward transport")
    page.paragraph("Take the union of the indicated bundles for selected source marks, then close "
                   "that union using the target rules.")
    columns = map_data["columns"]
    source_names, target_names = domain['source']['labels'], codomain['source']['labels']
    page.trim(min(len(columns), LIMIT), len(columns), "source marks")
    if not columns:
        page.paragraph("The source has zero marks. Its selection maps to the empty target selection.")
    for i, mask in enumerate(columns[:LIMIT]):
        source_id = domain["basis"][i]
        page.paragraph(f"g{i} at x{source_id} ({source_names[source_id]})   →   "
                       + _mask_text(mask, "h"), 15, True, NAVY)
    page.section("Target membership from a legal source selection")
    page.paragraph("For each target mark, choose any one listed test. That mark is selected exactly "
                   "when every source mark in the chosen set is selected.")
    page.paragraph("Each listed set is inclusion-minimal. A star marks a test using the fewest source marks.")
    tests = map_data["tests"]
    page.trim(min(len(tests), LIMIT), len(tests), "target marks")
    if not tests:
        page.paragraph("The target has zero marks.")
    for test in tests[:LIMIT]:
        j = test["target"]
        target_id = codomain["basis"][j]
        threshold = test["threshold"]
        page.paragraph(f"h{j} at y{target_id} ({target_names[target_id]})   ·   "
                       f"source threshold x{threshold} ({source_names[threshold]})", 16, True, NAVY)
        minimal, minimum = test["minimal"], set(test["minimum"])
        page.trim(min(len(minimal), LIMIT), len(minimal), "alternative tests for this mark")
        for mask in minimal[:LIMIT]:
            star = "★ " if mask in minimum else ""
            page.paragraph(star + _mask_text(mask, "g"), 15, color=TEAL, x=52)
    return page.finish(name)
