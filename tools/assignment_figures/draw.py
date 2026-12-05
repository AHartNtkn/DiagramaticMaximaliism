"""Derive a counting diagram for an injective assignment problem."""
import argparse
from html import escape
import json
from pathlib import Path

def validate_native(source):
    if not isinstance(source, dict) or set(source) != {"rows", "columns", "allowed", "law"}:
        raise ValueError("Supply rows, columns, allowed and law")
    for key in ("rows", "columns"):
        ids = source[key]
        if not isinstance(ids, list) or not 1 <= len(ids) <= 10:
            raise ValueError("Each side must have between one and ten identifiers")
        if any(not isinstance(v, str) or not v for v in ids) or len(set(ids)) != len(ids):
            raise ValueError("Identifiers on each side must be distinct nonempty strings")
    n, m = len(source["rows"]), len(source["columns"])
    a = source["allowed"]
    if not isinstance(a, list) or len(a) != n:
        raise ValueError("Wrong number of matrix rows")
    if any(not isinstance(row, list) or len(row) != m for row in a):
        raise ValueError("Wrong number of matrix columns")
    if any(type(x) is not int or x not in (0, 1) for row in a for x in row):
        raise ValueError("The incidence table must consist of integer zeroes and ones")
    if source["law"] != {"per_row": 1, "column_capacity": 1}:
        raise ValueError("The frozen counting grammar requires injective total choices")


def indices(mask, n):
    return [i for i in range(n) if mask & (1 << i)]


def neighborhood_table(source):
    masks = [sum(1 << j for j, entry in enumerate(row) if entry)
             for row in source["allowed"]]
    neighbors = [0] * (1 << len(masks))
    for rows in range(1, len(neighbors)):
        first = rows & -rows
        neighbors[rows] = neighbors[rows ^ first] | masks[first.bit_length() - 1]
    return neighbors


def ruled_out_pairs(source, rows, columns):
    """Outside rows cannot use columns exhausted by the selected rows."""
    return {(i, j) for i, row in enumerate(source["allowed"])
            if not rows & (1 << i)
            for j, allowed in enumerate(row) if allowed and columns & (1 << j)}


def layout_for(source, chain, neighbors):
    n, m = len(source["rows"]), len(source["columns"])
    r_all, c_all = (1 << n)-1, (1 << m)-1
    row_bands, column_bands = [], []
    prev_r = prev_c = 0
    for s in chain:
        t = neighbors[s]
        row_bands.append(indices(s ^ prev_r, n))
        column_bands.append(indices(t ^ prev_c, m))
        prev_r, prev_c = s, t
    row_bands.append(indices(r_all ^ prev_r, n))
    column_bands.append(indices(c_all ^ prev_c, m))
    return {"row_bands": row_bands, "column_bands": column_bands,
            "row_order": sum(row_bands, []), "column_order": sum(column_bands, [])}


def discover(source, budget=3):
    validate_native(source)
    if type(budget) is not int or not 0 <= budget <= 3:
        raise ValueError("The drawing permits zero to three paired boundaries")
    no_offer = {"kind": "none", "offers": [], "best_benefit": 0,
                "reason": "No counting consequence fits this drawing budget."}
    if not budget:
        return no_offer
    neighbors = neighborhood_table(source)
    candidates = range(1, len(neighbors))
    shortages = [rows for rows in candidates if rows.bit_count() > neighbors[rows].bit_count()]
    if shortages:
        def rank(rows):
            return rows.bit_count() - neighbors[rows].bit_count(), -rows.bit_count()
        best = max(map(rank, shortages))
        offers = [{"layout": layout_for(source, [rows], neighbors)} for rows in shortages
                  if rank(rows) == best]
        return {"kind": "shortage", "offers": offers, "best_benefit": best[0]}

    tight = [rows for rows in candidates if rows.bit_count() == neighbors[rows].bit_count()]
    cuts = {rows: ruled_out_pairs(source, rows, neighbors[rows]) for rows in tight}
    # Empty cuts cannot improve coverage. Removing one leaves the other cuts nested.
    useful = sorted(rows for rows in tight if cuts[rows])
    winners = {}
    best_rank = (0, 0)

    def extend(chain, covered, candidates):
        nonlocal best_rank
        for index, rows in enumerate(candidates):
            next_chain = chain + (rows,)
            next_covered = covered | cuts[rows]
            rank = len(next_covered), -len(next_chain)
            if rank > best_rank:
                best_rank = rank
                winners.clear()
            if rank == best_rank:
                winners.setdefault(next_covered, next_chain)
            if len(next_chain) < budget:
                supersets = [other for other in candidates[index + 1:] if other & rows == rows]
                extend(next_chain, next_covered, supersets)

    extend((), frozenset(), useful)
    if not winners:
        return no_offer
    offers = [{"layout": layout_for(source, chain, neighbors)} for chain in winners.values()]
    return {"kind": "exclusion", "offers": offers, "best_benefit": best_rank[0]}


def svg(source, offer):
    rows, cols = source["rows"], source["columns"]
    n, m = len(rows), len(cols)
    CELL = max(56, 10 * max(map(len, cols)) + 10)
    LEFT = max(126, 10 * max(map(len, rows)) + 20)
    TOP = 130
    layout = offer["layout"]
    ro, co = layout["row_order"], layout["column_order"]
    row_pos, col_pos = {r:i for i,r in enumerate(ro)}, {c:j for j,c in enumerate(co)}
    width, height = max(575, LEFT + CELL*m + 90), TOP + CELL*n + 86
    a = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
         '<rect width="100%" height="100%" fill="#ffffff"/>',
         '<style>text{font-family:DejaVu Sans,Arial,sans-serif;fill:#172332}.native-dot{fill:#172332}.grid{stroke:#d6dde4;stroke-width:1}.cut{stroke:#006d77;stroke-width:3.5}.rowlabel,.collabel{font-size:13px}</style>',
         '<text x="24" y="34" font-size="21" font-weight="bold">One choice per row, each column used at most once</text>',
         '<text x="24" y="61" font-size="13">Count the rows and columns before each pair of heavy lines.</text>']
    # Neutral diagonal-band shading guides alignment but does not mark exclusions.
    row_offset = col_offset = 0
    for rs, cs in zip(layout["row_bands"], layout["column_bands"]):
        a.append(f'<rect class="band" x="{LEFT+CELL*col_offset}" y="{TOP+CELL*row_offset}" width="{CELL*len(cs)}" height="{CELL*len(rs)}" fill="#f1f5f7"/>')
        row_offset += len(rs)
        col_offset += len(cs)
    for i in range(n+1):
        y=TOP+i*CELL
        a.append(f'<line class="grid" x1="{LEFT}" y1="{y}" x2="{LEFT+m*CELL}" y2="{y}"/>')
    for j in range(m+1):
        x=LEFT+j*CELL
        a.append(f'<line class="grid" x1="{x}" y1="{TOP}" x2="{x}" y2="{TOP+n*CELL}"/>')
    for p,i in enumerate(ro):
        a.append(f'<text class="rowlabel" x="{LEFT-12}" y="{TOP+CELL*(p+0.5)+4}" text-anchor="end">{escape(rows[i])}</text>')
    for p,j in enumerate(co):
        a.append(f'<text class="collabel" x="{LEFT+CELL*(p+0.5)}" y="{TOP-16}" text-anchor="middle">{escape(cols[j])}</text>')
    for i in range(n):
        for j in range(m):
            if source["allowed"][i][j]:
                x,y=LEFT+CELL*(col_pos[j]+0.5),TOP+CELL*(row_pos[i]+0.5)
                a.append(f'<circle class="native-dot" cx="{x}" cy="{y}" r="5.8"/>')
    rcount=ccount=0
    for rs,cs in list(zip(layout["row_bands"],layout["column_bands"]))[:-1]:
        rcount+=len(rs); ccount+=len(cs)
        x,y=LEFT+ccount*CELL,TOP+rcount*CELL
        a.append(f'<line class="cut vertical" x1="{x}" y1="{TOP}" x2="{x}" y2="{TOP+n*CELL}"/>')
        a.append(f'<line class="cut horizontal" x1="{LEFT}" y1="{y}" x2="{LEFT+m*CELL}" y2="{y}"/>')
    a.append(f'<text x="24" y="{height-39}" font-size="13">Dot = permitted pair. Empty cell = forbidden pair. Heavy lines = selected prefixes.</text>')
    a.append(f'<text x="24" y="{height-17}" font-size="12">No pair is omitted. Position orders the native rows and columns.</text>')
    a.append('</svg>')
    return '\n'.join(a)+'\n'



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('native', type=Path)
    parser.add_argument('figure', type=Path)
    parser.add_argument('--budget', type=int, default=3, choices=range(4))
    parser.add_argument('--offer', type=int, default=1, help='One-based choice among tied conclusions')
    args = parser.parse_args()
    try:
        if args.native.resolve() == args.figure.resolve():
            raise ValueError('Choose an output distinct from the input.')
        source = json.loads(args.native.read_text(encoding='utf-8'))
        result = discover(source, args.budget)
        offers = result['offers']
        if not offers:
            if args.offer != 1:
                raise ValueError('There are no derived boundaries to choose from.')
            layout = layout_for(source, [], {})
            picture = svg(source, {'layout': layout})
            print(result['reason'])
        else:
            if not 1 <= args.offer <= len(offers):
                raise ValueError(f'Choose an offer between 1 and {len(offers)}')
            picture = svg(source, offers[args.offer - 1])
            print(f"{result['kind']}, offer {args.offer} of {len(offers)}")
        args.figure.write_text(picture, encoding='utf-8')
    except (OSError, ValueError) as exc:
        parser.exit(1, f'{exc}\n')

if __name__ == '__main__':
    main()
