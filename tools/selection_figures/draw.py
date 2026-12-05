"""Draw native classes for exact one-command selection on a finite strip."""
import argparse
from fractions import Fraction
from html import escape
import json
from pathlib import Path

ACTIONS = ("pigment", "flood")

def normalize_partition(partition):
    """Validate native partition data, retaining no graphical information."""
    if not isinstance(partition, list) or any(not isinstance(block, list) for block in partition):
        raise ValueError("Supply a list of lists of names.")
    raw_blocks = tuple(tuple(block) for block in partition)
    if not raw_blocks or any(not block for block in raw_blocks):
        raise ValueError("A native partition must have nonempty blocks.")
    raw_names = tuple(name for block in raw_blocks for name in block)
    if any(not isinstance(name, str) or not name for name in raw_names):
        raise ValueError("Native names must be nonempty strings.")
    blocks = tuple(sorted(tuple(sorted(block)) for block in raw_blocks))
    names = tuple(sorted(raw_names))
    if len(set(names)) != len(names):
        raise ValueError("Native blocks must be disjoint, with no repeated name.")
    wanted = {name: frozenset(block) for block in blocks for name in block}
    return blocks, names, wanted


def raw_selection(action, seed, pixels):
    """A source-independent device operation on raw occupied cells."""
    if seed not in pixels:
        raise ValueError("The seed must address an occupied cell.")
    if action == "pigment":
        return frozenset(x for x, value in pixels.items()
                         if value == pixels[seed])
    if action == "flood":
        reached = {seed}
        pending = [seed]
        while pending:
            x = pending.pop()
            for y in (x - 1, x + 1):
                if y in pixels and y not in reached:
                    reached.add(y)
                    pending.append(y)
        return frozenset(reached)
    raise ValueError("Unknown physical action: " + str(action))


def native_effects(registration, pixels, available=ACTIONS):
    """Interpret actual selected cells using the synthesized registration."""
    if set(registration) != set(pixels):
        raise ValueError("Every occupied cell needs exactly one registered name.")
    return {
        name: {
            action: frozenset(registration[x]
                              for x in raw_selection(action, seed, pixels))
            for action in available
        }
        for seed, name in registration.items()
    }


def as_fraction_record(value):
    value = Fraction(value)
    return {"numerator": value.numerator, "denominator": value.denominator}


def describe_design(registration, pixels, primary, available, wanted,
                    width, p):
    effects = native_effects(registration, pixels, available)
    names = tuple(sorted(wanted))
    alternatives = tuple(action for action in available if action != primary)
    wrong = sum(effects[name][action] != wanted[name]
                for name in names for action in alternatives)
    trials = len(names) * len(alternatives)
    coefficient = Fraction(wrong, trials) if trials else Fraction(0)
    return {
        "canvas_width": width,
        "occupied_span": max(pixels) - min(pixels) + 1,
        "ink_cells": len(pixels),
        "registration": {name: x for x, name in sorted(registration.items())},
        "pixels": {str(x): pixels[x] for x in sorted(pixels)},
        "primary": primary,
        "available_actions": list(available),
        "primary_cost": 1,
        "alternate_wrong_queries": wrong,
        "alternate_query_action_pairs": trials,
        "alternate_error_fraction": as_fraction_record(coefficient),
        "p": as_fraction_record(p),
        "controller_error_probability": as_fraction_record(p * coefficient),
        "per_query": {
            name: {
                "required": sorted(wanted[name]),
                "returns": {action: sorted(effects[name][action])
                            for action in available},
                "valid": {action: effects[name][action] == wanted[name]
                          for action in available},
            }
            for name in names
        },
    }


def constructive_optimum(partition, width, pigments=2, available=ACTIONS,
                         p=Fraction(1, 2)):
    """Construct an exact optimum for one global primary command.

    The chosen primary command must work for every query; query-dependent
    primary-command tables are outside this demonstration language.

    Let n be the number of names, k the number of classes, r the pigment
    count, and g=W-n the available blank cells. When both commands exist:

    * If r>=k, give every class its own pigment. If g>=k-1, separate every
      class by a blank. Otherwise isolate the g largest classes, put all
      remaining k-g classes in one run, and separate the g+1 runs by g
      blanks. The error fraction is the sum of the k-g smallest sizes / n.
    * If r<k, a correct primary must be flood, requiring g>=k-1. Separate
      every class by a blank. Give the r-1 largest classes distinct pigments
      and give all remaining k-r+1 classes one final pigment. The alternate
      error fraction is the sum of those k-r+1 smallest sizes / n.

    Necessity: with a correct pigment primary, each class has one distinct
    pigment. An alternate flood is correct for a class exactly when that
    class occupies one exclusive run. At most g+1 foreground runs exist.
    If g<k-1, at least one run is not an exclusive class, leaving at most g
    correct classes. With a correct flood primary, alternate pigment is
    correct for a class exactly when that whole class has an exclusive
    pigment. If r<k, at least one pigment is needed for the remaining
    classes, leaving at most r-1 correct classes. Both weighted bounds are
    attained by protecting the largest classes.

    This optimizes the declared uniform-query controller. Other priors
    require corresponding class weights. It does not measure human error.
    """
    blocks, names, wanted = normalize_partition(partition)
    available = tuple(available)
    p = Fraction(p)
    if width < 0 or pigments < 1:
        raise ValueError("Width must be nonnegative and pigments positive.")
    if not available or len(set(available)) != len(available):
        raise ValueError("Available commands must be a nonempty distinct list.")
    if any(action not in ACTIONS for action in available):
        raise ValueError("Only the two calibrated commands are available.")
    if not 0 <= p <= 1:
        raise ValueError("The alternate-command probability must be in [0,1].")
    n, k, r, g = len(names), len(blocks), pigments, width - len(names)
    by_size = tuple(sorted(blocks, key=lambda block: (-len(block), block)))
    result = {
        "method": "constructive_optimum",
        "primary_scope": "one designated primary command for every native query",
        "partition": [list(block) for block in blocks],
        "canvas_width": width,
        "pigments": pigments,
        "available_actions": list(available),
        "p": as_fraction_record(p),
        "class_sizes_ascending": sorted(len(block) for block in blocks),
        "native_names": n,
        "native_classes": k,
        "blank_cell_capacity": g,
    }

    def impossible(reason, minimum_width=None, minimum_pigments=None):
        obstruction = {"reason": reason}
        if minimum_width is not None:
            obstruction["minimum_width"] = minimum_width
        if minimum_pigments is not None:
            obstruction["minimum_pigments"] = minimum_pigments
        return dict(result, feasible=False, design=None,
                    obstruction=obstruction)

    if width < n:
        return impossible("The interpretation requires one distinct cell per native name.",
                          minimum_width=n)

    color_of = {}
    protected = ()
    if available == ("pigment",):
        if r < k:
            return impossible("Exact pigment selection requires one distinct pigment per native class.",
                              minimum_pigments=k)
        for color, block in enumerate(blocks):
            color_of.update((name, color) for name in block)
        runs = (names,)
        primary, coefficient = "pigment", Fraction(0)
        regime = "pigment_only"
    elif available == ("flood",):
        if g < k - 1:
            return impossible("Exact foreground selection needs k class runs and at least k-1 blank separators.",
                              minimum_width=n + k - 1)
        color_of = {name: 0 for name in names}
        runs = blocks
        primary, coefficient = "flood", Fraction(0)
        regime = "flood_only"
    elif r >= k:
        primary = "pigment"
        for color, block in enumerate(blocks):
            color_of.update((name, color) for name in block)
        if g >= k - 1:
            runs = blocks
            coefficient = Fraction(0)
            protected = blocks
            regime = "both_commands_exact"
        else:
            protected = by_size[:g]
            remaining = by_size[g:]
            mixed_run = tuple(name for block in remaining for name in block)
            runs = tuple(protected) + (mixed_run,)
            coefficient = Fraction(sum(len(block) for block in remaining), n)
            regime = "insufficient_blank_separators"
    else:
        if g < k - 1:
            return impossible("Pigment count is below the number of native classes, and foreground class runs do not fit.",
                              minimum_width=n + k - 1)
        primary = "flood"
        runs = blocks
        protected = by_size[:r-1]
        remaining = by_size[r-1:]
        for color, block in enumerate(protected):
            color_of.update((name, color) for name in block)
        for block in remaining:
            color_of.update((name, r-1) for name in block)
        coefficient = Fraction(sum(len(block) for block in remaining), n)
        regime = "insufficient_pigments"

    registration, pixels, cursor = {}, {}, 0
    for run_index, run in enumerate(runs):
        if run_index:
            cursor += 1
        for name in run:
            registration[cursor] = name
            pixels[cursor] = color_of[name]
            cursor += 1
    assert cursor <= width
    design = describe_design(registration, pixels, primary, available,
                             wanted, width, p)
    assert all(info["valid"][primary] for info in design["per_query"].values())
    assert design["alternate_error_fraction"] == as_fraction_record(coefficient)
    return dict(
        result, feasible=True, design=design,
        optimum={
            "primary_cost": 1,
            "alternate_error_fraction": as_fraction_record(coefficient),
            "controller_error_probability": as_fraction_record(p * coefficient),
            "ink_cells": n,
        },
        certificate={
            "regime": regime,
            "classes_correct_under_alternate": [list(block) for block in protected],
            "maximum_correct_query_count": int(n * (1 - coefficient)) if len(available) > 1 else None,
            "proof": "exclusive foreground runs and exclusive monochromatic pigments; protect largest classes",
        })


BLUE = "#236e8a"
ORANGE = "#dd7b37"
GREEN = "#4a8365"
INK = "#17313c"
MUTED = "#536971"


def svg_text(x, y, text, size=18, color=INK, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(text))}</text>')


def pigment_palette(count):
    """Distinct opaque RGB pigments; white is reserved for blank cells."""
    if not 0 <= count <= (1 << 24) - 1:
        raise ValueError("An RGB SVG permits at most 2^24-1 nonwhite pigments.")
    colors = [BLUE, ORANGE, GREEN, "#8b668b", "#8a8349"][:count]
    used = set(colors) | {"#ffffff"}
    index = 0
    while len(colors) < count:
        color = f"#{((index * 0x9e3779) & 0xffffff):06x}"
        index += 1
        if color not in used:
            used.add(color)
            colors.append(color)
    return colors


def field_svg(design, x, y, cell=76):
    inverse = {position: name for name, position in design["registration"].items()}
    palette = pigment_palette(max(design["pixels"].values(), default=-1) + 1)
    pieces = []
    for i in range(design["canvas_width"]):
        key = str(i)
        color = palette[design["pixels"][key]] if key in design["pixels"] else "#ffffff"
        pieces.append(f'<rect x="{x+i*cell}" y="{y}" width="{cell}" height="66" fill="{color}"/>')
        pieces.append(svg_text(x+(i+.5)*cell, y-12, i, 13, MUTED, anchor="middle"))
        pieces.append(svg_text(x+(i+.5)*cell, y+95, inverse.get(i, "blank"),
                               21 if i in inverse else 13, INK if i in inverse else MUTED,
                               600 if i in inverse else 400, "middle"))
    pieces.append(f'<rect x="{x}" y="{y}" width="{cell*design["canvas_width"]}" height="66" fill="none" stroke="#afbec3"/>')
    return "".join(pieces)


def constructed_figure(constructions):
    """Render arbitrary completed cell assignments, without choosing a convention."""
    feasible = [item for item in constructions if item["feasible"]]
    max_width = max((item["canvas_width"] for item in feasible), default=1)
    longest_name = max((len(name) for item in feasible
                       for name in item["design"]["registration"]), default=1)
    cell = max(64, 11 * longest_name + 12)
    width = max(1000, 100 + max_width * cell)
    height = 128 + 230 * len(constructions)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#f8faf9"/>',
             '<g font-family="DejaVu Sans,Arial,sans-serif">',
             svg_text(35, 45, "Selecting native classes", 28, INK, 650),
             svg_text(35, 78, "Use the primary command on the cell corresponding to the chosen name.", 17),
             svg_text(35, 105, "Pigment selects every matching color. Flood selects the contiguous occupied run through the chosen cell.", 16, MUTED)]
    for index, item in enumerate(constructions):
        y = 150 + 230 * index
        if not item["feasible"]:
            parts += [svg_text(35, y, f"Width {item['canvas_width']}: no feasible primary", 23, "#a14235", 650),
                      svg_text(35, y+35, item["obstruction"]["reason"], 17)]
            continue
        d = item["design"]
        loss = d["controller_error_probability"]
        rate = Fraction(loss["numerator"], loss["denominator"])
        parts += [svg_text(35, y, f"Width {d['canvas_width']} · primary: {d['primary']} · conditional loss: {rate}", 22, INK, 650),
                  field_svg(d, 40, y+40, cell),
                  svg_text(35, y+177, f"Best intended cost: 1 command · occupied cells: {d['ink_cells']} · occupied span: {d['occupied_span']}", 17)]
    parts += ['</g></svg>']
    return "".join(parts)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="JSON array of equivalence classes")
    parser.add_argument("output", type=Path, help="Output SVG")
    parser.add_argument("--width", type=int, nargs="+", required=True)
    parser.add_argument("--pigments", type=int, required=True)
    parser.add_argument("--alternate", type=Fraction, default=Fraction(1, 2),
                        help="Assumed probability of using the other command")
    args = parser.parse_args()
    try:
        if args.source.resolve() == args.output.resolve():
            raise ValueError("Choose separate source and output paths.")
        partition = json.loads(args.source.read_text(encoding="utf-8"))
        designs = [constructive_optimum(partition, width, args.pigments, ACTIONS, args.alternate)
                   for width in args.width]
        args.output.write_text(constructed_figure(designs), encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
