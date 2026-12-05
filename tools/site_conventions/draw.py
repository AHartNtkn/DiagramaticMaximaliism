"""Draw an operation on native operands in a derived, verified binary-site layout."""
import argparse
from pathlib import Path
import unicodedata
import xml.etree.ElementTree as ET

from site_functions import TRUTH_NAMES, native, run_nand
from synthesize import load_json, synthesize
from verify import verify_certificate


def display_label(name):
    # Keep control characters visible and distinguish them from literal backslashes.
    return ''.join(
        f'\\u{ord(c):04x}' if unicodedata.category(c) in ('Cc', 'Cs') or c in '\ufffe\uffff'
        else '\\\\' if c == '\\' else c
        for c in name
    )


def figure(source, certificate, operation, left, right, layout_id, use):
    verify_certificate(source, certificate, use)
    elements = source['elements']
    if operation not in certificate['use']:
        raise ValueError(f'Operation {operation!r} is outside the promised operations')
    if left not in elements or right not in elements:
        raise ValueError(f'Choose native operands from {elements!r}')
    layouts = {layout['id']: (family, layout) for family in certificate['families']
               for layout in family['layouts']}
    if not layouts:
        raise ValueError('No faithful uniform binary-site layout for these promised operations')
    if layout_id is None:
        layout_id = next(iter(layouts))
    if layout_id not in layouts:
        raise ValueError(f'Choose a certified layout from {list(layouts)!r}')
    family, layout = layouts[layout_id]
    signature = next(row for row in certificate['signatures'] if row['id'] == family['signature'])
    rule = signature['operations'][operation]
    codes = layout['source_masks']
    a, b = elements.index(left), elements.index(right)
    width = family['width']
    output, _ = run_nand(rule['nand_program'], codes[a], codes[b], width)
    answer = codes.index(output)
    if answer != native(source, operation, a, b):
        raise ValueError('Board readback disagrees with the native operation')

    labels = [display_label(name) for name in elements]
    title = f'{display_label(operation)}({labels[a]}, {labels[b]})'
    truth = rule['truth_table']
    rule_text = f'At each site apply {TRUTH_NAMES[truth]} to the two marks.'
    truth_rows = '  ·  '.join(f'{i >> 1}{i & 1} → {truth >> i & 1}' for i in range(4))
    cell_x = max(190, 102 + max(16 * len(name) for name in labels))
    canvas_width = max(560, 48 + len(title) * 20, cell_x + max(1, width) * 44 + 28)
    canvas_height = 350 + 37 * len(elements)
    svg = ET.Element('svg', {
        'xmlns': 'http://www.w3.org/2000/svg', 'viewBox': f'0 0 {canvas_width} {canvas_height}',
        'width': str(canvas_width), 'height': str(canvas_height),
        'role': 'img', 'aria-labelledby': 'subject-title subject-description',
        'font-family': 'Arial, sans-serif',
    })
    ET.SubElement(svg, 'title', id='subject-title').text = title
    description = f'{rule_text} Reading the resulting board gives {labels[answer]}.'
    ET.SubElement(svg, 'desc', id='subject-description').text = description
    ET.SubElement(svg, 'rect', width='100%', height='100%', fill='#ffffff')

    def text(parent, x, y, value, size=15, bold=False):
        node = ET.SubElement(parent, 'text', x=str(x), y=str(y), fill='#172c38',
                             attrib={'font-size': str(size), 'font-weight': 'bold' if bold else 'normal'})
        node.text = value

    def board(parent, y, role, index):
        row = ET.SubElement(parent, 'g', {'data-role': role, 'data-index': str(index)})
        text(row, 24, y + 5, role.capitalize() if role != 'key' else '', 14)
        text(row, 85 if role != 'key' else 24, y + 5, labels[index], 16, role == 'result')
        for site in range(width):
            marked = (codes[index] >> site) & 1
            ET.SubElement(row, 'rect', {
                'x': str(cell_x + 44 * site), 'y': str(y - 13), 'width': '26', 'height': '26',
                'rx': '2', 'data-site': str(site + 1), 'data-mark': str(marked),
                'fill': '#184f60' if marked else '#ffffff', 'stroke': '#466773', 'stroke-width': '1.5',
            })
        if not width:
            text(row, cell_x, y + 5, 'Empty board')

    text(svg, 24, 36, title, 24, True)
    text(svg, 24, 66, rule_text, 16)
    text(svg, 24, 92, f'{truth_rows}     (filled = 1, blank = 0)', 15)
    for site in range(width):
        text(svg, cell_x + site * 44 + 5, 125, str(site + 1), 13)
    board(svg, 151, 'left', a)
    board(svg, 187, 'right', b)
    ET.SubElement(svg, 'path', d=f'M24 210 H{canvas_width - 24}', stroke='#b4c6ca')
    board(svg, 237, 'result', answer)
    text(svg, 24, 291, 'Read the result by matching its whole row', 17, True)
    text(svg, 24, 315, f'Layout {layout_id}. Each column is one derived native predicate.', 14)
    for index in range(len(elements)):
        board(svg, 346 + 37 * index, 'key', index)
    return ET.ElementTree(svg), elements[answer]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('operation')
    parser.add_argument('left')
    parser.add_argument('right')
    parser.add_argument('output', type=Path)
    parser.add_argument('--layout', help='Certified layout ID, e.g. f1/l0. Default is the first emitted.')
    parser.add_argument('--use', help='Comma-separated promised operations. Default is all native operations.')
    parser.add_argument('--certificate', type=Path, help='Read an existing certificate in place of synthesis.')
    args = parser.parse_args()
    try:
        source = load_json(args.source)
        inputs = [args.source] + ([args.certificate] if args.certificate else [])
        if any(path.resolve() == args.output.resolve() for path in inputs):
            raise ValueError('Choose an output path distinct from the native source and certificate')
        certificate = load_json(args.certificate) if args.certificate else synthesize(source, args.use)
        picture, result = figure(source, certificate, args.operation, args.left, args.right,
                                 args.layout, args.use)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        picture.write(args.output, encoding='utf-8', xml_declaration=True)
        print(f'{display_label(result)}  ({args.output})')
    except (OSError, ValueError) as error:
        parser.exit(2, f'draw: {error}\n')


if __name__ == '__main__':
    main()
