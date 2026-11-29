"""F/A-18C特殊配装去除重复挂架；保留原生位置与完整承载结构。"""
from copy import deepcopy
import hashlib,json

if __package__:
    from .j15t_runtime_data import baseline_without_f22_geometry
else:
    from j15t_runtime_data import baseline_without_f22_geometry

RUNTIME='f18c-rack-review-runtime-20261106.json'
REVIEW='f18c-rack-review-geometry-20261106.json'
CODES=('f18c_s07','f18c_s08','f18c_s11')


def revise(data):
    planes=deepcopy([p for p in data['planes'] if p['code'] in CODES])
    recipes=[('f18c_s07',0,'aam_inner_complete',[[-10000,-27,-10000,10000,27,10000]]),
        ('f18c_s07',1,'agm_inner_no_pod',[[-10000,-27,-10000,10000,-18,10000],[-10000,6,-10000,10000,27,10000]]),
        ('f18c_s07',2,'lasm_pod_only',[[-10000,-22,-10000,10000,10,10000]])]
    inner=('f18c_s07','aam_inner_complete');agm=('f18c_s07','agm_inner_no_pod');pod=('f18c_s07','lasm_pod_only')
    for p in planes:
        for mask in (3,5,6,7):
            plan=p['plans'][mask]
            if p['code']=='f18c_s07':
                if mask in (3,5,7):plan['variants'][0]=inner
                if mask==6:plan['variants'][1]=agm
                if mask==7:plan['variants'][2]=pod
            elif p['code']=='f18c_s11':
                plan['variants'][0]=inner
                if mask in (6,7):plan['variants'][1]=pod
    return planes,recipes


def apply_rack_review(data,root):
    path=root/'evidence'/RUNTIME;r=json.loads(path.read_text(encoding='utf-8'))
    digest=hashlib.sha256(json.dumps(baseline_without_f22_geometry(data,root),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if len(data['assets'])!=233 or len(data['planes'])!=93 or data['assets']!=r['baseline_assets'] or digest!=r['baseline_sha256']:
        raise ValueError('F/A-18C去重必须接续233资源完整飞行反馈基线')
    expected,recipes=revise(data);names=['MSP_mod_'+code+'_'+label+'_rack3' for code,k,label,boxes in recipes]
    if r['appended_assets']!=names or set(names)&set(data['assets']):raise ValueError('F/A-18C三份原生挂架分区不符')
    if len(r['resource_reports'])!=3 or len(r['resource_audits'])!=3 or [v['asset'] for v in r['collision_preservation']]!=names:raise ValueError('F/A-18C资源资格缺项')
    for name,report,audit in zip(names,r['resource_reports'],r['resource_audits']):
        if report['recipe']['name']!=name or audit['asset']!=name or not audit['passed'] or audit['errors'] or report['encoded_hashes']!=audit['encoded_hashes']:raise ValueError('F/A-18C资源回读或引用不符')
        if not all(report.get(k) is True for k in ('asset_roundtrip','renamed_ac7_roundtrip','all_exports_payload_preserved','non_index_bytes_preserved','sockets_and_materials_preserved')):raise ValueError('F/A-18C分区改变了索引外载荷')
    index={name:i for i,name in enumerate(data['assets']+names)}
    for p in expected:
        for plan in p['plans'][1:]:plan['variants']=[index['MSP_mod_'+v[0]+'_'+v[1]+'_rack3'] if isinstance(v,tuple) else v for v in plan['variants']]
    if expected!=r['planes']:raise ValueError('F/A-18C布局超出原生挂架去重范围')
    review=json.loads((root/'evidence'/REVIEW).read_text(encoding='utf-8'))
    if review['runtime_source_sha256']!=hashlib.sha256(path.read_bytes()).hexdigest() or len(review['rows'])!=12:raise ValueError('F/A-18C十二项混挂静态依据缺失')
    if {(v['code'],v['mask']) for v in review['rows']}!={(code,mask) for code in CODES for mask in (3,5,6,7)}:raise ValueError('F/A-18C专项范围不符')
    for row in review['rows']:
        if any(row[k] for k in ('rack_contacts','duplicate_rack_triangles','weapon_contacts','borrowed_body_contacts','cross_rack_weapon_contacts','launch_envelope_overlaps','sampled_launch_contacts')):raise ValueError('F/A-18C挂架或离架净空未结案')
        if not row['native_socket_transforms_unchanged']:raise ValueError('F/A-18C去重不能移动原生挂点')
    overrides=[];prior={p['code']:p for p in data['planes']}
    for p in expected:
        for mask in range(1,8):
            if prior[p['code']]['plans'][mask]!=p['plans'][mask]:overrides.append(dict(code=p['code'],mask=mask,expected=deepcopy(prior[p['code']]['plans'][mask]),replacement=deepcopy(p['plans'][mask])))
    if overrides!=r['plan_overrides'] or len(overrides)!=8:raise ValueError('F/A-18C八项挂架去重计划来源不符')
    for p in expected:prior[p['code']].clear();prior[p['code']].update(deepcopy(p))
    data['assets'].extend(names);data['collision_preservation'].extend(deepcopy(r['collision_preservation']))
