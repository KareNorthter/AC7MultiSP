"""静态核对F/A-18C三套特殊配装的挂架、弹体和有限离架通道。"""
import argparse,base64,itertools,json,re
from pathlib import Path
import numpy as np
from mod_next_source import Source,sha
from mod_next_geometry import Geometry
from split_static_mount_asset import parse_mesh


def main(args):
    if args.receipt.exists():raise ValueError('只写新静态记录')
    r=json.loads(args.runtime.read_text(encoding='utf-8'));source=Source(args.source);geo=Geometry(source)
    names=r['baseline_assets']+r['appended_assets'];cache={};triangle_sets={}
    baseline=json.loads(re.search(r'R"MSP\((.*)\)MSP"',args.baseline_header.read_text(encoding='utf-8'),re.S).group(1))
    def rack(p,k,plan):
        v=plan['variants'][k];g=p['groups'][k];key=g['rack_package'],v
        if key not in cache:
            if v<0:obj=geo.rack(p,k)
            else:
                name=names[v];doc=json.loads(Path(r['resource_jsons'][name]).read_text(encoding='utf-8-sig'))
                exp=next(e for e in doc['Exports'] if e['ObjectName']==name);lod=parse_mesh(base64.b64decode(exp['Extras']))['lods'][0]
                pts=np.array(lod['points']);tri=np.array(lod['buffers'][0]['values']).reshape(-1,3)
                tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])];obj=geo.object(pts,tri)
            cache[key]=obj
        return cache[key]
    def triangles(obj):
        if obj not in triangle_sets:
            pts,tri,_,_=geo.objects[obj];triangle_sets[obj]={tuple(sorted(tuple(v) for v in t)) for t in np.round(pts[tri],4)}
        return triangle_sets[obj]
    def inspect(p,mask,full):
        plan=p['plans'][mask];racks={k:rack(p,k,plan) for k in range(3) if plan['racks']&(1<<k)}
        pairs=list(itertools.combinations(racks,2));duplicates=[[a,b,len(triangles(racks[a])&triangles(racks[b]))] for a,b in pairs if triangles(racks[a])&triangles(racks[b])]
        row=dict(code=p['code'],mask=mask,rack_contacts=[[a,b] for a,b in pairs if geo.contact(racks[a],racks[b])],duplicate_rack_triangles=duplicates)
        if not full:return row
        objects=[(k,i,geo.weapon(p,k,k,i,plan)) for k in range(3) for i in plan['selected'][k]]
        objects += [(b['kind'],b['socket'],geo.weapon(p,b['kind'],b['pool'],b['socket'],plan)) for b in plan.get('borrowed_positions',[])]
        row['weapon_contacts']=[[a,i,b,j] for (a,i,oa),(b,j,ob) in itertools.combinations(objects,2) if geo.contact(oa,ob)]
        borrowed={(b['kind'],b['socket']):b['pool'] for b in plan.get('borrowed_positions',[])}
        row['borrowed_body_contacts']=[[k,i] for k,i,obj in objects if (k,i) in borrowed and geo.contact(obj,geo.body(p))]
        row['provider_mount_contacts']=[];row['cross_rack_weapon_contacts']=[]
        for k,i,obj in objects:
            for pool,ro in racks.items():
                if pool==k or not geo.contact(obj,ro):continue
                target='provider_mount_contacts' if borrowed.get((k,i))==pool else 'cross_rack_weapon_contacts'
                row[target].append([k,i,pool])
        row['launch_envelope_overlaps']=[];row['sampled_launch_contacts']=[]
        if p['code'] in ('f18c_s07','f18c_s11'):
            protected=1 if p['code']=='f18c_s07' else 2
            for k,i,obj in objects:
                if k!=0:continue
                pts,tri,low,high=geo.objects[obj]
                for other,j,target in objects:
                    if other==0:continue
                    _,_,lo,hi=geo.objects[target]
                    broad=bool(np.all(np.minimum(high+[20,.25,0],hi)-np.maximum(low+[-1,-.25,-10],lo)>0))
                    if broad and other==protected:row['launch_envelope_overlaps'].append([i,other,j])
                    if broad:
                        for x,z in itertools.product([0,2,4,8,12,20],[0,1,2,3,4,5,7,10]):
                            if geo.contact(geo.object(pts+[x,0,-z],tri),target):row['sampled_launch_contacts'].append([i,other,j,x,z])
        row['counts']=[len(v) for v in plan['selected']]
        for b in plan.get('borrowed_positions',[]):row['counts'][b['kind']]+=1
        row['native_socket_transforms_unchanged']='socket_transform_overrides' not in plan
        return row
    rows=[inspect(p,mask,True) for p in r['planes'] for mask in (3,5,6,7)]
    prior=[inspect(next(p for p in baseline['planes'] if p['code']==new['code']),mask,False) for new in r['planes'] for mask in (3,5,6,7)]
    record=dict(schema=1,runtime_source_sha256=sha(args.runtime),baseline_rows=prior,rows=rows,
        boundary='原包LOD0参考姿态；挂架相交及重复三角面分别核对；完整LOD索引分区资格另见资源回执。只允许借位弹体与其供位架的连接接触。有限离架包络/48组位移采样沿用上一轮边界，不等于游戏实际轨迹。',compiled=False,tests_run=False,game_verified=False)
    args.receipt.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    for row in rows:print(row['code'],row['mask'],'数量',row['counts'],'待复核',{k:row[k] for k in ('rack_contacts','duplicate_rack_triangles','weapon_contacts','borrowed_body_contacts','cross_rack_weapon_contacts','launch_envelope_overlaps','sampled_launch_contacts') if row[k]})


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('source','runtime','receipt','baseline-header'):p.add_argument('--'+name,type=Path,required=True)
    main(p.parse_args())
