#!/usr/bin/env python3
"""Evaluate either native operation using the proved four-state action; no oracle."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def calculate(operation: str, args: list[str]) -> dict:
    data=json.loads((HERE/'action_data.json').read_text())
    actions={x:tuple(p) for x,p in data['right_actions'].items()}
    decode={p:x for x,p in actions.items()}
    if len(decode)!=12:
        raise ValueError('The saved action does not distinguish all twelve native elements.')
    if any(x not in actions for x in args):
        raise ValueError('Unknown native identifier.')
    if operation=='compose' and len(args)==2:
        x,y=args
        result=tuple(actions[y][actions[x][i]] for i in range(4))
        traces=[[i,actions[x][i],result[i]] for i in range(4)]
    elif operation=='inverse' and len(args)==1:
        result=tuple(actions[args[0]].index(i) for i in range(4))
        traces=[[i,result[i]] for i in range(4)]
    else:
        raise ValueError('compose requires two identifiers; inverse requires one.')
    if result not in decode:
        raise ValueError('The requested action result has no saved native label.')
    return {'operation':operation,'args':args,'value':decode[result],
            'row_destinations':list(result),'row_traces':traces,'native_queries':0}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation',choices=['compose','inverse'])
    parser.add_argument('identifiers',nargs='+')
    args=parser.parse_args()
    try:
        print(json.dumps(calculate(args.operation,args.identifiers),indent=2))
    except ValueError as error:
        parser.error(str(error))


if __name__=='__main__':
    main()
