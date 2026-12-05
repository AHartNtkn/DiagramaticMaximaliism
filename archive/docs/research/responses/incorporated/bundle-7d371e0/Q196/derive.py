#!/usr/bin/env python3
"""Complete native derivation for the independently supplied static pair.

The common admission meaning is justified in the applying designer's derivation.
This producer enumerates native assignments and receiver ambiguity fibres; it
does not assume a rank criterion, supplied common table, or chosen failed pair.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import importlib.util
import itertools as it
import json
from pathlib import Path
from finite_relations import (mask_to_row, minimum_clause_bases,
                              minimum_obstructions, optimum_observations,
                              projected_join, relation_comparison)

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("transfer_native",ROOT/"inputs"/"transfer_native.py")
native=importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)


def mask_names(mask,names):
    return [name for j,name in enumerate(names) if mask&(1<<j)]


def name_mask(names,ordered):
    return sum(1<<ordered.index(name) for name in names)


def receiver(source,active_values):
    values={c:None for c in source["channels"]}
    values.update(active_values)
    return native.received_bits(source,values)


def derive_staffing(source):
    clients=source["clients"]
    assignments=list(native.staffing_configurations(source))
    rows=[]
    tests=0
    for q in range(1<<len(clients)):
        requested=set(mask_names(q,clients))
        witnesses=[]
        for i,a in enumerate(assignments):
            tests+=1
            if requested<=set(a["worker_assignment"].values()):
                witnesses.append(i)
        rows.append({"request":q,"clients":sorted(requested),"admitted":bool(witnesses),
                     "assignment_ids":witnesses,
                     "witness":assignments[witnesses[0]]["worker_assignment"] if witnesses else None})
    return {"configurations":assignments,"queries":rows,
            "feasible_requests":[q["request"] for q in rows if q["admitted"]],
            "counts":{"native_assignments":len(assignments),"assignment_coverage_checks":tests,
                      "native_worker_labels_read":len(assignments)*len(source["workers"])}}


def derive_telemetry(source):
    channels=source["channels"]
    outputs=list(source["received_equations"])
    configurations=list(native.telemetry_configurations(source))
    rows=[]
    bucket_insertions=0
    for q in range(1<<len(channels)):
        active=mask_names(q,channels)
        group=[(i,c) for i,c in enumerate(configurations) if c["active_channels"]==active]
        fibres={}
        for i,c in group:
            y=tuple(c["received"][name] for name in outputs)
            fibres.setdefault(y,[]).append((i,tuple(c["channel_values"][name] for name in active)))
            bucket_insertions+=1
        expected=2**len(active)
        assert len(group)==expected
        collisions=[]
        decoded=[]
        for y,inputs in sorted(fibres.items()):
            if len(inputs)>1:
                a,b=inputs[:2]
                collisions.append({"received":dict(zip(outputs,y)),
                                   "configuration_ids":[a[0],b[0]],
                                   "messages":[dict(zip(active,a[1])),dict(zip(active,b[1]))]})
            else:
                decoded.append({"received":dict(zip(outputs,y)),"message":dict(zip(active,inputs[0][1]))})
        rows.append({"active_mask":q,"active_channels":active,"guaranteed_recovery":not collisions,
                     "message_count":len(group),"distinct_received_count":len(fibres),
                     "first_collision":collisions[0] if collisions else None,
                     "decoder":decoded if not collisions else None})
    signatures={c:receiver(source,{c:1}) for c in channels}
    return {"configurations":configurations,"queries":rows,"single_channel_signatures":signatures,
            "feasible_active_sets":[r["active_mask"] for r in rows if r["guaranteed_recovery"]],
            "counts":{"native_configurations":len(configurations),"ambiguity_fibre_insertions":bucket_insertions,
                      "native_equation_evaluations":len(configurations)*len(outputs),
                      "native_xor_accumulations":len(configurations)*sum(map(len,source["received_equations"].values())),
                      "one_hot_signature_evaluations":len(channels)*len(outputs)}}


def permitted_installations(data):
    clients=data["staffing"]["clients"]
    telemetry=data["telemetry"]
    records=data["installation_evidence"]["commissioning_records"]
    tested=0
    accepted=[]
    for targets in it.permutations(telemetry["channels"],len(clients)):
        tested+=1
        mapping=dict(zip(clients,targets))
        good=True
        for record in records:
            response=receiver(telemetry,{mapping[record["sole_active_client"]]:record["known_message_bit"]})
            if any(response[k]!=v for k,v in record["received"].items()):
                good=False
                break
        if good:
            accepted.append(mapping)
    return accepted,tested


def derive(data):
    staffing=derive_staffing(data["staffing"])
    telemetry=derive_telemetry(data["telemetry"])
    clients=data["staffing"]["clients"]
    channels=data["telemetry"]["channels"]
    n=len(clients)
    all_q=set(range(1<<n))
    fa=set(staffing["feasible_requests"])
    installations,tested=permitted_installations(data)
    if not installations:
        raise ValueError("No installation satisfies the supplied grounding; no comparative approval is warranted.")
    mappings=[]
    for i,mapping in enumerate(installations):
        requests=[]
        for q in range(1<<n):
            active=name_mask((mapping[c] for c in mask_names(q,clients)),channels)
            native_result=telemetry["queries"][active]
            requests.append({"request":q,"active_mask":active,
                             "admitted":native_result["guaranteed_recovery"]})
        fb={r["request"] for r in requests if r["admitted"]}
        comparison=relation_comparison(fa,fb)
        differences=fa^fb
        smallest=min((q.bit_count() for q in differences),default=None)
        witnesses=sorted(q for q in differences if q.bit_count()==smallest)
        relation_b={mask_to_row(q,n) for q in fb}
        unary_basis=[(j,) for j in range(n)]
        unary_join=projected_join(relation_b,[(0,1)]*n,unary_basis)
        capacities=sorted({q.bit_count() for q in fb})
        capacity_licenses={q for q in all_q if q.bit_count() in capacities}
        mappings.append({"id":i,"mapping":mapping,"requests":requests,"feasible_requests":sorted(fb),
                         "comparison":comparison,"minimum_discrepancy_size":smallest,
                         "all_minimum_discrepancies":witnesses,
                         "unary_false_positives":[q for q in sorted(all_q-fb) if mask_to_row(q,n) in unary_join],
                         "attainable_request_sizes":capacities,
                         "capacity_false_positives":sorted(capacity_licenses-fb),
                         "minimum_obstructions":{str(q):[list(s) for s in minimum_obstructions(relation_b,mask_to_row(q,n))]
                                                 for q in witnesses},
                         "exact_display_basis":minimum_clause_bases(fb,n)})
    if mappings:
        robust=set.intersection(*(set(m["feasible_requests"]) for m in mappings))
        possible=set.union(*(set(m["feasible_requests"]) for m in mappings))
    else:
        robust=possible=set()
    policies={}
    for m in mappings:
        policies.setdefault(tuple(m["feasible_requests"]),[]).append(m["id"])
    policy_classes=[{"world_ids":ids,"feasible_requests":list(policy)} for policy,ids in sorted(policies.items())]
    query_answers=[]
    outputs=list(data["telemetry"]["received_equations"])
    observations={client:{i:tuple(receiver(data["telemetry"],{m[client]:1})[out] for out in outputs)
                          for i,m in enumerate(installations)} for client in clients}
    for q in range(1<<n):
        decisions={m["id"]:q in m["feasible_requests"] for m in mappings}
        values=sorted(set(decisions.values()))
        planned=optimum_observations(list(decisions),decisions,observations)
        query_answers.append({"request":q,"clients":mask_names(q,clients),"staffing":q in fa,
                              "telemetry_answers":values,"observation_plan":planned})
    policy_decisions={m["id"]:tuple(m["feasible_requests"]) for m in mappings}
    full_plan=optimum_observations(list(policy_decisions),policy_decisions,observations)
    calibration_equivalence={}
    for i in range(len(installations)):
        signature=tuple(observations[c][i] for c in clients)
        calibration_equivalence.setdefault(signature,[]).append(i)
    input_hash=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
    return {"format":"Q196-r2-static-v1","source":data,"input_sha256":input_hash,
            "protocol_sha256":hashlib.sha256((ROOT/"PROTOCOL.md").read_bytes()).hexdigest(),
            "clients":clients,"staffing":staffing,"telemetry":telemetry,
            "interpretations_tested":tested,"interpretations":mappings,"policy_classes":policy_classes,
            "robust_telemetry_requests":sorted(robust),"possible_telemetry_requests":sorted(possible),
            "staffing_display_basis":minimum_clause_bases(fa,n),
            "query_decisions":query_answers,"full_policy_observation_plan":full_plan,
            "indistinguishable_installation_classes":list(calibration_equivalence.values()),
            "reading_contracts":[
                {"meaning":"Each named client alone can receive its native service","claim":"Separate attainability", "sufficient_for":"Only singleton requests"},
                {"meaning":"Cardinality of some serviceable request","claim":"Compare attainable cardinalities", "sufficient_for":"Choosing how many clients can be served when identities are free"},
                {"meaning":"A specified set of requested clients each receives its native guarantee","claim":"Joint feasibility and directional approval transfer", "sufficient_for":"The controller's stated admission use"}],
            "quantifiers":{"staffing":"There exists an admissible worker assignment covering every requested client.",
                           "telemetry":"For the corresponding active channel set, every received pair has at most one active message vector; equivalently every possible message is uniquely recoverable."}}


def presentation_change(data):
    changed=copy.deepcopy(data)
    worker_map={w:"staff_"+str(9-j) for j,w in enumerate(data["staffing"]["workers"])}
    old_channels=data["telemetry"]["channels"]
    channel_map={c:"wire_"+str(7-2*j) for j,c in enumerate(old_channels)}
    changed["staffing"]["workers"]=[worker_map[w] for w in reversed(data["staffing"]["workers"])]
    changed["staffing"]["eligibility"]={worker_map[w]:list(reversed(v)) for w,v in data["staffing"]["eligibility"].items()}
    changed["telemetry"]["channels"]=[channel_map[c] for c in reversed(old_channels)]
    equations=data["telemetry"]["received_equations"]
    assert list(equations)==["L","R"]
    changed["telemetry"]["received_equations"]={
        "P":[channel_map[c] for c in old_channels if (c in equations["L"]) != (c in equations["R"])],
        "Q":[channel_map[c] for c in equations["R"]]}
    for record in changed["installation_evidence"]["commissioning_records"]:
        old=record["received"]
        record["received"]={"P":old["L"]^old["R"],"Q":old["R"]}
    return changed,{"worker_map":worker_map,"channel_map":channel_map,
                    "receiver_coordinate_change":"P=L+R, Q=R over F2; inverse L=P+Q, R=Q"}


def all_cases(base):
    represented,transport=presentation_change(base)
    unavailable=copy.deepcopy(base)
    unavailable["staffing"]["eligibility"][base["staffing"]["workers"][-1]]=[]
    cases={"transfer":base,"redescribed":represented,"worker_unavailable":unavailable}
    # Each row below is a hypothetical added observation, never an observation performed by this program.
    for name,response in [("willow_response_01",{"L":0,"R":1}),("willow_response_10",{"L":1,"R":0})]:
        changed=copy.deepcopy(base)
        changed["installation_evidence"]["commissioning_records"].append({
            "sole_active_client":"Willow","known_message_bit":1,"received":response,
            "status":"hypothetical additional grounding"})
        cases[name]=changed
    return cases,transport


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all",action="store_true")
    parser.add_argument("--input",type=Path,default=ROOT/"inputs"/"transfer-native.json")
    parser.add_argument("--out",type=Path,default=ROOT/"results"/"transfer.json")
    args=parser.parse_args()
    data=json.loads(args.input.read_text())
    if args.all:
        cases,transport=all_cases(data)
        (ROOT/"results"/"redescription-transport.json").write_text(json.dumps(transport,indent=2)+"\n")
        for name,value in cases.items():
            result=derive(value)
            (ROOT/"results"/(name+".json")).write_text(json.dumps(result,indent=2)+"\n")
            print(json.dumps({"case":name,"native_sizes":[len(result[s]["configurations"]) for s in ["staffing","telemetry"]],
                              "interpretations":len(result["interpretations"]),"policy_classes":len(result["policy_classes"]),
                              "staffing_requests":len(result["staffing"]["feasible_requests"]),
                              "robust_telemetry_requests":len(result["robust_telemetry_requests"]),
                              "relation_kinds":sorted({m["comparison"]["classification"] for m in result["interpretations"]}),
                              "full_policy_test_cost":result["full_policy_observation_plan"]["plan"]["cost"]}))
    else:
        result=derive(data)
        args.out.parent.mkdir(parents=True,exist_ok=True)
        args.out.write_text(json.dumps(result,indent=2)+"\n")
        print(args.out)


if __name__=="__main__":
    main()
