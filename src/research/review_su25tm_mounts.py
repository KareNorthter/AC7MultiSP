"""复核两套Su-25TM的完整炮舱、对称站位、4AGM及新增UGB位置；只读离线几何。"""
import argparse,base64,itertools,json
from pathlib import Path
import numpy as np
from mod_next_source import Source,sha
from mod_next_geometry import Geometry,location
from split_static_mount_asset import parse_mesh


def mesh(path,name):
    doc=json.loads(path.read_text(encoding='utf-8-sig'))
    exp=next(e for e in doc['Exports'] if e['ObjectName']==name)
    return parse_mesh(base64.b64decode(exp['Extras']))


def main(args):
    if args.receipt.exists():raise ValueError('只写新的专项记录')
    r=json.loads(args.runtime.read_text(encoding='utf-8'));source=Source(args.source);geo=Geometry(source)
    manifest=json.loads((args.source/'manifest.json').read_text(encoding='utf-8'));names=r['baseline_assets']+r['appended_assets'];rows=[];pods=[]
    def rack(p,k,plan):
        variant=plan['variants'][k]
        if variant<0:return geo.rack(p,k)
        name=names[variant];m=mesh(Path(r['resource_jsons'][name]),name)['lods'][0]
        tri=np.array(m['buffers'][0]['values']).reshape(-1,3);tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]
        return geo.object(np.array(m['points']),tri)
    def station(y):return min((20,28,35,43),key=lambda a:abs(abs(y)-a))*(1 if y>0 else -1)
    def supported_rack(p,k,plan):
        obj=rack(p,k,plan);pts,tri,_,_=geo.objects[obj]
        # 两套原包的载体有同位置2面标记；它不是实体挂架，不能把标记互碰当成炮舱穿模。
        real=tri[np.all(np.abs(pts[tri,1])>10,axis=1)]
        return geo.object(pts,real) if len(real) else None
    for p in r['planes']:
        for mask in range(1,8):
            plan=p['plans'][mask];mixed=mask in (3,5,6,7);objects=[];occupied={};counts=[]
            for k,g in enumerate(p['groups']):
                chosen=plan['selected'][k];counts.append(len(chosen))
                if not chosen:continue
                if not mixed:continue # 单挂由运行入口提前归还原生，不构造炮口占位网格。
                if mixed and g['fixed']:
                    objects.append((k,rack(p,k,plan)))
                    row,=[x for x in manifest if x['code']==p['source_code'] and x['package']==g['rack_package']]
                    original=mesh(Path(row['json']),g['rack']);variant=plan['variants'][k]
                    if variant<0:raise ValueError('混挂完整炮舱必须使用分区副本')
                    name=names[variant];target=mesh(Path(r['resource_jsons'][name]),name)
                    wanted={station(location(g['socket_transforms'][i])[1]) for i in chosen};lods=[]
                    for old,new in zip(original['lods'],target['lods']):
                        pts=np.array(old['points']);a=np.array(old['buffers'][0]['values']).reshape(-1,3);b=np.array(new['buffers'][0]['values']).reshape(-1,3)
                        totals={}
                        for i,t in enumerate(a):
                            y=pts[t,1].mean()
                            if abs(y)<10:continue # 原包共用标记，不当作炮舱。
                            s=station(y);keep=s in wanted;visible=len(set(b[i]))==3
                            if keep!=(visible) or (keep and not np.array_equal(t,b[i])):raise ValueError('炮舱表面被截断或闲置巢未隐藏')
                            totals[s]=totals.get(s,0)+1
                        lods.append(dict(source_station_triangles=totals,complete_selected_stations=sorted(wanted)))
                    pods.append(dict(code=p['code'],mask=mask,pool=k,asset=name,pods=len(wanted),ports=len(chosen),lods=lods))
                else:
                    for i in chosen:objects.append((k,geo.weapon(p,k,k,i,plan)))
                positions=plan.get('socket_transform_overrides',{}).get(str(k),g['socket_transforms'])
                for i in chosen:
                    s=station(location(positions[i])[1])
                    if s in occupied and occupied[s]!=k:raise ValueError('两种兵装占据同一站位')
                    occupied[s]=k
                if mixed:
                    centers={station(location(positions[i])[1]) for i in chosen}
                    if any(-s not in centers for s in centers):raise ValueError('兵装未左右对称')
            if not mixed:
                rows.append(dict(code=p['code'],mask=mask,native_single=True,ports=counts));continue
            if sum(counts)>64:raise ValueError('混挂超过显隐容量')
            if p['code']=='su25a' and mask&4 and counts[2]!=4:raise ValueError('TM1混挂4AGM不足四枚')
            if p['code']=='su25b' and mask in (3,5,6) and len(occupied)!=8:raise ValueError('TM2双挂未使用全部八站')
            hits=[[ka,kb] for (ka,a),(kb,b) in itertools.combinations(objects,2) if geo.contact(a,b)]
            real_racks={k:supported_rack(p,k,plan) for k in range(3) if plan['racks']&(1<<k)}
            rack_hits=[[k,other] for k,obj in objects for other,rack_obj in real_racks.items() if other!=k and rack_obj and geo.contact(obj,rack_obj)]
            if hits or rack_hits:raise ValueError('弹体自身、其他兵装或其他挂架发生接触：'+str((p['code'],mask,hits,rack_hits)))
            moved=[]
            for pool,changed in plan.get('changed_socket_names',{}).items():
                k=int(pool);g=p['groups'][k]
                for name in changed:
                    i=g['sockets'].index(name);o=geo.weapon(p,k,k,i,plan)
                    if geo.contact(o,geo.body(p)):raise ValueError('新增UGB位置接触本机机身')
                    moved.append(dict(socket=name,position=location(plan['socket_transform_overrides'][pool][i]),body_contact=False))
            rows.append(dict(code=p['code'],mask=mask,native_single=False,ports=counts,stations=len(occupied),station_assignment=occupied,
                weapon_contacts=hits,cross_rack_contacts=rack_hits,relocated_ugb=moved))
    out=dict(schema=1,runtime_source_sha256=sha(args.runtime),rows=rows,pod_partitions=pods,
        native_route=dict(snapshot_sha256='ec4452f4e6bc4e160d73d67c17ea6d8c8b29c274431d36b71707847e43123b35',
            snapshot='E:/AC7_MultiSP/Temp/su30sm-fixed-mount-prototype/Temp/native-current/mount-898000-c000.bin',
            evidence='evidence/su30sm-fixed-mount-routing.json',mesh_rva='0x8a0960',selection_rva='0x89cdb0',direct_fire_call_rva='0x8997f0',
            conclusion='原生组件存在时复制组件+0x180完整48字节；selection先由+0x68索引表转换逻辑槽。两现有钩子均映射到可见组件；未证明动态SFFS偏移原因。'),
        boundary='全部十四布局；单挂保持原生，混挂完整炮舱逐LOD、实际挂架/弹体LOD0及新增UGB本机净空。载体共用2面标记不作为实体挂架；原生连接处接触未重设计；未运行游戏，不证明动态离架。',compiled=False,tests_run=False,installed=False,game_verified=False)
    args.receipt.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('两套十四组合已静态复核；完整炮舱、混挂对称站位、四枚4AGM及新增UGB净空已登记。')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('source','runtime','receipt'):p.add_argument('--'+n,type=Path,required=True)
    main(p.parse_args())
