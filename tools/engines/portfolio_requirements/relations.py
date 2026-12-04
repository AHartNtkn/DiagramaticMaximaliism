"""Exact finite relational operations; column names specify selection identity."""
from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class Relation:
    columns: tuple
    rows: frozenset

    def __post_init__(self):
        if len(set(self.columns)) != len(self.columns):
            raise ValueError("column names must be distinct")
        if any(len(row) != len(self.columns) for row in self.rows):
            raise ValueError("row has the wrong arity")

    @classmethod
    def make(cls, columns, rows):
        return cls(tuple(columns), frozenset(tuple(row) for row in rows))

    def rename(self, mapping):
        return Relation(tuple(mapping.get(c, c) for c in self.columns), self.rows)

    def project(self, columns):
        columns = tuple(columns)
        positions = [self.columns.index(c) for c in columns]
        return Relation.make(columns, (tuple(row[i] for i in positions) for row in self.rows))

    def restrict(self, **values):
        positions = {self.columns.index(c): v for c, v in values.items()}
        return Relation(self.columns, frozenset(row for row in self.rows
                                               if all(row[i] == v for i, v in positions.items())))

    def join(self, other):
        common = [(self.columns.index(c), other.columns.index(c))
                  for c in self.columns if c in other.columns]
        extra = [j for j, c in enumerate(other.columns) if c not in self.columns]
        columns = self.columns + tuple(other.columns[j] for j in extra)
        return Relation.make(columns, (a + tuple(b[j] for j in extra)
                             for a in self.rows for b in other.rows
                             if all(a[i] == b[j] for i, j in common)))

    def union(self, other):
        if self.columns != other.columns:
            raise ValueError("union requires identical ordered columns")
        return Relation(self.columns, self.rows | other.rows)

    def difference(self, other):
        if self.columns != other.columns:
            raise ValueError("difference requires identical ordered columns")
        return Relation(self.columns, self.rows - other.rows)


def modal_result(alternatives, predicate):
    alternatives = tuple(alternatives)
    flags = [bool(predicate(x)) for x in alternatives]
    return {"nonempty": bool(alternatives), "may": any(flags),
            "logical_all": all(flags), "supported_all": bool(flags) and all(flags)}


def uniform_named_witness(fibers):
    """A printed witness must work for every latent source selection."""
    fibers = [set(f) for f in fibers]
    if not fibers:
        raise ValueError("a portfolio fiber must be nonempty")
    return set.intersection(*fibers)


def compile_registers(source, width=2, compare_identity=False, converse=True):
    """Lift one-sort finite relations to persistent registers, without domain rules.

    bind:a:i:j keeps register i and binds j to an a-successor; alias:i:j
    copies the immutable value at i; fresh:j chooses independently; forget:j
    clears j.  Equality tests are a separate purpose choice and do not become
    freely readable.  Distinct handle/execution identities require explicit
    source records. IDs encode configurations for the checker, not readings.
    """
    if width < 1:
        raise ValueError("positive register width required")
    states = list(source["states"])
    if None in states:
        raise ValueError("None is the empty-register marker")
    if any(a.startswith("inverse:") for a in source.get("actions", {})):
        raise ValueError("inverse: is reserved for derived register relations")
    configs = list(product([None] + states, repeat=width))
    ids = {c: str(i) for i, c in enumerate(configs)}
    base_actions = {a: {s: list(t.get(s, [])) for s in states}
                    for a, t in source.get("actions", {}).items()}
    if converse:
        for a, table in list(base_actions.items()):
            base_actions["inverse:" + a] = {t: [s for s in states if t in table[s]]
                                            for t in states}
    observations = {}
    portfolio = {}
    base_portfolio = source.get("portfolio", source["observations"])
    for c in configs:
        reading = [[False] if s is None else [True, source["observations"][s]] for s in c]
        observations[ids[c]] = reading
        portfolio[ids[c]] = [[False] if s is None else [True, base_portfolio[s]] for s in c]
    predicates = {}
    for p, members in source.get("named_predicates", {}).items():
        members = set(members)
        for i in range(width):
            predicates[f"native:{p}@{i}"] = [ids[c] for c in configs if c[i] in members]
    if compare_identity:
        for i in range(width):
            for j in range(i + 1, width):
                predicates[f"same:{i}:{j}"] = [ids[c] for c in configs
                                              if c[i] is not None and c[i] == c[j]]
    actions = {}
    def bind_table(operation):
        return {ids[c]: [ids[d] for d in operation(c)] for c in configs}
    def updated(c, j, values):
        return [c[:j] + (v,) + c[j + 1:] for v in values]
    for j in range(width):
        actions[f"fresh:{j}"] = bind_table(lambda c, j=j: updated(c, j, states))
        actions[f"forget:{j}"] = bind_table(lambda c, j=j: updated(c, j, [None]))
        for i in range(width):
            actions[f"alias:{i}:{j}"] = bind_table(
                lambda c, i=i, j=j: updated(c, j, [c[i]]) if c[i] is not None else [])
            for a, table in base_actions.items():
                actions[f"bind:{a}:{i}:{j}"] = bind_table(
                    lambda c, i=i, j=j, table=table:
                    updated(c, j, table[c[i]]) if c[i] is not None else [])
    return {"name": source.get("name", "source") + f" / {width} registers",
            "states": list(ids.values()), "observations": observations,
            "portfolio": portfolio,
            "actions": actions, "named_predicates": predicates,
            "metadata": {"width": width, "native_equality": compare_identity,
                         "configurations": {ids[c]: list(c) for c in configs}}}
