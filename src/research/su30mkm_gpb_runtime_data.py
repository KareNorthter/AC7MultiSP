"""Su-30MKM带GPB时避让Damocles；追加两份挂架，不改旧输入及投射物规则。"""
from copy import deepcopy
import hashlib,json

if __package__:
    from .j15t_runtime_data import baseline_without_f22_geometry
else:
    from j15t_runtime_data import baseline_without_f22_geometry

RUNTIME='su30mkm-gpb-clearance-runtime-20261105.json'
GEOMETRY='su30mkm-gpb-clearance-geometry-20261105.json'
POD='su30mkm-gpb-pod-clearance-20261105.json'


def append_clearance(data,root):
    path=root/'evidence'/RUNTIME;r=json.loads(path.read_text(encoding='utf-8'))
    digest=hashlib.sha256(json.dumps(baseline_without_f22_geometry(data,root),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if len(data['planes'])!=93 or data['assets']!=r['baseline_assets'] or len(data['assets'])!=200 or digest!=r['baseline_sha256']:
        raise ValueError('MKM避让必须接续已核93套/200资源及Su-37U持久模型修订')
    names=['MSP_mod_su30mkm_aam_wing_with_gpb_gpb1','MSP_mod_su30mkm_aam_tips_with_gpb_gpb1']
    if r['appended_assets']!=names or len(r['resource_reports'])!=2 or len(r['resource_audits'])!=2:raise ValueError('MKM新挂架缺项')
    for name,report,audit in zip(names,r['resource_reports'],r['resource_audits']):
        if report['recipe']['name']!=name or audit['asset']!=name or not audit['passed'] or audit['errors'] or report['encoded_hashes']!=audit['encoded_hashes']:
            raise ValueError('MKM完整cooked引用未核对')
        if not all(report.get(k) is True for k in ['asset_roundtrip','renamed_ac7_roundtrip','all_exports_payload_preserved','non_index_bytes_preserved','sockets_and_materials_preserved']):
            raise ValueError('MKM分区架原Socket或完整载荷改变')
    codes=['su30mkm','su30mkm_s01'];geometry=json.loads((root/'evidence'/GEOMETRY).read_text(encoding='utf-8'));pod=json.loads((root/'evidence'/POD).read_text(encoding='utf-8'))
    for review in [geometry,pod]:
        if review['runtime_source_sha256']!=hashlib.sha256(path.read_bytes()).hexdigest() or [p['code'] for p in review['rows']]!=codes:
            raise ValueError('MKM静态几何来源改变')
    for row in geometry['rows']:
        if len(row['combinations'])!=7 or any(c['cross_weapon_contacts'] or c['borrowed_weapon_contacts'] or c['borrowed_body_contacts'] or c['relocated_body_contacts'] for c in row['combinations']):
            raise ValueError('MKM跨兵装静态接触未结案')
    for row in pod['rows']:
        if [c['mask'] for c in row['combinations']]!=[4,5,6,7] or any(c['pod_contacts'] or not c['full_gpb_rack_preserved'] for c in row['combinations']):
            raise ValueError('MKM中央吊舱避让未结案')
    planes={p['code']:p for p in data['planes']};seen=set()
    for item in r['plan_overrides']:
        code,mask=item['code'],item['mask']
        if code not in codes or mask not in (5,7) or (code,mask) in seen:raise ValueError('MKM修订超出两个GPB混挂')
        seen.add((code,mask));p=planes[code];old=p['plans'][mask]
        wanted=deepcopy(old);wanted['selected'][0]=[0,1,2,3] if mask==5 else [0,1];wanted['selected'][2]=[2,3]
        wanted['variants'][0]=200 if mask==5 else 201
        if old!=item['expected'] or wanted!=item['replacement'] or wanted['variants'][2]!=-1:raise ValueError('MKM原选位或Damocles完整原架改变')
        for kind in (0,1):
            for i in wanted['selected'][kind]:
                location=p['groups'][kind]['socket_transforms'][i]['RelativeLocation']
                while 'Y' not in location:location=next(iter(location.values()))
                if abs(float(location['Y']))<20:raise ValueError('带GPB时禁止机腹导弹位')
        p['plans'][mask]=deepcopy(wanted)
    if seen!={(code,mask) for code in codes for mask in (5,7)}:raise ValueError('MKM准确布局修订缺项')
    data['assets'].extend(names);data['collision_preservation'].extend(deepcopy(r['collision_preservation']))
