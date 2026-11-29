"""静态专项：F-15M后腹HVAA/扩充8AGM、F-CK-1C完整油箱移除及F-8E撤除。"""
import argparse,base64,itertools,json
from pathlib import Path
import numpy as np
from mod_next_source import Source,sha
from mod_next_geometry import Geometry,location
from split_static_mount_asset import parse_mesh


def components(points,triangles):
    _,inverse=np.unique(np.round(points,4),axis=0,return_inverse=True);parent=list(range(max(inverse)+1))
    def find(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for a,b,c in inverse[triangles]:parent[find(b)]=find(a);parent[find(c)]=find(a)
    result={}
    for i,t in enumerate(triangles):result.setdefault(find(inverse[t[0]]),[]).append(i)
    return list(result.values())


def main(args):
    if args.receipt.exists():raise ValueError('只写新专项记录')
    r=json.loads(args.runtime.read_text(encoding='utf-8'));source=Source(args.source);geo=Geometry(source);f15=[];tanks=[];racks={}
    def rack(p,k,plan):
        variant=plan['variants'][k]
        if variant<0:return geo.rack(p,k)
        if variant not in racks:
            name=(r['baseline_assets']+r['appended_assets'])[variant]
            d=json.loads(Path(r['resource_jsons'][name]).read_text(encoding='utf-8-sig'));e=next(e for e in d['Exports'] if e['ObjectName']==name)
            lod=parse_mesh(base64.b64decode(e['Extras']))['lods'][0];tri=np.array(lod['buffers'][0]['values']).reshape(-1,3)
            tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]
            racks[variant]=geo.object(np.array(lod['points']),tri)
        return racks[variant]
    for p in r['planes']:
        if p['native_code']!='f15n2':continue
        for mask in (5,6,7):
            plan=p['plans'][mask]
            if mask&1 and (len(plan['selected'][0])!=2 or any(location(p['groups'][0]['socket_transforms'][i])[0]>=20 for i in plan['selected'][0])):
                raise ValueError('8AGM共存时HVAA必须恰好后腹两枚')
            objects=[(k,i,geo.weapon(p,k,k,i)) for k in range(3) for i in plan['selected'][k]];overlaps=[];self_hits=[]
            for (ka,ia,a),(kb,ib,b) in itertools.combinations(objects,2):
                x,y=geo.objects[a],geo.objects[b]
                if ka!=kb and np.all(np.minimum(x[3],y[3])-np.maximum(x[2],y[2])>1e-4):overlaps.append([ka,ia,kb,ib])
                if ka==kb==2 and geo.contact(a,b):self_hits.append([ia,ib])
            if overlaps or self_hits:raise ValueError('F-15M跨兵装包络重叠或8AGM相互接触')
            rack_hits=[[k,i,provider] for k,i,obj in objects for provider in range(3)
                if k!=provider and plan['racks']&(1<<provider) and geo.contact(obj,rack(p,provider,plan))]
            if rack_hits:raise ValueError('F-15M导弹与其他兵装挂架接触：'+str(rack_hits))
            f15.append(dict(code=p['code'],mask=mask,counts=[len(x) for x in plan['selected']],hvaa_rear_only=True if mask&1 else None,
                cross_weapon_aabb_overlaps=overlaps,agm_self_contacts=self_hits,cross_rack_contacts=rack_hits))
    p=next(p for p in r['planes'] if p['code']=='fck1')
    for k,g in enumerate(p['groups']):
        d=source.load('fck1',g['rack_package']);e=next(e for e in d['Exports'] if e['ObjectName']==g['rack'])
        old=parse_mesh(base64.b64decode(e['Extras']))['lods'][0];points=np.array(old['points']);tri=np.array(old['buffers'][0]['values']).reshape(-1,3)
        variant=p['plans'][7]['variants'][k];name=(r['baseline_assets']+r['appended_assets'])[variant]
        d=json.loads(Path(r['resource_jsons'][name]).read_text(encoding='utf-8-sig'));e=next(e for e in d['Exports'] if e['ObjectName']==name)
        after=parse_mesh(base64.b64decode(e['Extras']))['lods'][0];new=np.array(after['buffers'][0]['values']).reshape(-1,3);shells=[]
        for indices in components(points,tri):
            pts=points[np.unique(tri[indices])];low=pts.min(0);high=pts.max(0);size=high-low
            if len(indices)!=1200 or size[0]<30 or size[1]>10 or size[2]<5:continue
            removed=new[indices]
            if not np.all((removed[:,0]==removed[:,1])|(removed[:,1]==removed[:,2])|(removed[:,0]==removed[:,2])):
                raise ValueError('完整油箱表面仍有可见三角面')
            shells.append(dict(triangles=len(indices),bounds=[low.tolist(),high.tolist()],fully_hidden=True))
        if len(shells)!=[3,2,1][k]:raise ValueError('F-CK-1C油箱部件资格改变')
        tanks.append(dict(pool=k,asset=name,removed_fuel_shells=shells))
    disabled=[p for p in r['planes'] if p.get('models_disabled')]
    if [p['code'] for p in disabled]!=['f08e','f08e_s01'] or any(len({(g['mesh'],g['mesh_package']) for g in p['groups']})!=1 for p in disabled):
        raise ValueError('F-8E撤除范围或同模型依据不符')
    out=dict(schema=1,runtime_source_sha256=sha(args.runtime),f15m=f15,fck1=tanks,
        disabled_profiles=[p['code'] for p in disabled],boundary='LOD0参考姿态；油箱原完整部件逐面移除，非动态净空或实机验证',compiled=False,tests_run=False,game_verified=False)
    args.receipt.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('F-15M九项8AGM组合无跨兵装包络重叠；F-CK-1C三架的3/2/1个油箱表面完整移除；F-8E两套停用。')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('source','runtime','receipt'):parser.add_argument('--'+name,type=Path,required=True)
    main(parser.parse_args())
