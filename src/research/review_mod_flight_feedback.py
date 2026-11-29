"""飞行反馈专项：固定弹体、吊舱容积、贴翼支撑及有限离架通道；不运行游戏。"""
import argparse,base64,itertools,json
from pathlib import Path
import numpy as np
from mod_next_source import Source,sha
from mod_next_geometry import Geometry,location
from split_static_mount_asset import parse_mesh
from review_mod_visual_feedback import components


def main(args):
    if args.receipt.exists():raise ValueError('只写新专项记录')
    r=json.loads(args.runtime.read_text(encoding='utf-8'));source=Source(args.source);geo=Geometry(source);names=r['baseline_assets']+r['appended_assets'];rack_cache={};rows=[]
    def rack(p,k,plan):
        variant=plan['variants'][k];g=p['groups'][k];key=p['code'],k,variant
        if key not in rack_cache:
            if variant<0:doc=source.load(p['source_code'],g['rack_package']);name=g['rack']
            else:name=names[variant];doc=json.loads(Path(r['resource_jsons'][name]).read_text(encoding='utf-8-sig'))
            exp=next(e for e in doc['Exports'] if e['ObjectName'].casefold()==name.casefold());lod=parse_mesh(base64.b64decode(exp['Extras']))['lods'][0]
            pts=np.array(lod['points']);tri=np.array(lod['buffers'][0]['values']).reshape(-1,3);tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]
            if p['native_code'].startswith('su25'):tri=tri[np.all(np.abs(pts[tri,1])>10,axis=1)] # 不把共用两面标记当实体。
            rack_cache[key]=geo.object(pts,tri) if len(tri) else None
        return rack_cache[key]
    def overlap(a,b):
        points,indices,_,_=geo.objects[a];_,_,low,high=geo.objects[b];tri=points[indices]
        return bool(np.any(np.all(np.minimum(tri.max(1),high)-np.maximum(tri.min(1),low)>1e-5,axis=1)))
    su=next(p for p in r['planes'] if p['code']=='su25a');bp,bi,_,_=geo.objects[geo.body(su)];pods=[]
    for ids in components(bp,bi):
        pts=bp[np.unique(bi[ids])];lo=pts.min(0);hi=pts.max(0)
        if len(ids)==551 and min(abs(lo[1]),abs(hi[1]))>18 and max(abs(lo[1]),abs(hi[1]))<23:pods.append(geo.object(pts,bi[ids]))
    if len(pods)!=2:raise ValueError('Su-25TM1固定机炮吊舱完整部件未核定')
    fp=next(p for p in r['planes'] if p['code']=='f18c_s08');fixed_rack=rack(fp,0,fp['plans'][3]);points,indices,_,_=geo.objects[fixed_rack];target_pods=[]
    for ids in components(points,indices):
        pts=points[np.unique(indices[ids])]
        if len(ids) in (850,556) and np.max(np.abs(pts[:,1]))<16:target_pods.append(geo.object(pts,indices[ids]))
    if len(target_pods)!=2:raise ValueError('F/A-18C瞄准吊舱完整部件未核定')
    for p in r['planes']:
        if p.get('models_disabled'):continue
        for mask in (3,5,6,7):
            plan=p['plans'][mask];objects=[]
            for k,inds in enumerate(plan['selected']):
                if not mask&(1<<k):continue
                if p['groups'][k]['fixed']:
                    obj=rack(p,k,plan)
                    if obj:objects.append((k,-1,obj))
                else:
                    for i in inds:objects.append((k,i,geo.weapon(p,k,k,i,plan)))
            for b in plan.get('borrowed_positions',[]):objects.append((b['kind'],b['socket'],geo.weapon(p,b['kind'],b['pool'],b['socket'],plan)))
            racks={k:rack(p,k,plan) for k in range(3) if plan['racks']&(1<<k)}
            contacts=[[k,i,other] for k,i,obj in objects for other,ro in racks.items() if ro and other!=k and geo.contact(obj,ro)]
            borrowed_mounts={(b['kind'],b['socket'],b['pool']) for b in plan.get('borrowed_positions',[])}
            inherited={(b['kind'],b['socket'],b['pool']) for change in r['plan_overrides'] if change['code']==p['code'] for b in change['expected'].get('borrowed_positions',[])}
            mount_contacts=[v for v in contacts if tuple(v) in borrowed_mounts and tuple(v) in inherited]
            cross_racks=[v for v in contacts if v not in mount_contacts]
            fixed_hits=[[k,i,n] for k,i,obj in objects for n,pod in enumerate(pods) if p['code']=='su25a' and overlap(obj,pod)]
            targeting_hits=[[k,i,n] for k,i,obj in objects for n,pod in enumerate(target_pods) if p['code']=='f18c_s08' and plan['racks']&1 and overlap(obj,pod)]
            launch=[];sampled=[]
            if p['code'] in ('f18c_s07','f18c_s11'):
                for k,i,obj in objects:
                    if k!=0:continue
                    points,tri,low,high=geo.objects[obj]
                    for other,j,target in objects:
                        if other==0:continue
                        _,_,lo,hi=geo.objects[target]
                        envelope_low=low+[-1,-.25,-10];envelope_high=high+[20,.25,0]
                        broad=bool(np.all(np.minimum(envelope_high,hi)-np.maximum(envelope_low,lo)>0))
                        if broad and other==(1 if p['code']=='f18c_s07' else 2):launch.append([i,other,j])
                        if broad:
                            for z in [0,1,2,3,4,5,7,10]:
                                for x in [0,2,4,8,12,20]:
                                    if geo.contact(geo.object(points+[x,0,-z],tri),target):sampled.append([i,other,j,x,z])
            row=dict(code=p['code'],mask=mask,counts=[len(v) for v in plan['selected']],borrowed=plan.get('borrowed_positions',[]),cross_rack_contacts=cross_racks,inherited_provider_mount_contacts=mount_contacts,fixed_gunpod_volume_overlaps=fixed_hits,targeting_pod_volume_overlaps=targeting_hits,requested_launch_envelope_overlaps=launch,sampled_launch_contacts=sampled)
            rows.append(row)
            if cross_racks or fixed_hits or targeting_hits or launch or sampled:print('待复核',p['code'],mask,'rack',cross_racks,'pod',fixed_hits+targeting_hits,'launch',launch,'sampled',sampled[:5])
    active=[]
    for p in r['planes']:
        if p['native_code']!='active':continue
        for mask in (5,7):
            plan=p['plans'][mask];ro=rack(p,2,plan);contact=geo.contact(ro,geo.body(p));weapon_body=[i for i in plan['selected'][2] if geo.contact(geo.weapon(p,2,2,i,plan),geo.body(p))]
            active.append(dict(code=p['code'],mask=mask,rack_touches_wing=contact,weapon_body_contacts=weapon_body,
                native_sockets_unchanged='socket_transform_overrides' not in plan,mgp_indices=plan['selected'][0],lagm_indices=plan['selected'][2]))
    fck=[]
    for p in r['planes']:
        if p['code']!='fck1':continue
        for k in (1,2):
            plan=p['plans'][7];obj=rack(p,k,plan);pts,tri,_,_=geo.objects[obj]
            fck.append(dict(pool=k,remaining_triangles_at_qaam_tips=int(np.sum(np.any(np.abs(pts[tri,1])>31,axis=1)))))
    result=dict(schema=1,runtime_source_sha256=sha(args.runtime),rows=rows,active_support=active,fck_fixed_qaam=fck,
        su25_fixed_pods=[dict(bounds=[geo.objects[o][2].tolist(),geo.objects[o][3].tolist()],triangles=len(geo.objects[o][1])) for o in pods],
        disabled_profiles=r['disabled_profiles'],boundary='参考姿态LOD0；机炮吊舱按完整紧包围容积，非仅表面相交；AA离架包络为前移[-1,20]/下移[0,10]、侧向0.25余量，离散三角面补核不等于游戏轨迹。贴翼接触只允许支撑架，不允许弹体碰机身。',compiled=False,tests_run=False,game_verified=False)
    args.receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('专项记录',len(rows),'混挂；ACTIVE支撑',active,'固定QAAM',fck)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('source','runtime','receipt'):p.add_argument('--'+name,type=Path,required=True)
    main(p.parse_args())
