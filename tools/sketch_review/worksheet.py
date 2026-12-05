"""Make an offline design worksheet from an observed-stock token process."""
import argparse
from itertools import combinations_with_replacement
import json
from pathlib import Path


def witness(stock, request, types):
    """A successful sequence of distinct token indices, or no assignment."""
    def assign(index, used):
        if index == len(request):
            return []
        for i, token in enumerate(stock):
            if i not in used and request[index] in types[token]:
                remaining = assign(index + 1, used | {i})
                if remaining is not None:
                    return [i] + remaining
        return None

    return assign(0, set())


def worksheet(model, limit):
    products = model['products']
    types = model['token_types']
    setups = model['setups']
    if (not isinstance(products, list) or not products
            or not all(isinstance(v, str) and v for v in products)
            or len(set(products)) != len(products)):
        raise ValueError('Supply distinct nonempty product names.')
    if not isinstance(types, dict) or any(not isinstance(v, list) or not set(v) <= set(products) for v in types.values()):
        raise ValueError('Each token type must list allowed native products.')
    if not isinstance(setups, dict) or not setups or any(not outcomes or not isinstance(outcomes, list)
            or any(not isinstance(s, list) or any(t not in types for t in s) for s in outcomes)
            for outcomes in setups.values()):
        raise ValueError('Each setup needs at least one stock outcome made of named tokens.')
    if limit < 1:
        raise ValueError('Use a positive maximum request size.')
    requests = [req for size in range(1, limit + 1)
                for req in combinations_with_replacement(products, size)]
    cards = []
    for setup, stocks in setups.items():
        for j, req in enumerate(requests):
            outcomes = [{'stock': stock, 'witness': witness(stock, req, types)} for stock in stocks]
            costs = [row['witness'] is not None for row in outcomes]
            cards.append({'setup': setup, 'request': j, 'outcomes': outcomes, 'contrast': any(costs) and not all(costs)})
    # Put the shortest native disagreement first. Stable order retains native names on ties.
    cards.sort(key=lambda c: (not c['contrast'], len(requests[c['request']]),
                              len(c['outcomes']), sum(len(o['stock']) for o in c['outcomes'])))
    return dict(setups=list(setups), requests=requests, cards=cards)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--max-items', type=int, default=1, help='Maximum number of products in one reviewed run')
    args = parser.parse_args()
    try:
        if args.model.resolve() == args.output.resolve():
            raise ValueError('Use a separate output path for the worksheet.')
        data = worksheet(json.loads(args.model.read_text(encoding='utf8')), args.max_items)
        template = Path(__file__).with_name('worksheet.html.in').read_text(encoding='utf8')
        payload = json.dumps(data, ensure_ascii=True).replace('<', '\\u003c')
        args.output.write_text(template.replace('/*MODEL*/', payload), encoding='utf8')
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
