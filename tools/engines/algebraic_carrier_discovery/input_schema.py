"""Exact source validation for the compiler. The checker has a separate validator."""
from itertools import product
import json


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    def reject(value):
        raise ValueError('only integer JSON numbers are permitted: '+value)
    with open(path, encoding='utf-8') as stream:
        return json.load(stream, parse_float=reject, parse_constant=reject)


def validate(spec):
    require(type(spec) is dict and set(spec) == {'schema', 'elements', 'operations', 'relations', 'equations'},
            'source fields must match q105.spec/1')
    require(spec['schema'] == 'q105.spec/1', 'unsupported source schema')
    elements = spec['elements']
    require(type(elements) is list and 2 <= len(elements) <= 64, 'source size must be 2 through 64')
    require(all(type(x) is str and x for x in elements), 'element labels must be nonempty strings')
    require(len(set(elements)) == len(elements), 'element labels must be distinct')
    n = len(elements)
    symbols = set()
    for key, low, high in [('operations', 0, 2), ('relations', 1, 3)]:
        require(type(spec[key]) is list, key+' must be a list')
        for record in spec[key]:
            require(type(record) is dict and set(record) == {'symbol', 'arity', 'table'}, 'invalid table record')
            symbol, arity, table = record['symbol'], record['arity'], record['table']
            require(type(symbol) is str and symbol and symbol not in symbols, 'symbols must be distinct nonempty strings')
            symbols.add(symbol)
            require(type(arity) is int and low <= arity <= high, 'invalid table arity')
            require(type(table) is list and len(table) == n**arity, 'table has wrong length')
            bound = 2 if key == 'relations' else n
            require(all(type(x) is int and 0 <= x < bound for x in table), 'invalid table value')
    require(type(spec['equations']) is list, 'equations must be a list')
    operations = {x['symbol']: x for x in spec['operations']}
    for equation_index, law in enumerate(spec['equations']):
        require(type(law) is dict and set(law) == {'variables', 'left', 'right'}, 'invalid equation record')
        variables = law['variables']
        require(type(variables) is int and 1 <= variables <= 4, 'equation variable count must be 1 through 4')
        instructions = []
        memo = {}
        node_count = [0]
        def compile_term(term, depth=0):
            node_count[0] += 1
            require(node_count[0] <= 256, 'equation has more than 256 term nodes')
            require(depth <= 16 and type(term) is list and len(term) >= 2, 'invalid or excessively deep term')
            if term[0] == 'v':
                require(len(term) == 2 and type(term[1]) is int and 0 <= term[1] < variables, 'invalid variable term')
                key = ('v', term[1])
                item = ('v', term[1])
            else:
                require(term[0] == 'op' and type(term[1]) is str and term[1] in operations, 'unknown operation in term')
                operation = operations[term[1]]
                require(len(term) == operation['arity']+2, 'term has wrong operation arity')
                children = tuple(compile_term(t, depth+1) for t in term[2:])
                key = ('o', term[1], children)
                item = ('o', operation['table'], children)
            if key not in memo:
                memo[key] = len(instructions)
                instructions.append(item)
            return memo[key]
        left, right = compile_term(law['left']), compile_term(law['right'])
        if left == right:
            continue
        for assignment in product(range(n), repeat=variables):
            values = []
            for instruction in instructions:
                if instruction[0] == 'v':
                    value = assignment[instruction[1]]
                else:
                    address = 0
                    for child in instruction[2]:
                        address = address*n + values[child]
                    value = instruction[1][address]
                values.append(value)
            require(values[left] == values[right],
                    'false source equation '+str(equation_index)+' at '+str(assignment))
    return n
