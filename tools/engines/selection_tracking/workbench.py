"""Choose observations for a selection moving through a finite covering."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import checker
import memory
import producer
import observations as tracking_observations
import tradeoff
from render import write_view


def repair_for_trace(policy, transcript):
    """Find the last still-winning decision before the observed branch became losing."""
    nodes = {node["id"]: node for node in policy["nodes"]}
    node = nodes[policy["root"]]
    repair = None
    for interval in transcript:
        if not node["actions"]:
            break
        action = next(action for action in node["actions"] if action["mode"] == interval["mode"])
        branch = next(branch for branch in action["children"] if branch["observation"] == interval["observation"])
        successor = nodes[branch["node"]]
        if node["value"] is not None and successor["value"] is None:
            alternatives = [{"mode": candidate["mode"], "worst_remaining_cost": candidate["value"]}
                            for candidate in node["actions"] if candidate["value"] is not None]
            repair = {"time": node["time"], "mode_used": action["mode"], "report": branch["observation"],
                      "guaranteed_alternatives": alternatives}
        node = successor
    return repair


def check(source, certificate, transcript=None):
    kind = certificate["format"]
    if transcript is not None and kind != "selection-tracking-transcript-v1":
        raise ValueError("Checking supplied observations requires a trace certificate")
    if kind == "selection-tracking-bellman-v1":
        return checker.verify(source, certificate)
    if kind == "selection-tracking-transcript-v1":
        if transcript is None:
            raise ValueError("Checking a trace requires its observations via --transcript")
        verdict = tracking_observations.check(source, transcript, certificate)
        if not verdict["required_checkpoints_exact"]:
            policy = certificate["repair_policy"]
            checker.verify(source, policy)
            if not checker.same_json(certificate["repair"], repair_for_trace(policy, transcript)):
                raise ValueError("The proposed earlier observation disagrees with the checked policy")
        elif "repair" in certificate or "repair_policy" in certificate:
            raise ValueError("A trace with no missed deadline cannot claim a repair")
        return verdict
    if kind == "selection-tracking-joint-register-cost-v1":
        return tradeoff.verify(source, certificate)
    if kind == "selection-tracking-minimum-register-v1":
        replay = memory.minimum(source)
        optimum = replay["minimum_states"]
        if not checker.same_json(certificate["minimum_states"], optimum):
            raise ValueError("Claimed register minimum disagrees with exhaustive synthesis")
        if optimum is None:
            if certificate["reason"] != replay["reason"]:
                raise ValueError("The stated reason for infeasibility differs from the checked result")
            if certificate["controller"] is not None:
                raise ValueError("An infeasible tracking task cannot supply a controller")
        else:
            for key in ("target_lower_bound", "attainable_upper_bound", "minimum_bits"):
                if not checker.same_json(certificate[key], replay[key]):
                    raise ValueError(f"Incorrect memory bound: {key}")
            if certificate["controller"]["capacity"] != optimum:
                raise ValueError("Controller does not attain the claimed minimum")
            memory.verify(source, certificate)
        return {"valid": True, "minimum_states": optimum, "minimum_bits": replay.get("minimum_bits")}
    raise ValueError("Unknown tracking certificate format")


def build(source, output, command, *, transcript=None, registers=None, cost=None):
    if output.exists():
        raise ValueError(f"Choose a new output directory: {output}")
    tracking_observations.TraceSemantics(source)
    if command == "plan":
        certificate = producer.solve(source)
    elif command == "trace":
        certificate = tracking_observations.produce(source, transcript)
        if not certificate["required_checkpoints_exact"]:
            policy = producer.solve(source)
            certificate["repair_policy"] = policy
            certificate["repair"] = repair_for_trace(policy, transcript)
    elif command == "memory":
        certificate = memory.minimum(source)
    elif command == "budget":
        certificate = tradeoff.decide(source, registers, cost)
    else:
        raise ValueError("Unknown tracking task")
    verdict = check(source, certificate, transcript)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temporary:
        staged = Path(temporary) / "result"
        staged.mkdir()
        producer.dump(source, staged / "source.json")
        producer.dump(certificate, staged / "certificate.json")
        if transcript is not None:
            producer.dump(transcript, staged / "transcript.json")
        write_view(staged / "diagram.html", source, certificate, command)
        staged.rename(output)
    return verdict


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("plan", "trace", "budget", "memory", "check"):
        sub = commands.add_parser(command)
        sub.add_argument("source", type=Path)
        if command == "trace":
            sub.add_argument("transcript", type=Path)
        if command == "budget":
            sub.add_argument("registers", type=int)
            sub.add_argument("cost", type=int)
        if command == "check":
            sub.add_argument("certificate", type=Path)
            sub.add_argument("--transcript", type=Path)
        else:
            sub.add_argument("output", type=Path)
    sub = commands.add_parser("family", help="Generate a growing family of guarded branches")
    sub.add_argument("stages", type=int)
    sub.add_argument("output", type=Path)
    sub.add_argument("--heads", type=int, default=1)
    sub.add_argument("--sensing", choices=("mobile", "blind", "split_alpha"), default="mobile")
    sub.add_argument("--remove-motion", type=int)
    sub.add_argument("--remove-discrimination", type=int)
    args = parser.parse_args()
    try:
        if args.command == "family":
            if args.stages < 1 or args.heads < 0:
                raise ValueError("Use positive stages and a nonnegative number of heads")
            if any(i is not None and not 0 <= i < args.stages for i in (args.remove_motion, args.remove_discrimination)):
                raise ValueError("Removed stage indices are zero-based and must exist")
            source = producer.diamonds(args.stages, args.sensing, args.remove_motion,
                                       args.remove_discrimination, args.heads)
            if args.output.exists():
                raise ValueError("Choose a new output file")
            producer.dump(source, args.output)
            print(args.output)
            return
        source = producer.load(args.source)
        observations = producer.load(args.transcript) if getattr(args, "transcript", None) else None
        if getattr(args, "transcript", None) and not isinstance(observations, list):
            raise ValueError("A supplied transcript must be a JSON list")
        if args.command == "check":
            tracking_observations.TraceSemantics(source)
            verdict = check(source, producer.load(args.certificate), observations)
        else:
            verdict = build(source, args.output, args.command, transcript=observations,
                            registers=getattr(args, "registers", None), cost=getattr(args, "cost", None))
            verdict["diagram"] = str(args.output / "diagram.html")
        print(json.dumps(verdict, indent=2))
    except (ValueError, OSError, KeyError, IndexError, TypeError, AssertionError) as exc:
        parser.exit(2, f"Tracking error: {exc}\n")


if __name__ == "__main__":
    main()
