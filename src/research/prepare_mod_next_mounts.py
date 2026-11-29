"""第二批独立七组合及完整派生输入；不编译、打包、安装或操作游戏。"""
import argparse,hashlib,json
from pathlib import Path
from refine_mod_sukhoi_layouts import ROOT,append_resources,save_resources,sha
from split_static_mount_asset import load_mesh,split_geometry

def safe_boxes(path,boxes):
    """将分区线放到全部LOD共同空隙，保留原索引外的全部字节。"""
    _,_,raw,mesh=load_mesh(path);intervals=[]
    for lod in mesh['lods']:
        for buffer in lod['buffers']:
            values=buffer['values'];step=buffer['group']
            for i in range(0,len(values),step):
                ys=[lod['points'][v][1] for v in values[i:i+step]];intervals.append((min(ys),max(ys)))
    merged=[]
    for lo,hi in sorted(intervals):
        if merged and lo<=merged[-1][1]+1e-5:merged[-1][1]=max(merged[-1][1],hi)
        else:merged.append([lo,hi])
    gaps=[(a[1]+b[0])/2 for a,b in zip(merged,merged[1:]) if b[0]-a[1]>1e-4]
    result=[]
    for box in boxes:
        b=list(box)
        for axis in (1,4):
            if abs(b[axis])<9999:
                if not gaps:raise ValueError('载体在侧向连续，不能切割：'+path.stem)
                proposed=min(gaps,key=lambda x:abs(x-b[axis]))
                if abs(proposed-b[axis])>4:raise ValueError('挂架空隙偏离选位：'+path.stem)
                b[axis]=proposed
        result.append(b)
    split_geometry(raw,mesh,result)
    return result

def main(args):
    if args.output.exists() or args.receipt.exists():raise ValueError('只写新目录和新回执')
    from build_runtime_mount_data import build
    baseline=build(include_next=False)
    if len(baseline['planes'])!=46 or len(baseline['assets'])!=139:raise ValueError('第二批必须接续46布局/139资源')
    if getattr(args,'reuse_runtime',None):
        record=json.loads(args.reuse_runtime.read_text(encoding='utf-8'))
        if record['baseline_assets']!=baseline['assets'] or record['source_manifest_sha256']!=sha(args.source/'manifest.json') or len(record['planes'])!=47 or len(record['appended_assets'])!=60:
            raise ValueError('对称调整必须接续已核47布局/60份第二批资源')
        prior=Path(record['resources']);assets=record['baseline_assets']+record['appended_assets'];sources={n:prior for n in record['appended_assets']}
        record['resource_jsons']={n:str((prior.parent/n/'cooked-audit'/(n+'.json')).resolve()) for n in record['appended_assets']}
        for report in record['resource_reports']:
            for suffix,value in report['encoded_hashes'].items():
                if sha(prior/(report['recipe']['name']+suffix))!=value:raise ValueError('已核资源字节改变')
        args.output.mkdir(parents=True)
        from mod_next_symmetry import prepare
        assets,sources=prepare(record,args.source,args.tools_root,args.output,assets,sources)
        save_resources(record,assets,sources,prior,args.output,args.receipt)
        return
    planes=json.loads(args.layouts.read_text(encoding='utf-8'))
    manifest=json.loads((args.source/'manifest.json').read_text(encoding='utf-8'))
    recipes=[];uses=[];seen={}
    notes=[]
    for p in planes:
        for mask,plan in enumerate(p['plans'][1:],1):
            for key,boxes in plan.pop('partition_boxes',{}).items():
                pool=int(key);group=p['groups'][pool]
                row,=[r for r in manifest if r['code']==p['source_code'] and r['package']==group['rack_package']]
                try:boxes=safe_boxes(Path(row['json']),boxes)
                except ValueError as error:
                    if group['gun_pod']:raise
                    notes.append(dict(code=p['code'],mask=mask,pool=pool,policy='保留完整承载架，不截断共用结构',reason=str(error)));continue
                signature=group['rack_package'],json.dumps(boxes)
                if signature not in seen:
                    label='p'+str(pool)+'_'+hashlib.sha256(repr(signature).encode()).hexdigest()[:8]
                    seen[signature]=p['code'],label;recipes.append((p['code'],pool,label,boxes))
                uses.append((p['code'],mask,pool,seen[signature]))
    old=json.loads((ROOT/'evidence/mount-feedback-runtime-source-20261104.json').read_text(encoding='utf-8'))
    record=dict(schema=1,status='runtime_source_candidate_not_compiled',baseline_assets=baseline['assets'],
        baseline_sha256=hashlib.sha256(json.dumps(baseline,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        planes=planes,appended_assets=[],resource_reports=[],resource_audits=[],collision_preservation=[],
        source_manifest_sha256=sha(args.source/'manifest.json'),resources=old['resources'],carrier_notes=notes,
        compiled=False,tests_run=False,installed=False,game_verified=False)
    args.output.mkdir(parents=True)
    assets,variants,sources=append_resources(record,args.source,args.tools_root,args.output,recipes,'n2')
    by_code={p['code']:p for p in planes}
    for code,mask,pool,key in uses:by_code[code]['plans'][mask]['variants'][pool]=variants[key]
    from mod_next_symmetry import prepare
    assets,sources=prepare(record,args.source,args.tools_root,args.output,assets,sources)
    save_resources(record,assets,sources,Path(old['resources']),args.output,args.receipt)
    print('第二批完整输入',len(planes),'布局',len(assets),'资源',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('source','layouts','output','receipt','tools-root'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--reuse-runtime',type=Path)
    main(parser.parse_args())
