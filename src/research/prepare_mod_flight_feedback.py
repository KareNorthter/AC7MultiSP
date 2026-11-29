"""准备2026-11-06多机飞行反馈的准确布局与完整资源输入，不编译或操作游戏。"""
import argparse,hashlib,json,re
from copy import deepcopy
from pathlib import Path
from mod_flight_feedback_layouts import revise
from refine_mod_sukhoi_layouts import ROOT,append_resources,save_resources,sha
from prepare_mod_next_mounts import safe_boxes


def main(args):
    if args.output.exists() or args.receipt.exists() or not args.output.resolve().is_relative_to(ROOT/'Temp/tasks'):raise ValueError('只写任务Temp的新输出')
    header=(args.baseline_header or ROOT/'src/mount_expansion_data.hpp').read_text(encoding='utf-8')
    baseline=json.loads(re.search(r'R"MSP\((.*)\)MSP"',header,re.S).group(1))
    if len(baseline['assets'])!=217 or len(baseline['planes'])!=93:raise ValueError('必须接续J-15T静态承载后的217资源基线')
    planes,recipes=revise(baseline);prior=json.loads((ROOT/'evidence/su25tm-review-runtime-20261105.json').read_text(encoding='utf-8'));manifest=json.loads((args.source/'manifest.json').read_text(encoding='utf-8'))
    safe=[]
    for code,k,label,boxes in recipes:
        p=next(p for p in planes if p['code']==code);row,=[r for r in manifest if r['code']==p['source_code'] and r['package']==p['groups'][k]['rack_package']]
        safe.append((code,k,label,safe_boxes(Path(row['json']),boxes)))
    record=dict(schema=1,status='source_and_resources_candidate_not_compiled',baseline_assets=baseline['assets'],
        baseline_sha256=hashlib.sha256(json.dumps(baseline,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        planes=planes,appended_assets=[],resource_reports=[],resource_audits=[],collision_preservation=[],resource_jsons=deepcopy(prior['resource_jsons']),
        source_manifest_sha256=sha(args.source/'manifest.json'),plan_overrides=[],disabled_profiles=[],compiled=False,tests_run=False,installed=False,game_verified=False)
    args.output.mkdir(parents=True);assets,variants,sources=append_resources(record,args.source,args.tools,args.output,safe,'flight2')
    for p in planes:
        for plan in p['plans'][1:]:
            plan['variants']=[variants[tuple(v)] if isinstance(v,tuple) else v for v in plan['variants']]
    for name in record['appended_assets']:record['resource_jsons'][name]=str((args.output/name/'cooked-audit'/(name+'.json')).resolve())
    for proof in record['collision_preservation']:
        if proof['asset']=='MSP_mod_active_lagm_right_native_flight2':proof['casefold_names']=True
    record['native_side_active']=dict(masks=[5,7],mgp_socket=0,lagm_socket=1,policy='左侧完整MGP、右侧原生LAGM；不移点、不加高架、不增加姿态刷新')
    for p in planes:
        old=next(x for x in baseline['planes'] if x['code']==p['code'])
        for mask in range(1,8):
            if old['plans'][mask]!=p['plans'][mask]:record['plan_overrides'].append(dict(code=p['code'],mask=mask,expected=deepcopy(old['plans'][mask]),replacement=deepcopy(p['plans'][mask])))
    for original in baseline['planes']:
        if original.get('native_code')!='f18b3':continue
        p=deepcopy(original);p['models_disabled']=True;p['models_disabled_reason']='作者要求封存F/A-18E Block III多SP模型方案，保留既有计划/资源及恢复锚'
        record['planes'].append(p);record['disabled_profiles'].append(p['code'])
    save_resources(record,assets,sources,Path(prior['resources']),args.output,args.receipt)
    args.receipt.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('飞行反馈候选：',len(assets),'资源；调整',len(record['plan_overrides']),'项混挂；封存',len(record['disabled_profiles']),'个Block III记录槽；未编译。')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('source','tools','output','receipt'):p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--baseline-header',type=Path)
    main(p.parse_args())
