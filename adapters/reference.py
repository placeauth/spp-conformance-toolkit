"""Optional baseline adapter for a checked-out upstream reference evaluator."""
import argparse
import copy
import json
import os
import sys
from pathlib import Path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('upstream',type=Path); parser.add_argument('inputs',type=Path); parser.add_argument('results',type=Path)
    args=parser.parse_args(); upstream=args.upstream.resolve()
    os.environ['SPP_SCHEMA_DIR']=str(upstream/'schema')
    sys.path.insert(0,str(upstream/'reference/policy-server/src'))
    from spp.evaluator import PolicyError,evaluate,validate_policy
    inputs=json.loads(args.inputs.read_text(encoding='utf-8')); results={}
    for case in inputs['cases']:
        request=copy.deepcopy(case['request'])
        # These are explicitly preverified synthetic grants at the core boundary.
        # Never convert arbitrary caller-provided authorization strings into grants.
        request['context'].pop('authorizations',None)
        if case['verified_authorizations']:request['context']['authorizations']=case['verified_authorizations']
        try:
            validate_policy(case['policy']); results[case['id']]=evaluate(case['policy'],request)
        except PolicyError:results[case['id']]={'rejected':True}
    args.results.write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()
