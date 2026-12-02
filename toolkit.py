"""Offline, evaluator-independent SPP 0.1 fixture exchange and reporting."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT=Path(__file__).resolve().parent
UPSTREAM='4eb3aa9687211ba59921940d4a2ea097b6ff92b6'

def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))

def write(p,value):
    Path(p).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

def schemas():
    docs={name:read(ROOT/'schema'/f'{name}.schema.json') for name in ('policy','request','decision')}
    registry=Registry().with_resources((doc['$id'],Resource.from_contents(doc)) for doc in docs.values())
    return {name:Draft202012Validator(doc,registry=registry,format_checker=FormatChecker()) for name,doc in docs.items()}

def cases():
    base=read(ROOT/'fixtures/policy.json'); suite=read(ROOT/'fixtures/cases.json')
    validators=schemas(); validators['policy'].validate(base)
    result=[]
    for c in suite['cases']:
        policy=copy.deepcopy(base)
        if c.get('policy_variant')=='cycle':
            next(s for s in policy['spaces'] if s['id']=='lobby')['parent']='annex/opaque'
        request={'spp_version':c.get('version','0.1'),'request_id':'spp-fixture:'+c['id'],'actor':c.get('actor',{'id':'fixture:robot','type':'delivery_robot'}),'space':c['space'],'action':{'family':c['family'],'name':c['name']},'context':c.get('context',{})}
        if not c['expected'].get('rejected'):
            validators['request'].validate(request); validators['policy'].validate(policy)
        result.append({'id':c['id'],'section':c['section'],'policy':policy,'request':request,'verified_authorizations':c.get('verified_authorizations',[]),'expected':c['expected']})
    return suite['suite_version'],result

def digest_cases(items):
    return hashlib.sha256(json.dumps(items,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def compare(items,responses):
    validator=schemas()['decision']; seen=set(); report=[]
    known={c['id'] for c in items}
    if not isinstance(responses,dict):raise ValueError('Results must be a JSON object keyed by case ID')
    if set(responses)-known:raise ValueError('Unexpected result case IDs: '+', '.join(sorted(set(responses)-known)))
    for item in items:
        actual=responses.get(item['id']); expected=item['expected']; errors=[]
        if actual is None:errors.append('Missing result')
        elif not isinstance(actual,dict):errors.append('Result must be an object')
        elif expected.get('rejected'):
            if actual!={'rejected':True}:errors.append('Expected explicit rejection, not a decision')
        else:
            errors.extend(e.message for e in validator.iter_errors(actual))
            for key,value in expected.items():
                if actual.get(key)!=value or (key not in actual and value is None):errors.append(f'{key}: expected {value!r}, received {actual.get(key)!r}')
            for key,value in {'request_id':item['request']['request_id'],'policy_id':item['policy']['policy_id'],'policy_version':item['policy']['policy_version']}.items():
                if actual.get(key)!=value:errors.append(f'{key}: incorrect binding')
            decision_id=actual.get('decision_id')
            if isinstance(decision_id,str):
                if decision_id in seen:errors.append('Decision ID reused')
                seen.add(decision_id)
        report.append({'id':item['id'],'section':item['section'],'status':'fail' if errors else 'pass','errors':errors})
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__); subs=parser.add_subparsers(dest='command',required=True)
    a=subs.add_parser('export'); a.add_argument('output')
    b=subs.add_parser('check'); b.add_argument('results'); b.add_argument('--implementation',required=True); b.add_argument('--report',required=True)
    args=parser.parse_args(); version,items=cases(); digest=digest_cases(items)
    if args.command=='export':
        write(args.output,{'suite_version':version,'upstream_commit':UPSTREAM,'suite_sha256':digest,'cases':[{k:v for k,v in c.items() if k!='expected'} for c in items]}); print(f'Exported {len(items)} cases');return 0
    results=compare(items,read(args.results)); passed=sum(r['status']=='pass' for r in results)
    write(args.report,{'suite_version':version,'upstream_commit':UPSTREAM,'suite_sha256':digest,'implementation':args.implementation,'scope':'offline evaluator subset; not certification','total':len(results),'passed':passed,'failed':len(results)-passed,'results':results})
    print(f'{passed}/{len(results)} cases passed');return int(passed!=len(results))

if __name__=='__main__':raise SystemExit(main())
