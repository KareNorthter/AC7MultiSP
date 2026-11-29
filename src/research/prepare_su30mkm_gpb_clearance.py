"""按作者反馈避让Damocles；准备两份翼下挂架及完整输入，不编译或操作游戏。"""
import argparse,hashlib,json,re
from copy import deepcopy
from pathlib import Path
from refine_mod_sukhoi_layouts import ROOT,append_resources,save_resources,sha
from prepare_mod_next_mounts import safe_boxes
from mod_next_geometry import boxes_for


def main(args):
    if args.output.exists() or args.receipt.exists():raise ValueError('只写任务Temp的新目录与新记录')
    if not args.output.resolve().is_relative_to(ROOT/'Temp/tasks'):raise ValueError('资源副本只写任务Temp')
    header=(args.baseline_header or ROOT/'src/mount_expansion_data.hpp').read_text(encoding='utf-8')
    baseline=json.loads(re.search(r'R"MSP\((.*)\)MSP"',header,re.S).group(1))
    if len(baseline['planes'])!=93 or len(baseline['assets'])!=200:raise ValueError('必须接续93套/200资源')
    prior=json.loads((ROOT/'evidence/mod-next-runtime-source-20261105.json').read_text(encoding='utf-8'))
    planes=deepcopy([p for p in baseline['planes'] if p.get('native_code')=='su30mkm'])
    if [p['code'] for p in planes]!=['su30mkm','su30mkm_s01']:raise ValueError('MKM准确布局改变')
    manifest=json.loads((args.source/'manifest.json').read_text(encoding='utf-8'))
    row,=[r for r in manifest if r['code']=='su30mkm' and r['package']==planes[0]['groups'][0]['rack_package']]
    record=dict(schema=1,status='source_and_resources_prepared_not_compiled',baseline_assets=baseline['assets'],
        baseline_sha256=hashlib.sha256(json.dumps(baseline,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        planes=planes,appended_assets=[],resource_reports=[],resource_audits=[],collision_preservation=[],
        resource_jsons=deepcopy(prior['resource_jsons']),source_manifest_sha256=sha(args.source/'manifest.json'),
        request='Su-30MKM带GPB时保留Damocles，机腹不放导弹或导弹挂架；美观、左右协调优先',
        plan_overrides=[],compiled=False,tests_run=False,installed=False,game_verified=False)
    recipes=[('su30mkm',0,label,safe_boxes(Path(row['json']),boxes_for(planes[0]['groups'][0],indices)))
        for label,indices in [('aam_wing_with_gpb',[0,1,2,3]),('aam_tips_with_gpb',[0,1])]]
    args.output.mkdir(parents=True)
    assets,variants,sources=append_resources(record,args.source,args.tools,args.output,recipes,'gpb1')
    for name in record['appended_assets']:record['resource_jsons'][name]=str((args.output/name/'cooked-audit'/(name+'.json')).resolve())
    for plane in planes:
        for mask in (5,7):
            old=deepcopy(plane['plans'][mask]);new=deepcopy(old)
            new['selected'][0]=[0,1,2,3] if mask==5 else [0,1]
            new['selected'][2]=[2,3]
            new['variants'][0]=variants['su30mkm','aam_wing_with_gpb' if mask==5 else 'aam_tips_with_gpb']
            plane['plans'][mask]=new
            record['plan_overrides'].append(dict(code=plane['code'],mask=mask,expected=old,replacement=deepcopy(new)))
    save_resources(record,assets,sources,Path(prior['resources']),args.output,args.receipt)
    print('MKM翼下避让方案及完整输入已准备：202资源/404成员；未编译、打包或安装。')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('source','tools','output','receipt'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--baseline-header',type=Path,help='可传从ff1432f恢复到Temp的原200资源生成表')
    main(parser.parse_args())
