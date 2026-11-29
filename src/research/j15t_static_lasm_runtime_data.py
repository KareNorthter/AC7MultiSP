"""限定J-15T第二套三种混挂，借LAAM内侧静态组件承载原LASM。"""
from copy import deepcopy
import hashlib,json

if __package__:
    from .j15t_runtime_data import baseline_without_f22_geometry
else:
    from j15t_runtime_data import baseline_without_f22_geometry

RUNTIME='j15t-static-lasm-runtime-20261106.json'
GEOMETRY='j15t-static-lasm-geometry-20261106.json'
DIAGNOSIS='j15t-lasm-followup-20261106.json'


def apply_static_lasm(data,root):
    path=root/'evidence'/RUNTIME;r=json.loads(path.read_text(encoding='utf-8'))
    digest=hashlib.sha256(json.dumps(baseline_without_f22_geometry(data,root),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if len(data['planes'])!=93 or len(data['assets'])!=217 or data['assets']!=r['baseline_assets'] or digest!=r['baseline_sha256'] or r['new_assets']!=0:
        raise ValueError('J-15T静态LASM必须接续Su-25TM复核后的217资源基线')
    p=next(p for p in data['planes'] if p['code']=='j15t_type2')
    if [c['name'] for c in p['pawn_classes']]!=['AcePlayerPawn_j15t_s06_C','AcePlayerPawn_j15t_s07_C','AcePlayerPawn_j15t_s09_C']:
        raise ValueError('静态LASM准确皮肤范围改变')
    if p['carrier_bridge']!=r['original_carrier_bridge'] or p['carrier_bridge']['triangle_count']!=1088 or p['carrier_bridge']['quantization']!=.001:
        raise ValueError('LAAM/LASM承载架同几何依据改变')
    if len(r['socket_bridge'])!=2 or any(v['position_error']>.001 or v['angle_radians']>.001 or v['scale_error']>.001 for v in r['socket_bridge']):
        raise ValueError('静态内侧双点与原LASM不等位')
    geometry=json.loads((root/'evidence'/GEOMETRY).read_text(encoding='utf-8'))
    if geometry['runtime_source_sha256']!=hashlib.sha256(path.read_bytes()).hexdigest() or [v['code'] for v in geometry['rows']]!=['j15t_type2']:
        raise ValueError('J-15T静态几何来源不符')
    row,=geometry['rows']
    if len(row['combinations'])!=7 or any(c['cross_weapon_contacts'] or c['borrowed_weapon_contacts'] for c in row['combinations']):raise ValueError('静态LASM混挂接触未结案')
    if [v['mask'] for v in r['specialized_geometry']]!=[5,6,7] or any(v['lasm_models']!=2 or v['body_contacts'] or v['same_weapon_contacts'] or v['source_skeletal_update_lease'] for v in r['specialized_geometry']):
        raise ValueError('静态LASM本机身净空或源骨架脱离条件不符')
    seen=set()
    for item in r['plan_overrides']:
        mask=item['mask']
        if mask not in (5,6,7) or mask in seen:raise ValueError('静态LASM超出三项混挂')
        seen.add(mask);old=p['plans'][mask];wanted=deepcopy(old)
        wanted['selected'][2]=[];wanted['full_borrowed_kinds']=4
        wanted['borrowed_positions']=[dict(kind=2,pool=1,socket=2),dict(kind=2,pool=1,socket=3)]
        if old!=item['expected'] or wanted!=item['replacement']:raise ValueError('静态LASM数量/其他选位或挂架资源改变')
        p['plans'][mask]=deepcopy(wanted)
    if seen!={5,6,7}:raise ValueError('静态LASM计划缺项')
    p['carrier_bridge']=deepcopy(r['planes'][0]['carrier_bridge'])
    if p!=r['planes'][0]:raise ValueError('静态LASM修改超出计划和承载说明')
