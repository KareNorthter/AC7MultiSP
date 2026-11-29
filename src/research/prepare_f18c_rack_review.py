"""准备F/A-18C原生挂架去重的完整资源输入，不编译。"""
import argparse,hashlib,json,re
from copy import deepcopy
from pathlib import Path
from mod_f18c_rack_runtime_data import revise
from refine_mod_sukhoi_layouts import ROOT,append_resources,save_resources,sha
from prepare_mod_next_mounts import safe_boxes


def main(args):
    if args.output.exists() or args.receipt.exists() or not args.output.resolve().is_relative_to(ROOT/'Temp/tasks'):raise ValueError('只写任务Temp的新输出')
    baseline=json.loads(re.search(r'R"MSP\((.*)\)MSP"',args.baseline_header.read_text(encoding='utf-8'),re.S).group(1))
    if len(baseline['assets'])!=233 or len(baseline['planes'])!=93:raise ValueError('必须接续233资源基线')
    prior=json.loads((ROOT/'evidence/mod-flight-feedback-runtime-20261106.json').read_text(encoding='utf-8'));planes,recipes=revise(baseline)
    manifest=json.loads((args.source/'manifest.json').read_text(encoding='utf-8'));safe=[]
    for code,k,label,boxes in recipes:
        p=next(p for p in planes if p['code']==code);row,=[r for r in manifest if r['code']==p['source_code'] and r['package']==p['groups'][k]['rack_package']]
        safe.append((code,k,label,safe_boxes(Path(row['json']),boxes)))
    record=dict(schema=1,status='source_and_resources_candidate_not_compiled',baseline_assets=baseline['assets'],
        baseline_sha256=hashlib.sha256(json.dumps(baseline,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        planes=planes,appended_assets=[],resource_reports=[],resource_audits=[],collision_preservation=[],resource_jsons=deepcopy(prior['resource_jsons']),
        source_manifest_sha256=sha(args.source/'manifest.json'),plan_overrides=[],compiled=False,tests_run=False,installed=False,game_verified=False)
    args.output.mkdir(parents=True);assets,variants,sources=append_resources(record,args.source,args.tools,args.output,safe,'rack3')
    for p in planes:
        for plan in p['plans'][1:]:plan['variants']=[variants[tuple(v)] if isinstance(v,tuple) else v for v in plan['variants']]
        old=next(x for x in baseline['planes'] if x['code']==p['code'])
        for mask in range(1,8):
            if old['plans'][mask]!=p['plans'][mask]:record['plan_overrides'].append(dict(code=p['code'],mask=mask,expected=deepcopy(old['plans'][mask]),replacement=deepcopy(p['plans'][mask])))
    for name in record['appended_assets']:record['resource_jsons'][name]=str((args.output/name/'cooked-audit'/(name+'.json')).resolve())
    save_resources(record,assets,sources,Path(prior['resources']),args.output,args.receipt)
    args.receipt.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('F/A-18C挂架去重输入：',len(assets),'资源；',len(record['plan_overrides']),'项变更；未编译。')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('source','tools','output','receipt','baseline-header'):p.add_argument('--'+name,type=Path,required=True)
    main(p.parse_args())
