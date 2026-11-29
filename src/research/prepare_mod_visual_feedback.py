"""F-15M扩充8AGM、F-CK-1C混挂去油箱、F-8E撤除接入；不编译或操作游戏。"""
import argparse,hashlib,json,re
from copy import deepcopy
from pathlib import Path
from refine_mod_sukhoi_layouts import ROOT,append_resources,save_resources,sha
from prepare_mod_next_mounts import safe_boxes


def main(args):
    if args.output.exists() or args.receipt.exists() or not args.output.resolve().is_relative_to(ROOT/'Temp/tasks'):
        raise ValueError('只写任务Temp的新目录与新记录')
    header=(args.baseline_header or ROOT/'src/mount_expansion_data.hpp').read_text(encoding='utf-8')
    baseline=json.loads(re.search(r'R"MSP\((.*)\)MSP"',header,re.S).group(1))
    if len(baseline['planes'])!=93 or len(baseline['assets'])!=202:raise ValueError('必须接续MKM避让后的93套/202资源')
    codes=['f15n2','f15n2_s01','f15n2_s08','fck1','fck1_s01','f08e','f08e_s01']
    planes=deepcopy([p for p in baseline['planes'] if p['code'] in codes])
    if [p['code'] for p in planes]!=codes:raise ValueError('准确布局次序改变')
    manifest=json.loads((args.source/'manifest.json').read_text(encoding='utf-8'));fck=next(p for p in planes if p['code']=='fck1')
    raw_boxes=[
        [[-10000,-10000,-10000,10000,-30,10000],[-10000,30,-10000,10000,10000,10000]],
        [[-10000,-10,-10000,10000,10,10000],[-10000,-10000,-10000,10000,-30,10000],[-10000,30,-10000,10000,10000,10000]],
        [[-10000,-10000,-10000,10000,-10,10000],[-10000,10,-10000,10000,10000,10000]],
    ]
    recipes=[]
    for k,boxes in enumerate(raw_boxes):
        row,=[r for r in manifest if r['code']=='fck1' and r['package']==fck['groups'][k]['rack_package']]
        recipes.append(('fck1',k,'no_tank_p'+str(k),safe_boxes(Path(row['json']),boxes)))
    # 原包三组共有的前部固定结构保留；只分区会与其他SP接触的闲置导轨。
    recipes.extend([
        ('f15n2',2,'agm_front',[[30,-10000,-10000,10000,10000,10000]]),
        ('f15n2_s08',0,'hvaa_no_wing',[[-10000,-25,-10000,10000,25,10000]]),
        ('f15n2_s08',1,'hcaa_wing_no_belly',[[-10000,-14.5,-10000,10000,14.5,10000],[-10000,-10000,-10000,10000,-25,10000],[-10000,25,-10000,10000,10000,10000]]),
        ('f15n2_s08',2,'agm_wing_front',[[40,-10000,-10000,10000,10000,10000],[-10000,-10000,-10000,10000,-25,10000],[-10000,25,-10000,10000,10000,10000]]),
        ('f15n2_s08',2,'agm_body',[[-10000,-25,-10000,10000,25,10000]]),
        ('f15n2_s08',2,'agm_front',[[40,-25,-10000,10000,25,10000]]),
    ])
    prior=json.loads((ROOT/'evidence/su30mkm-gpb-clearance-runtime-20261105.json').read_text(encoding='utf-8'))
    record=dict(schema=1,status='source_and_resources_prepared_not_compiled',baseline_assets=baseline['assets'],
        baseline_sha256=hashlib.sha256(json.dumps(baseline,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        planes=planes,appended_assets=[],resource_reports=[],resource_audits=[],collision_preservation=[],
        resource_jsons=deepcopy(prior['resource_jsons']),source_manifest_sha256=sha(args.source/'manifest.json'),
        plan_overrides=[],disabled_profiles=['f08e','f08e_s01'],compiled=False,tests_run=False,installed=False,game_verified=False)
    args.output.mkdir(parents=True)
    assets,variants,sources=append_resources(record,args.source,args.tools,args.output,recipes,'feedback1')
    for name in record['appended_assets']:record['resource_jsons'][name]=str((args.output/name/'cooked-audit'/(name+'.json')).resolve())
    for p in planes:
        if p['native_code']=='f15n2':
            beast=p['code']=='f15n2_s08'
            selected={
                5:[[3,5],[],[0,2,1,4,3,5,7,6,9,8,10,12]],
                6:[[],[0,6,2,3],[7,6,9,8,10,12,11,14,13,15,17,16,19,18]],
                7:[[3,5],[0,6,2,3],[7,6,9,8,10,12]],
            } if beast else {
                5:[[2,3],[],[0,1,2,3,4,5]],
                6:[[],[3,2,4,5],[0,1,2,3,4,5]],
                7:[[2,3],[4,5],[0,1,2,3,4,5]],
            }
            masks=(5,6,7)
        elif p['native_code']=='fck1':masks=(3,5,6,7)
        else:
            p['models_disabled']=True
            p['models_disabled_reason']='作者确认三种SP导弹模型相同，撤除多SP模型接入；保留旧方案与资源作为研究'
            continue
        for mask in masks:
            old=deepcopy(p['plans'][mask]);new=deepcopy(old)
            if p['native_code']=='f15n2':
                new['selected']=selected[mask]
                if beast or mask==6:new['variants']=[-1,-1,-1]
                if beast:
                    new['variants'][0]=variants['f15n2_s08','hvaa_no_wing'] if mask&1 else -1
                    new['variants'][1]=variants['f15n2_s08','hcaa_wing_no_belly'] if mask&2 else -1
                    new['variants'][2]=variants['f15n2_s08',{5:'agm_wing_front',6:'agm_body',7:'agm_front'}[mask]]
                else:new['variants'][2]=variants['f15n2','agm_front']
            else:new['variants']=[variants['fck1','no_tank_p'+str(k)] if mask&(1<<k) else -1 for k in range(3)]
            p['plans'][mask]=new
            record['plan_overrides'].append(dict(code=p['code'],mask=mask,expected=old,replacement=deepcopy(new)))
    save_resources(record,assets,sources,Path(prior['resources']),args.output,args.receipt)
    print('三项反馈源码/资源准备：',len(assets),'资源/',len(assets)*2,'成员，旧202资源保留；未编译或安装。')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('source','tools','output','receipt'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--baseline-header',type=Path,help='可传从ba70cee恢复到Temp的202资源生成表')
    main(parser.parse_args())
