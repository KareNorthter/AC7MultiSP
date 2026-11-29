"""J-15T第二套LASM改借等位静态承载组件；只准备源码与离线证据。"""
import argparse,hashlib,json,re
from copy import deepcopy
from pathlib import Path
import numpy as np
from mod_next_source import Source,sha
from mod_next_geometry import Geometry,location
from review_animated_sukhoi import rotator,quat_matrix

ROOT=Path(__file__).resolve().parents[2]


def main(args):
    if args.receipt.exists() or not args.receipt.resolve().is_relative_to(ROOT/'Temp/tasks'):raise ValueError('只写任务Temp的新记录')
    header=(args.baseline_header or ROOT/'src/mount_expansion_data.hpp').read_text(encoding='utf-8')
    baseline=json.loads(re.search(r'R"MSP\((.*)\)MSP"',header,re.S).group(1))
    if len(baseline['assets'])!=217 or len(baseline['planes'])!=93:raise ValueError('必须接续Su-25TM复核后的217资源基线')
    original=next(p for p in baseline['planes'] if p['code']=='j15t_type2');p=deepcopy(original)
    overrides=[]
    for mask in (5,6,7):
        old=deepcopy(p['plans'][mask]);plan=p['plans'][mask]
        if plan['selected'][2]!=[2,3] or plan.get('borrowed_positions'):raise ValueError('LASM原内侧双挂改变')
        plan['selected'][2]=[];plan['borrowed_positions']=[dict(kind=2,pool=1,socket=2),dict(kind=2,pool=1,socket=3)];plan['full_borrowed_kinds']=4
        overrides.append(dict(mask=mask,expected=old,replacement=deepcopy(plan)))
    p['carrier_bridge']['meaning']='完整支撑几何一致；混挂LASM借LAAM的sp43/sp44静态组件展示并取发射姿态，弹体仍用自身LASM网格，原生配弹/队列保持'
    source=Source(args.source);raw=source.inspected[p['source_code']]
    bridge=[]
    for i in (2,3):
        static=raw['groups'][1]['sockets'][i];bone=p['groups'][2]['socket_transforms'][i]
        pos=np.linalg.norm(np.array(location(static))-np.array(location(bone)))
        q=rotator(static['RelativeRotation']);a=quat_matrix(q);b=quat_matrix(bone['Quaternion'])
        angle=float(np.arccos(np.clip((np.trace(a.T@b)-1)/2,-1,1)))
        scale=static['RelativeScale']['RelativeScale'];scale_error=max(abs(float(scale[x])-1) for x in 'XYZ')
        if pos>.001 or angle>.001 or scale_error>.001:raise ValueError('静态挂点与原LASM骨不等位')
        bridge.append(dict(socket=static['SocketName'],original_bone=bone['SocketName'],position_error=float(pos),angle_radians=angle,scale_error=scale_error))
    # 几何用原包精确Socket补齐，运行表不增加其他字段。
    inspection=deepcopy(p)
    for k,g in enumerate(inspection['groups']):
        if 'socket_transforms' not in g:g['socket_transforms']=raw['groups'][k]['sockets']
    geo=Geometry(source);reviews=[]
    for mask in (5,6,7):
        plan=inspection['plans'][mask];objects=[]
        for k,indices in enumerate(plan['selected']):
            for i in indices:objects.append((k,i,geo.weapon(inspection,k,k,i,plan)))
        borrowed=[]
        for b in plan['borrowed_positions']:
            obj=geo.weapon(inspection,b['kind'],b['pool'],b['socket'],plan);borrowed.append(obj);objects.append((b['kind'],b['socket'],obj))
        body_hits=[i for i,obj in enumerate(borrowed) if geo.contact(obj,geo.body(inspection))]
        self_hits=[[ia,ib] for n,(ka,ia,a) in enumerate(objects) for kb,ib,b in objects[n+1:] if ka==kb and geo.contact(a,b)]
        if body_hits or self_hits:raise ValueError('静态LASM新增借位与机身/同种弹体接触')
        reviews.append(dict(mask=mask,lasm_models=len(borrowed),body_contacts=body_hits,same_weapon_contacts=self_hits,
            provider_sockets=['sp43','sp44'],lasm_native_pool_hidden=True,source_skeletal_update_lease=False))
    result=dict(schema=1,status='source_candidate_not_compiled',baseline_assets=baseline['assets'],
        baseline_sha256=hashlib.sha256(json.dumps(baseline,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        planes=[p],plan_overrides=overrides,original_carrier_bridge=original['carrier_bridge'],socket_bridge=bridge,specialized_geometry=reviews,
        source_manifest_sha256=sha(args.source/'manifest.json'),new_assets=0,compiled=False,tests_run=False,installed=False,game_verified=False)
    args.receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('三种含LASM混挂改借静态内侧双点；等位姿态及本机身净空已静态登记；不增加资源。')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('source','receipt'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--baseline-header',type=Path)
    main(parser.parse_args())
