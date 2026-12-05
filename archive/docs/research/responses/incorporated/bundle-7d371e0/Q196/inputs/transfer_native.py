#!/usr/bin/env python3
"""Exact native access for two independent static specifications.

No cross-account dictionary, comparison relation, or discriminating query is
constructed here. Python 3.10+ and the standard library suffice.
"""
import argparse
import itertools
import json
from pathlib import Path


def read_source():
    path = Path(__file__).with_name("transfer-native.json")
    data = json.loads(path.read_text())
    staff = data["staffing"]
    telemetry = data["telemetry"]
    assert len(set(staff["workers"])) == len(staff["workers"])
    assert len(set(staff["clients"])) == len(staff["clients"])
    assert staff["idle_label"] not in staff["clients"]
    assert set(staff["eligibility"]) == set(staff["workers"])
    assert all(set(labels) <= set(staff["clients"])
               for labels in staff["eligibility"].values())
    assert telemetry["field"] == 2
    assert len(set(telemetry["channels"])) == len(telemetry["channels"])
    assert all(set(terms) <= set(telemetry["channels"])
               for terms in telemetry["received_equations"].values())
    return data


def staffing_configurations(source):
    workers = source["workers"]
    idle = source["idle_label"]
    choices = [[idle] + source["eligibility"][worker] for worker in workers]
    for labels in itertools.product(*choices):
        assigned = [label for label in labels if label != idle]
        if len(assigned) == len(set(assigned)):
            yield {"worker_assignment": dict(zip(workers, labels))}


def received_bits(source, channel_values):
    received = {}
    for name, terms in source["received_equations"].items():
        value = 0
        for channel in terms:
            term = channel_values[channel]
            value ^= 0 if term is None else term
        received[name] = value
    return received


def telemetry_configurations(source):
    channels = source["channels"]
    for labels in itertools.product((None, 0, 1), repeat=len(channels)):
        channel_values = dict(zip(channels, labels))
        yield {"channel_values": channel_values,
               "active_channels": [name for name in channels if channel_values[name] is not None],
               "received": received_bits(source, channel_values)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("account", choices=("staffing", "telemetry", "counts"))
    args = parser.parse_args()
    data = read_source()
    if args.account == "staffing":
        answer = list(staffing_configurations(data["staffing"]))
    elif args.account == "telemetry":
        answer = list(telemetry_configurations(data["telemetry"]))
    else:
        answer = {"staffing_configurations": sum(1 for _ in staffing_configurations(data["staffing"])),
                  "telemetry_configurations": sum(1 for _ in telemetry_configurations(data["telemetry"])),
                  "staffing_native_roles": len(data["staffing"]["workers"]) + len(data["staffing"]["clients"]),
                  "telemetry_native_roles": len(data["telemetry"]["channels"]) + len(data["telemetry"]["received_equations"]),
                  "source_syntax_checks": "passed"}
    print(json.dumps(answer, indent=2))


if __name__ == "__main__":
    main()
