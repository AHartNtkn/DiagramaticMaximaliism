"""Typed rooted rule graphs with policy discovery from native equations.

Flat refs 0..len(inputs)-1 name ordered input anchors; subsequent refs identify
operation vertices. Ordered tuples supply argument and return port positions.
Only _discover consults the source equational checker.
"""
from collections import deque
from dataclasses import dataclass
from itertools import permutations, product
import json


@dataclass(frozen=True)
class Diagram:
    policy: str
    inputs: tuple
    operations: tuple
    outputs: tuple


def _route_program(side, domains, routing):
    old_count = len(routing)
    def route(ref):
        return routing[ref] if ref < old_count else len(domains) + ref - old_count
    return {"inputs": domains,
            "bindings": [[op, [route(ref) for ref in args]] for op, args in side["bindings"]],
            "outputs": [route(ref) for ref in side["outputs"]]}


def _discover(signature, equations):
    from native_oracle import check, native_key
    check(signature, {"inputs": [], "bindings": [], "outputs": []})
    typed = []
    for eq in equations:
        left, right = eq["left"], eq["right"]
        target = check(signature, left)
        if check(signature, right) != target or tuple(left["inputs"]) != tuple(right["inputs"]):
            raise ValueError("Equation must be parallel")
        typed.append((left, right, target))
    certificates = {}
    for op, (domains, result) in signature.items():
        k = len(domains)
        binding = [op, list(range(k))]
        one = {"inputs": domains, "bindings": [binding], "outputs": [k,k]}
        two = {"inputs": domains, "bindings": [binding,binding], "outputs": [k,k+1]}
        keys = (native_key(signature, one), native_key(signature, two))
        for index, (left, right, types) in enumerate(typed):
            choices = [tuple(j for j, t in enumerate(domains) if t == source_type)
                       for source_type in left["inputs"]]
            result_slots = [i for i, t in enumerate(types) if t == result]
            if len(result_slots) < 2:
                continue
            for routing in product(*choices):
                routed = [_route_program(side, domains, routing) for side in (left, right)]
                for slots in permutations(result_slots, 2):
                    projected = tuple(native_key(signature, dict(side, outputs=[side["outputs"][i] for i in slots]))
                                      for side in routed)
                    if projected == keys or projected == keys[::-1]:
                        certificates[op] = {"equation": index, "slots": slots,
                                            "input_routing": routing,
                                            "one_side": "left" if projected == keys else "right"}
                        break
                if op in certificates:
                    break
            if op in certificates:
                break
    for i, (l, r, _) in enumerate(typed):
        if native_key(signature, l, certificates) != native_key(signature, r, certificates):
            raise ValueError(f"Equation {i} exceeds the independently witnessed merge profile")
    return certificates


def _sequence(x, role):
    if not isinstance(x, (tuple, list)):
        raise ValueError(f"{role} must be a finite sequence")
    return x


def _refs(xs, bound):
    xs = tuple(_sequence(xs, "Port references"))
    if any(type(x) is not int or not 0 <= x < bound for x in xs):
        raise ValueError("Port reference out of range")
    return xs


def _inputs(types):
    types = tuple(_sequence(types, "Inputs"))
    if any(not isinstance(t, str) for t in types):
        raise ValueError("Input types must be strings")
    return types


def _root_order(d):
    k = len(d.inputs)
    seen, order = set(), []
    stack = list(reversed(d.outputs))
    while stack:
        u = stack.pop()
        if u >= k and u not in seen:
            seen.add(u)
            order.append(u)
            stack.extend(reversed(d.operations[u-k][1]))
    return order


def _canonical(d):
    """Identify operations by first visit in ordered return/premise traversal."""
    k = len(d.inputs)
    order = _root_order(d)
    names = {u:i+k for i,u in enumerate(order)}
    def rename(u):
        return u if u < k else names[u]
    ops = tuple((d.operations[u-k][0],tuple(rename(v) for v in d.operations[u-k][1]))
                for u in order)
    return Diagram(d.policy, d.inputs, ops, tuple(map(rename,d.outputs)))


def _topology(d):
    k = len(d.inputs)
    pending = []
    uses = [[] for _ in d.operations]
    for i, (_, args) in enumerate(d.operations):
        pending.append(sum(v >= k for v in args))
        for v in args:
            if v >= k:
                uses[v-k].append(i)
    ready = deque(i for i, count in enumerate(pending) if count == 0)
    order = []
    while ready:
        i = ready.popleft()
        order.append(k+i)
        for j in uses[i]:
            pending[j] -= 1
            if pending[j] == 0:
                ready.append(j)
    if len(order) != len(d.operations):
        raise ValueError("Cyclic proof graph")
    return order


class Compiler:
    def __init__(self, spec):
        signature = spec["signature"]
        self.certificates = _discover(signature, spec["equations"])
        self.signature = {f:(tuple(args),result) for f,(args,result) in signature.items()}
        self.mergeable = frozenset(self.certificates)
        self.policy = json.dumps(spec, sort_keys=True, separators=(",", ":"))

    def _decl(self, op):
        if not isinstance(op,str) or op not in self.signature:
            raise ValueError("Unknown operation symbol")
        return self.signature[op]

    def _inspect(self, d):
        if not isinstance(d,Diagram) or d.policy != self.policy:
            raise ValueError("Wrong geometry policy")
        types = list(_inputs(d.inputs))
        k = len(types)
        ops = _sequence(d.operations, "Operations")
        for binding in ops:
            if len(_sequence(binding,"Operation")) != 2:
                raise ValueError("Operation needs a symbol and its premise references")
            types.append(self._decl(binding[0])[1])
        interned = set()
        for f,args in ops:
            args = _refs(args,len(types))
            if tuple(types[v] for v in args) != self.signature[f][0]:
                raise ValueError("Wrong premise types or count")
            if f in self.mergeable:
                if (f,args) in interned:
                    raise ValueError("Duplicate mergeable applications")
                interned.add((f,args))
        outs = _refs(d.outputs,len(types))
        topo = _topology(d)
        if len(_root_order(d)) != len(ops):
            raise ValueError("Unreachable operation")
        return topo, tuple(types[r] for r in outs)

    def verify(self, diagram):
        self._inspect(diagram)

    def output_types(self, diagram):
        return self._inspect(diagram)[1]

    def key(self, diagram):
        self.verify(diagram)
        canonical = _canonical(diagram)
        return canonical.policy, tuple(canonical.inputs), canonical.operations, canonical.outputs

    def _normalize(self, d, topo):
        """Root prune, then intern selected rules at equal ordered references."""
        k = len(d.inputs)
        live = set(_root_order(d))
        refs, interned, ops = {}, {}, []
        def rename(r):
            return r if r < k else refs[r]
        for v in topo:
            if v not in live:
                continue
            f, args = d.operations[v-k]
            binding = (f, tuple(map(rename,args)))
            if f in self.mergeable and binding in interned:
                refs[v] = interned[binding]
            else:
                refs[v] = k + len(ops)
                ops.append(binding)
                if f in self.mergeable:
                    interned[binding] = refs[v]
        return _canonical(Diagram(self.policy, d.inputs, tuple(ops), tuple(map(rename,d.outputs))))

    def depict(self, program):
        inputs = _inputs(program["inputs"])
        types, ops = list(inputs), []
        for binding in _sequence(program["bindings"], "Bindings"):
            if len(_sequence(binding,"Binding")) != 2:
                raise ValueError("A let must declare a symbol and premise references")
            f, args = binding
            expected, result = self._decl(f)
            args = _refs(args,len(types))
            if tuple(types[r] for r in args) != expected:
                raise ValueError("Incorrect let argument types or arity")
            ops.append((f,args))
            types.append(result)
        d = Diagram(self.policy,inputs,tuple(ops),_refs(program["outputs"],len(types)))
        return self._normalize(d,range(len(inputs),len(types)))

    def compose(self, left, right):
        left_order, types = self._inspect(left)
        right_order, _ = self._inspect(right)
        if types != tuple(right.inputs):
            raise ValueError("Mismatched cut boundary")
        k = len(right.inputs)
        offset = len(left.inputs)+len(left.operations)-k
        def plug(v):
            return left.outputs[v] if v < k else v+offset
        combined = tuple(left.operations) + tuple((f,tuple(map(plug,args))) for f,args in right.operations)
        d = Diagram(self.policy,tuple(left.inputs),combined,tuple(map(plug,right.outputs)))
        return self._normalize(d,left_order + [plug(v) for v in right_order])

    def decode(self, diagram):
        order, _ = self._inspect(diagram)
        k = len(diagram.inputs)
        refs = {v:i+k for i,v in enumerate(order)}
        def read(v):
            return v if v < k else refs[v]
        bindings = [[diagram.operations[v-k][0], list(map(read, diagram.operations[v-k][1]))]
                    for v in order]
        return {"inputs":list(diagram.inputs),"bindings":bindings,"outputs":list(map(read,diagram.outputs))}
