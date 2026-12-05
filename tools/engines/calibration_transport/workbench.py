"""Transfer calibration evidence between registered drawings."""
import argparse
from html import escape
import json
from pathlib import Path

from physical import transport
from swap import (Device, H, History, action_for, endpoint_cost, hull, packed_fixtures,
                  render_grid, render_wire, scan_grid, scan_wire)


def compare_history(source):
    specimen = History(tuple(source["first"]), tuple(source["second"]))
    n = len(specimen.u)
    observations = source.get("source_trial_bits", {})
    if set(observations) - {"D", "C"} or any(type(v) is not int or v not in (0, 1) for v in observations.values()):
        raise ValueError("Coupon D and C each give a single observed bit")
    fixture, _, columns = packed_fixtures()
    coupon = render_wire(fixture, columns, radius=1)
    sites = {"D":(0, 0), "C":(0, H)}
    devices = [Device(d=gain) for gain in range(9)
               if all(Device(d=gain).read(coupon, sites[name]) == bit for name,bit in observations.items())]
    if not devices:
        raise ValueError("No admissible instrument agrees with the supplied coupon readings")
    task = source["task"]
    if task == "hull":
        positions = list(range(n))
        figure = render_grid(specimen, positions)
        readings = {hull(scan_grid(device, figure, positions)) for device in devices}
        if readings != {hull(specimen.x)}:
            raise ArithmeticError("Hull did not survive the rendering")
        return {"medium":"grid","positions":positions,"native_hull":readings.pop(),
                "grid_ticks":str(endpoint_cost(n,n,"grid")),"signal_pixels":sorted(figure)}
    if task != "endpoints":
        raise ValueError("Choose endpoints or hull")
    actions = [action_for(n,device) for device in devices]
    # Decide the winning medium, its exact price and an optimum arrangement.
    # A change to a losing alternative alone does not oblige another measurement.
    def decision(action):
        return [(name, action["source" if name=="wire" else "target"]["positions"], action[name+"_ticks"])
                for name in action["optimal_media"]]
    if any(decision(row) != decision(actions[0]) for row in actions[1:]):
        trial = next(name for name in sites if name not in observations and
                     len({dev.read(coupon,sites[name]) for dev in devices}) > 1)
        return {"needed_trial":trial,"registered_site":sites[trial],
                "prior_gain_units":[dev.d for dev in devices],"signal_pixels":sorted(coupon)}
    decoded = []
    for medium, positions, ticks in decision(actions[0]):
        render, scan = (render_wire,scan_wire) if medium=="wire" else (render_grid,scan_grid)
        pixels = render(specimen,positions)
        if {scan(dev,pixels,positions) for dev in devices} != {specimen.x}:
            raise ArithmeticError("A surviving instrument gives the wrong native endpoint")
        decoded.append({"medium":medium,"ticks":ticks,"positions":positions,
                        "native_endpoints":scan(devices[0],pixels,positions),"signal_pixels":sorted(pixels)})
    return {"optima":decoded,"compatible_gain_units":[dev.d for dev in devices]}


def calculate(source):
    if source["kind"] == "registered_history":
        return compare_history(source)
    if source["kind"] == "physical_exposures":
        return transport(source)
    raise ValueError("Unknown source kind")


def illustration(source, result):
    def raster(points, title, sample=None):
        points = list(points)
        coords = [(p[0],p[1]) for p in points] + ([sample] if sample is not None else [])
        xs, ys = zip(*(coords or [(0,0)]))
        rects = "".join(f'<rect x="{x}" y="{y}" width="1" height="1"/>' for x,y in coords[:len(points)])
        focus = (f'<circle cx="{sample[0]+0.5}" cy="{sample[1]+0.5}" r=".64" fill="none" '
                 f'stroke="#be5426" stroke-width=".12"/>') if sample is not None else ""
        return (f'<h2>{escape(title)}</h2><svg role="img" aria-label="{escape(title)}" '
                f'viewBox="{min(xs)-1} {min(ys)-1} {max(xs)-min(xs)+3} {max(ys)-min(ys)+3}">'
                f'<g fill="#196263">{rects}</g>{focus}</svg>')
    if source["kind"] == "physical_exposures":
        cards = [raster(exp["pixels"],title,exp["at"]) for title,exp in [
            *[(f"Observation {i+1}",e) for i,e in enumerate(source["observations"])],
            *[(e["name"],e) for e in source["trials"]], ("Target",source["target"])]]
    else:
        rows = result.get("optima",[result])
        cards = [raster(row["signal_pixels"],row.get("medium","Calibration coupon")) for row in rows]
    if source["kind"] == "registered_history":
        summary = json.dumps([{k:v for k,v in row.items() if k!="signal_pixels"} for row in rows], indent=2)
    else:
        summary = json.dumps(result, indent=2)
    return ('<!doctype html><meta charset="utf-8"><title>Calibration across drawings</title>'
            '<style>body{font:1rem system-ui;max-width:52rem;margin:2rem auto}svg{max-height:13rem;width:100%}</style>'
            '<h1>Calibration across drawings</h1>'+''.join(cards)+'<pre>'+escape(summary)+'</pre>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode",required=True)
    build = modes.add_parser("build")
    build.add_argument("--html",type=Path)
    for sub in (build,modes.add_parser("check")):
        sub.add_argument("source",type=Path)
        sub.add_argument("report",type=Path)
    args = parser.parse_args()
    try:
        source = json.loads(args.source.read_text())
        result = calculate(source)
        if args.mode == "check":
            if json.loads(args.report.read_text()) != json.loads(json.dumps(result)):
                raise ValueError("Report disagrees with the physical and native readings")
        else:
            args.report.write_text(json.dumps(result,indent=2)+"\n")
            if args.html:
                args.html.write_text(illustration(source,result))
        print({key:value for key,value in result.items() if key not in ("signal_pixels","optima")})
        for row in result.get("optima",[]):
            print(row["medium"],row["ticks"],"ticks",row["native_endpoints"])
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.exit(1,f"{exc}\n")


if __name__ == "__main__":
    main()
