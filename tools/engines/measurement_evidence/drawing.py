"""Draw one page at the nominal physical sites."""
from html import escape


def svg_page(public, sites, page, path):
    """Only fixed public labels/grid and source-dependent dots enter the image."""
    width = public["device"]["width"]
    lanes = public["device"]["lanes"]
    start = page * lanes
    count = max(0, min(lanes, len(sites) - start))
    left, unit, row_height, top = 190, 24, 34, 95
    out_width = left + max(1, width) * unit + 38
    out_height = top + max(1, count) * row_height + 25
    chunks = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{out_width}" height="{out_height}" viewBox="0 0 {out_width} {out_height}">',
              '<rect width="100%" height="100%" fill="#fbfcfe"/>',
              '<g font-family="DejaVu Sans, sans-serif" fill="#172b43">',
              '<text x="18" y="28" font-size="18" font-weight="600">Measurement ranks</text>',
              f'<text x="18" y="51" font-size="12">n={public["n"]} · shifts={escape(", ".join(public["shifts"]))} · W={width} · e={public["device"]["error"]} · page={page}</text>']
    for site in range(width + 1):
        x = left + unit * site
        chunks.append(f'<line x1="{x}" y1="{top - 16}" x2="{x}" y2="{top + count * row_height}" stroke="#e2e8f1"/>')
        chunks.append(f'<text x="{x}" y="{top - 24}" text-anchor="middle" font-size="10">{site}</text>')
    for offset in range(count):
        slot = start + offset
        term_id, digit = divmod(slot, public["digits"])
        term = public["terms"][term_id]
        shift = term["shift"]
        name = f'x{term["i"]}' + (f' + ({shift})' if shift != "0" else "")
        y = top + offset * row_height
        label = f'{slot} {name} · digit {digit + 1}/{public["digits"]}'
        chunks.append(f'<text x="12" y="{y + 4}" font-size="11">{escape(label)}</text>')
        chunks.append(f'<line x1="{left}" y1="{y}" x2="{left + unit * width}" y2="{y}" stroke="#bac8da"/>')
        chunks.append(f'<circle cx="{left + unit * sites[slot]}" cy="{y}" r="5" fill="#145bc4"/>')
    if not count:
        chunks.append(f'<text x="18" y="{top}" font-size="12">No marks required by this public schema.</text>')
    chunks.append('</g></svg>')
    path.write_text("\n".join(chunks) + "\n", encoding="utf-8")
