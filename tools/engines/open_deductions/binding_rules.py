"""Interpreted declaration routes for substitution in simple Boolean and function types."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping


class Rejected(ValueError):
    """A proposed native typing/substitution judgment is not licensed."""


class ValidationFailure(RuntimeError):
    pass


@dataclass(frozen=True)
class BoolType:
    pass


@dataclass(frozen=True)
class Arrow:
    argument: Type
    result: Type


Type = BoolType | Arrow
BOOL = BoolType()


@dataclass(frozen=True)
class Declaration:
    key: str
    label: str
    type: Type


@dataclass(frozen=True)
class Var:
    declaration: str


@dataclass(frozen=True)
class Literal:
    value: bool


@dataclass(frozen=True)
class Lam:
    declaration: Declaration
    body: Term


@dataclass(frozen=True)
class App:
    function: Term
    argument: Term


@dataclass(frozen=True)
class If:
    condition: Term
    then_term: Term
    else_term: Term


@dataclass(frozen=True)
class Hole:
    key: str
    result: Type
    offers: tuple[str, ...] = ()


Term = Var | Literal | Lam | App | If | Hole


@dataclass(frozen=True)
class OfferedDeclaration:
    declaration: Declaration
    role: str  # external, parameter, or bound


@dataclass(frozen=True)
class HoleContract:
    key: str
    expected: Type
    offers: tuple[OfferedDeclaration, ...]
    external_environment: tuple[Declaration, ...]


@dataclass(frozen=True)
class Contract:
    result: Type
    externals: tuple[Declaration, ...]
    parameters: tuple[Declaration, ...]
    holes: tuple[HoleContract, ...] = ()


@dataclass(frozen=True)
class Prepared:
    term: Term  # Native readback payload, not a typing derivation.
    contract: Contract
    ambient_externals: tuple[Declaration, ...]
    ambient_parameters: tuple[Declaration, ...]


def type_text(t: Type) -> str:
    if isinstance(t, BoolType):
        return "Bool"
    return f"({type_text(t.argument)} -> {type_text(t.result)})"


def type_data(t: Type):
    if isinstance(t, BoolType):
        return "Bool"
    return ("arrow", type_data(t.argument), type_data(t.result))


def declarations(ds: Iterable[Declaration]) -> dict[str, Declaration]:
    result: dict[str, Declaration] = {}
    for d in ds:
        if d.key in result:
            raise Rejected(f"Duplicate declaration identity: {d.key}")
        result[d.key] = d
    return result


def ordered(ds: Mapping[str, Declaration]) -> tuple[Declaration, ...]:
    return tuple(ds[k] for k in sorted(ds))


def merge(*groups: Iterable[Declaration]) -> tuple[Declaration, ...]:
    result: dict[str, Declaration] = {}
    for group in groups:
        for d in group:
            if d.key in result and result[d.key].type != d.type:
                raise Rejected(f"Conflicting types for declaration {d.key}")
            result.setdefault(d.key, d)
    return ordered(result)


def separate_roles(externals: Iterable[Declaration],
                   parameters: Iterable[Declaration]) -> None:
    overlap = set(d.key for d in externals) & set(d.key for d in parameters)
    if overlap:
        raise Rejected("External/parameter identity collision: " + ", ".join(sorted(overlap)))


def prepare(term: Term, externals: Iterable[Declaration] = (),
            parameters: Iterable[Declaration] = ()) -> Prepared:
    """The only compiler: type-check once and infer boundary dependencies."""
    ext = declarations(externals)
    par = declarations(parameters)
    separate_roles(ext.values(), par.values())
    initial = dict(ext)
    initial.update(par)
    initial_roles = {k: "external" for k in ext}
    initial_roles.update({k: "parameter" for k in par})
    all_binders: set[str] = set()
    holes: dict[str, HoleContract] = {}

    def visit(t: Term, env: dict[str, Declaration], roles: dict[str, str]):
        if isinstance(t, Var):
            if t.declaration not in env:
                raise Rejected(f"Dangling reference: {t.declaration}")
            dependency = {t.declaration} if roles[t.declaration] != "bound" else set()
            return env[t.declaration].type, dependency
        if isinstance(t, Literal):
            if type(t.value) is not bool:
                raise Rejected("A Boolean literal must be True or False")
            return BOOL, set()
        if isinstance(t, Lam):
            d = t.declaration
            if d.key in initial or d.key in all_binders:
                raise Rejected(f"Bound declaration is not fresh: {d.key}")
            all_binders.add(d.key)
            env2, roles2 = dict(env), dict(roles)
            env2[d.key], roles2[d.key] = d, "bound"
            body_type, support = visit(t.body, env2, roles2)
            return Arrow(d.type, body_type), support
        if isinstance(t, App):
            function_type, sf = visit(t.function, env, roles)
            argument_type, sa = visit(t.argument, env, roles)
            if not isinstance(function_type, Arrow) or function_type.argument != argument_type:
                raise Rejected("Application type mismatch")
            return function_type.result, sf | sa
        if isinstance(t, If):
            condition_type, sc = visit(t.condition, env, roles)
            then_type, st = visit(t.then_term, env, roles)
            else_type, se = visit(t.else_term, env, roles)
            if condition_type != BOOL or then_type != else_type:
                raise Rejected("Conditional type mismatch")
            return then_type, sc | st | se
        if isinstance(t, Hole):
            if t.key in holes:
                raise Rejected(f"A hole identity must designate one syntax position: {t.key}")
            if len(set(t.offers)) != len(t.offers):
                raise Rejected(f"Repeated offer at hole {t.key}")
            offered = []
            for key in t.offers:
                if key not in env:
                    raise Rejected(f"Out-of-scope offered declaration: {key}")
                offered.append(OfferedDeclaration(env[key], roles[key]))
            holes[t.key] = HoleContract(t.key, t.result, tuple(offered), ordered(ext))
            # Offered declarations are potential future dependencies, not uses.
            return t.result, set()
        raise Rejected("Unknown term constructor")

    result_type, support = visit(term, initial, initial_roles)
    contract = Contract(result_type,
                        ordered({k: ext[k] for k in support if k in ext}),
                        ordered({k: par[k] for k in support if k in par}),
                        tuple(holes[k] for k in sorted(holes)))
    return Prepared(term, contract, ordered(ext), ordered(par))


def term_keys(t: Term) -> set[str]:
    if isinstance(t, Var):
        return {t.declaration}
    if isinstance(t, Literal):
        return set()
    if isinstance(t, Lam):
        return {t.declaration.key} | term_keys(t.body)
    if isinstance(t, App):
        return term_keys(t.function) | term_keys(t.argument)
    if isinstance(t, If):
        return term_keys(t.condition) | term_keys(t.then_term) | term_keys(t.else_term)
    return set(t.offers)


class Fresh:
    def __init__(self, forbidden: Iterable[str]):
        self.used = set(forbidden)
        self.next_index = 0

    def declaration(self, old: Declaration) -> Declaration:
        while True:
            key = f"$bound{self.next_index}"
            self.next_index += 1
            if key not in self.used:
                self.used.add(key)
                return Declaration(key, old.label, old.type)


def freshen(t: Term, supply: Fresh,
            renaming: Mapping[str, str] | None = None) -> Term:
    """Copy syntax, consistently freshening each local lambda declaration."""
    renaming = {} if renaming is None else dict(renaming)
    if isinstance(t, Var):
        return Var(renaming.get(t.declaration, t.declaration))
    if isinstance(t, Literal):
        return t
    if isinstance(t, Lam):
        d = supply.declaration(t.declaration)
        renaming[t.declaration.key] = d.key
        return Lam(d, freshen(t.body, supply, renaming))
    if isinstance(t, App):
        return App(freshen(t.function, supply, renaming),
                   freshen(t.argument, supply, renaming))
    if isinstance(t, If):
        return If(freshen(t.condition, supply, renaming),
                  freshen(t.then_term, supply, renaming),
                  freshen(t.else_term, supply, renaming))
    return Hole(t.key, t.result, tuple(renaming.get(k, k) for k in t.offers))


def replace_variables(t: Term, assignments: Mapping[str, Term], supply: Fresh,
                      bound: frozenset[str] = frozenset()) -> Term:
    """Simultaneous replacement: never recurse into an inserted argument."""
    if isinstance(t, Var):
        if t.declaration not in bound and t.declaration in assignments:
            return freshen(assignments[t.declaration], supply)
        return t
    if isinstance(t, Literal):
        return t
    if isinstance(t, Lam):
        return Lam(t.declaration,
                   replace_variables(t.body, assignments, supply, bound | {t.declaration.key}))
    if isinstance(t, App):
        return App(replace_variables(t.function, assignments, supply, bound),
                   replace_variables(t.argument, assignments, supply, bound))
    if isinstance(t, If):
        return If(replace_variables(t.condition, assignments, supply, bound),
                  replace_variables(t.then_term, assignments, supply, bound),
                  replace_variables(t.else_term, assignments, supply, bound))
    raise Rejected("Use hole filling for contextual expressions with unfilled holes")


def fill(context: Prepared, hole_key: str, fragment: Prepared,
         routes: Mapping[str, str] | None = None) -> Prepared:
    """Check exposed contracts, then instantiate one contextual hole.

    No compiler or term type-checker is called here.  A native payload is copied
    solely to provide an explicit readback.  Other context holes remain available.
    """
    routes = {} if routes is None else dict(routes)
    hc = next((h for h in context.contract.holes if h.key == hole_key), None)
    if hc is None:
        raise Rejected(f"Unknown hole: {hole_key}")
    if fragment.contract.holes:
        raise Rejected("Fill arguments must have no unfilled holes")
    if hc.expected != fragment.contract.result:
        raise Rejected("The hole and fragment have different result types")
    required = declarations(fragment.contract.parameters)
    external = declarations(fragment.contract.externals)
    offered = {o.declaration.key: o for o in hc.offers}
    for key in routes:
        if key in external:
            raise Rejected(f"External declaration {key} is rigid; it cannot be routed to a binder")
        if key not in required:
            raise Rejected(f"A route does not name a required formal parameter: {key}")
    if set(routes) != set(required):
        raise Rejected("Every used formal parameter needs an explicit route")
    for p, target in routes.items():
        if target not in offered:
            raise Rejected(f"Declaration {target} is not offered at this opening")
        if required[p].type != offered[target].declaration.type:
            raise Rejected(f"Type mismatch on route {p} -> {target}")
    ambient = declarations(hc.external_environment)
    for key, d in external.items():
        if key not in ambient or ambient[key].type != d.type:
            raise Rejected(f"External declaration {key} is absent from the target judgment")

    routed_ext = [offered[k].declaration for k in routes.values()
                  if offered[k].role == "external"]
    routed_par = [offered[k].declaration for k in routes.values()
                  if offered[k].role == "parameter"]
    # The receiver supplies the display name for an existing external identity.
    new_ext = merge(context.contract.externals, (ambient[key] for key in external), routed_ext)
    new_par = merge(context.contract.parameters, routed_par)
    separate_roles(new_ext, new_par)
    new_contract = Contract(context.contract.result, new_ext, new_par,
                            tuple(h for h in context.contract.holes if h.key != hole_key))
    forbidden = term_keys(context.term) | term_keys(fragment.term)
    forbidden |= set(d.key for d in context.ambient_externals + context.ambient_parameters)
    supply = Fresh(forbidden)
    insertion = replace_variables(freshen(fragment.term, supply),
                                  {p: Var(d) for p, d in routes.items()}, supply)

    def replace_hole(t: Term) -> Term:
        if isinstance(t, Hole):
            return insertion if t.key == hole_key else t
        if isinstance(t, Lam):
            return Lam(t.declaration, replace_hole(t.body))
        if isinstance(t, App):
            return App(replace_hole(t.function), replace_hole(t.argument))
        if isinstance(t, If):
            return If(replace_hole(t.condition), replace_hole(t.then_term), replace_hole(t.else_term))
        return t

    return Prepared(replace_hole(context.term), new_contract,
                    context.ambient_externals, context.ambient_parameters)


def substitute_parameters(source: Prepared, assignments: Mapping[str, Prepared]) -> Prepared:
    """Capture-avoiding simultaneous term substitution in used formal inputs."""
    if source.contract.holes:
        raise Rejected("Parameter substitution expects a completed expression")
    source_par = declarations(source.contract.parameters)
    source_ext = declarations(source.contract.externals)
    if set(assignments) & set(source_ext):
        raise Rejected("Ordinary insertion preserves external declaration identities")
    used = {p: assignments[p] for p in source_par if p in assignments}
    for p, value in used.items():
        if value.contract.holes:
            raise Rejected("A substitution argument still has unfilled holes")
        if source_par[p].type != value.contract.result:
            raise Rejected(f"Wrong argument type for formal parameter {p}")
    new_ext = merge(source.contract.externals, *(v.contract.externals for v in used.values()))
    new_par = merge((d for k, d in source_par.items() if k not in used),
                    *(v.contract.parameters for v in used.values()))
    separate_roles(new_ext, new_par)
    # The completed result uses its inferred minimal assumptions.  Retaining
    # unused source ambient declarations here could make a licensing decision
    # depend on assumptions that the source contract correctly omitted.
    ambient_ext = new_ext
    # Only remaining declared parameters are relevant.  An unused old assumption
    # need not survive as an obligation after substitution.
    ambient_par = new_par
    separate_roles(ambient_ext, ambient_par)
    forbidden = term_keys(source.term)
    for v in used.values():
        forbidden |= term_keys(v.term)
    forbidden |= set(d.key for d in ambient_ext + ambient_par)
    supply = Fresh(forbidden)
    native = replace_variables(freshen(source.term, supply),
                               {p: v.term for p, v in used.items()}, supply)
    return Prepared(native, Contract(source.contract.result, new_ext, new_par),
                    ambient_ext, ambient_par)


def normalized_composite(source: Prepared, sigma: Mapping[str, Prepared],
                         tau: Mapping[str, Prepared]) -> dict[str, Prepared]:
    result = {}
    for d in source.contract.parameters:
        if d.key in sigma:
            result[d.key] = substitute_parameters(sigma[d.key], tau)
        elif d.key in tau:
            result[d.key] = tau[d.key]
    return result


def canonical(t: Term, bound: tuple[str, ...] = ()):
    """Locally nameless snapshot; alpha-normal for completed terms.

    Unfilled holes retain raw offer keys for the independent fill implementation.
    Use alpha_key when comparing contexts modulo bound-declaration renaming.
    """
    if isinstance(t, Var):
        return ("bound", bound.index(t.declaration)) if t.declaration in bound else ("free", t.declaration)
    if isinstance(t, Literal):
        return ("bool", t.value)
    if isinstance(t, Lam):
        return ("lam", type_data(t.declaration.type), canonical(t.body, (t.declaration.key,) + bound))
    if isinstance(t, App):
        return ("app", canonical(t.function, bound), canonical(t.argument, bound))
    if isinstance(t, If):
        return ("if", canonical(t.condition, bound), canonical(t.then_term, bound), canonical(t.else_term, bound))
    return ("hole", t.key, type_data(t.result),
            tuple((k, canonical(Var(k), bound)) for k in t.offers))


def alpha_key(t: Term):
    """Alpha-invariant term/context key; offer position and target are retained."""
    def erase_route_keys(node):
        tag = node[0]
        if tag == "hole":
            return (tag, node[1], node[2], tuple(target for _, target in node[3]))
        if tag in ("free", "bound", "bool"):
            return node
        if tag == "lam":
            return (tag, node[1], erase_route_keys(node[2]))
        return (tag, *(erase_route_keys(n) for n in node[1:]))
    return erase_route_keys(canonical(t))


def transport_contract(c: Contract, bound_renaming: Mapping[str, Declaration]) -> Contract:
    """Transport displayed references along a supplied valid native alpha-renaming.

    This function checks exposed identities only.  An interface cannot certify
    freshness for a hidden binder that is not among its displayed declarations.
    """
    fixed = {d.key for d in c.externals + c.parameters}
    fixed.update(d.key for h in c.holes for d in h.external_environment)
    fixed.update(o.declaration.key for h in c.holes for o in h.offers if o.role != "bound")
    if set(bound_renaming) & fixed:
        raise Rejected("Alpha-renaming cannot change a free declaration")
    visible_bound = {o.declaration.key: o.declaration for h in c.holes for o in h.offers if o.role == "bound"}
    targets = [bound_renaming.get(key, d).key for key, d in visible_bound.items()]
    targets.extend(d.key for key, d in bound_renaming.items() if key not in visible_bound)
    if len(set(targets)) != len(targets) or set(targets) & fixed:
        raise Rejected("A bound-declaration renaming must be injective and fresh for free declarations")
    holes = []
    for h in c.holes:
        offers = []
        for o in h.offers:
            replacement = bound_renaming.get(o.declaration.key)
            if replacement is not None:
                if o.role != "bound" or o.declaration.type != replacement.type:
                    raise Rejected("Alpha-renaming must preserve bound declaration types and roles")
                offers.append(OfferedDeclaration(replacement, "bound"))
            else:
                offers.append(o)
        holes.append(HoleContract(h.key, h.expected, tuple(offers), h.external_environment))
    return Contract(c.result, c.externals, c.parameters, tuple(holes))


def contract_data(c: Contract):
    def ds(xs):
        return tuple((d.key, type_data(d.type)) for d in xs)
    return (type_data(c.result), ds(c.externals), ds(c.parameters),
            tuple((h.key, type_data(h.expected),
                   tuple((o.declaration.key, type_data(o.declaration.type), o.role)
                         for o in h.offers), ds(h.external_environment)) for h in c.holes))


def native_text(p: Prepared) -> str:
    """Print unique names while preserving every free declaration identity."""
    free_decls = merge(p.ambient_externals, p.ambient_parameters)
    reserved: set[str] = set()
    names: dict[str, str] = {}

    def choose(label: str) -> str:
        base = label or "v"
        candidate, index = base, 0
        while candidate in reserved:
            index += 1
            candidate = f"{base}_{index}"
        reserved.add(candidate)
        return candidate

    for d in free_decls:
        names[d.key] = choose(d.label)

    def render(t: Term, env: dict[str, str]) -> str:
        if isinstance(t, Var):
            if t.declaration not in env:
                raise Rejected(f"No printable declaration for {t.declaration}")
            return env[t.declaration]
        if isinstance(t, Literal):
            return "true" if t.value else "false"
        if isinstance(t, Lam):
            n = choose(t.declaration.label)
            e = dict(env)
            e[t.declaration.key] = n
            return f"(λ{n}:{type_text(t.declaration.type)}. {render(t.body, e)})"
        if isinstance(t, App):
            return f"({render(t.function, env)} {render(t.argument, env)})"
        if isinstance(t, If):
            return f"(if {render(t.condition, env)} then {render(t.then_term, env)} else {render(t.else_term, env)})"
        return f"?{t.key}[{', '.join(env[k] for k in t.offers)}]"

    return render(p.term, names)


def evaluate(t: Term, env: Mapping[str, object]):
    if isinstance(t, Var):
        if t.declaration not in env:
            raise Rejected(f"No value for free declaration {t.declaration}")
        return env[t.declaration]
    if isinstance(t, Literal):
        return t.value
    if isinstance(t, Lam):
        def function(value):
            next_env = dict(env)
            next_env[t.declaration.key] = value
            return evaluate(t.body, next_env)
        return function
    if isinstance(t, App):
        function = evaluate(t.function, env)
        if not callable(function):
            raise Rejected("Evaluation applied a non-function")
        return function(evaluate(t.argument, env))
    if isinstance(t, If):
        condition = evaluate(t.condition, env)
        if type(condition) is not bool:
            raise Rejected("Evaluation used a non-Boolean condition")
        return evaluate(t.then_term if condition else t.else_term, env)
    raise Rejected("An unfilled hole has no value")


# The following checker and substitution operate on de Bruijn tuples, independently
# of the pointer-based compiler and its assembly functions.
def ln_check(node, free: Mapping[str, object], bound: tuple = ()):
    tag = node[0]
    if tag == "free":
        if node[1] not in free:
            raise ValidationFailure(f"Locally nameless dangling free reference {node[1]}")
        return free[node[1]], {node[1]}
    if tag == "bound":
        if node[1] >= len(bound):
            raise ValidationFailure("Locally nameless dangling bound reference")
        return bound[node[1]], set()
    if tag == "bool":
        return "Bool", set()
    if tag == "lam":
        body_type, support = ln_check(node[2], free, (node[1],) + bound)
        return ("arrow", node[1], body_type), support
    if tag == "app":
        ft, fs = ln_check(node[1], free, bound)
        at, ass = ln_check(node[2], free, bound)
        if not isinstance(ft, tuple) or ft[0] != "arrow" or ft[1] != at:
            raise ValidationFailure("Locally nameless application mismatch")
        return ft[2], fs | ass
    if tag == "if":
        ct, cs = ln_check(node[1], free, bound)
        tt, ts = ln_check(node[2], free, bound)
        et, es = ln_check(node[3], free, bound)
        if ct != "Bool" or tt != et:
            raise ValidationFailure("Locally nameless conditional mismatch")
        return tt, cs | ts | es
    raise ValidationFailure("Independent checker requires completed syntax")


def independently_validate(p: Prepared) -> None:
    if p.contract.holes:
        raise ValidationFailure("Independent check requires a completed expression")
    free = {d.key: type_data(d.type) for d in p.ambient_externals + p.ambient_parameters}
    def bound_declarations(t: Term) -> list[str]:
        if isinstance(t, Lam):
            return [t.declaration.key] + bound_declarations(t.body)
        if isinstance(t, App):
            return bound_declarations(t.function) + bound_declarations(t.argument)
        if isinstance(t, If):
            return bound_declarations(t.condition) + bound_declarations(t.then_term) + bound_declarations(t.else_term)
        return []
    bound_keys = bound_declarations(p.term)
    if len(set(bound_keys)) != len(bound_keys) or set(bound_keys) & set(free):
        raise ValidationFailure("Native binder identities are not globally fresh")
    inferred_type, inferred_support = ln_check(canonical(p.term), free)
    expected_support = {d.key for d in p.contract.externals + p.contract.parameters}
    if inferred_type != type_data(p.contract.result) or inferred_support != expected_support:
        raise ValidationFailure("A derived contract differs from independently checked native syntax")


def ln_shift(node, amount: int, cutoff: int = 0):
    tag = node[0]
    if tag == "bound":
        return (tag, node[1] + amount) if node[1] >= cutoff else node
    if tag in ("free", "bool"):
        return node
    if tag == "lam":
        return (tag, node[1], ln_shift(node[2], amount, cutoff + 1))
    if tag == "app":
        return (tag, ln_shift(node[1], amount, cutoff), ln_shift(node[2], amount, cutoff))
    if tag == "if":
        return (tag, *(ln_shift(n, amount, cutoff) for n in node[1:]))
    raise ValidationFailure("Unexpected hole in locally nameless argument")


def ln_substitute(node, assignments: Mapping[str, object], depth: int = 0):
    tag = node[0]
    if tag == "free":
        return ln_shift(assignments[node[1]], depth) if node[1] in assignments else node
    if tag in ("bound", "bool"):
        return node
    if tag == "lam":
        return (tag, node[1], ln_substitute(node[2], assignments, depth + 1))
    if tag == "app":
        return (tag, ln_substitute(node[1], assignments, depth), ln_substitute(node[2], assignments, depth))
    if tag == "if":
        return (tag, *(ln_substitute(n, assignments, depth) for n in node[1:]))
    raise ValidationFailure("Unexpected hole in locally nameless substitution")


def ln_fill(node, hole: str, fragment, routes: Mapping[str, str]):
    tag = node[0]
    if tag == "hole":
        if node[1] != hole:
            return node
        actuals = dict(node[3])
        return ln_substitute(fragment, {p: actuals[d] for p, d in routes.items()})
    if tag in ("free", "bound", "bool"):
        return node
    if tag == "lam":
        return (tag, node[1], ln_fill(node[2], hole, fragment, routes))
    if tag == "app":
        return (tag, ln_fill(node[1], hole, fragment, routes), ln_fill(node[2], hole, fragment, routes))
    if tag == "if":
        return (tag, *(ln_fill(n, hole, fragment, routes) for n in node[1:]))
    raise ValidationFailure("Unknown locally nameless syntax")
