"""限定2026-11-06飞行反馈的38项布局、原生左右分侧及Block III封存。"""
from copy import deepcopy
import hashlib,json

if __package__:
    from .j15t_runtime_data import baseline_without_f22_geometry
else:
    from j15t_runtime_data import baseline_without_f22_geometry
if __package__:
    from .mod_flight_feedback_layouts import revise
else:
    from mod_flight_feedback_layouts import revise

RUNTIME='mod-flight-feedback-runtime-20261106.json'
GEOMETRY='mod-flight-feedback-geometry-20261106.json'
SPECIALIZED='mod-flight-feedback-specialized-20261106.json'


def apply_flight_feedback(data,root):
    path=root/'evidence'/RUNTIME;r=json.loads(path.read_text(encoding='utf-8'))
    digest=hashlib.sha256(json.dumps(baseline_without_f22_geometry(data,root),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if len(data['planes'])!=93 or len(data['assets'])!=217 or data['assets']!=r['baseline_assets'] or digest!=r['baseline_sha256']:
        raise ValueError('飞行反馈必须接续J-15T静态承载后的217资源基线')
    expected,recipes=revise(data);names=r['appended_assets'];reports=r['resource_reports'];audits=r['resource_audits']
    wanted_names=['MSP_mod_'+code+'_'+label+'_flight2' for code,k,label,b in recipes]
    if names!=wanted_names or len(names)!=16 or set(names)&set(data['assets']) or len(reports)!=16 or len(audits)!=16 or [v['asset'] for v in r['collision_preservation']]!=names:
        raise ValueError('飞行反馈16份原生分区资源或完整碰撞依据缺项')
    for name,report,audit in zip(names,reports,audits):
        if report['recipe']['name']!=name or audit['asset']!=name or not audit['passed'] or audit['errors'] or report['encoded_hashes']!=audit['encoded_hashes']:raise ValueError('飞行反馈cooked或编码依据不符')
        fields=('all_exports_payload_preserved','non_index_bytes_preserved','sockets_and_materials_preserved')
        if not all(report.get(k) is True for k in ('asset_roundtrip','renamed_ac7_roundtrip')+fields):raise ValueError('飞行反馈完整载荷回读缺失')
    geometry=json.loads((root/'evidence'/GEOMETRY).read_text(encoding='utf-8'));special=json.loads((root/'evidence'/SPECIALIZED).read_text(encoding='utf-8'))
    for review in (geometry,special):
        if review['runtime_source_sha256']!=hashlib.sha256(path.read_bytes()).hexdigest() or review['disabled_profiles']!=r['disabled_profiles']:raise ValueError('飞行反馈静态来源或封存范围不符')
    if [v['code'] for v in geometry['rows']]!=[p['code'] for p in expected] or len(special['rows'])!=48:raise ValueError('十二配装静态复核缺项')
    for row in geometry['rows']:
        if len(row['combinations'])!=7 or any(c['cross_weapon_contacts'] or c['borrowed_weapon_contacts'] or c['borrowed_body_contacts'] or c['relocated_body_contacts'] for c in row['combinations']):raise ValueError('飞行反馈静态接触未结案')
    for row in special['rows']:
        if any(row[k] for k in ['cross_rack_contacts','fixed_gunpod_volume_overlaps','targeting_pod_volume_overlaps','requested_launch_envelope_overlaps','sampled_launch_contacts']):raise ValueError('飞行反馈吊舱容积、闲置挂架或离架净空未结案')
    if len(special['active_support'])!=4 or any(not v['rack_touches_wing'] or v['weapon_body_contacts'] or not v['native_sockets_unchanged'] or v['mgp_indices']!=[0] or v['lagm_indices']!=[1] for v in special['active_support']):raise ValueError('ACTIVE原生分侧或弹体净空未结案')
    if len(special['fck_fixed_qaam'])!=2 or any(v['remaining_triangles_at_qaam_tips'] for v in special['fck_fixed_qaam']):raise ValueError('F-CK-1C固定QAAM未完整去除')
    all_names=data['assets']+names;index={name:i for i,name in enumerate(all_names)}
    for p in expected:
        for plan in p['plans'][1:]:
            plan['variants']=[index['MSP_mod_'+v[0]+'_'+v[1]+'_flight2'] if isinstance(v,tuple) else v for v in plan['variants']]
    disabled=[p for p in data['planes'] if p.get('native_code')=='f18b3']
    if len(disabled)!=6 or sum(len(p['pawn_classes']) for p in disabled)!=11 or r['disabled_profiles']!=[p['code'] for p in disabled]:raise ValueError('Block III封存准确类缺项')
    for original in disabled:
        p=deepcopy(original);p['models_disabled']=True;p['models_disabled_reason']='作者要求封存F/A-18E Block III多SP模型方案，保留既有计划/资源及恢复锚';expected.append(p)
    if expected!=r['planes']:raise ValueError('反馈准确布局、挂点或无关字段改变')
    prior={p['code']:p for p in data['planes']};seen=set()
    for item in r['plan_overrides']:
        code,mask=item['code'],item['mask']
        if (code,mask) in seen or mask not in (3,5,6,7) or prior[code]['plans'][mask]!=item['expected']:raise ValueError('反馈旧计划范围或来源改变')
        seen.add((code,mask))
        if next(p for p in expected if p['code']==code)['plans'][mask]!=item['replacement']:raise ValueError('反馈计划不符')
    if len(seen)!=38:raise ValueError('反馈38项混挂缺项')
    for p in expected:prior[p['code']].clear();prior[p['code']].update(deepcopy(p))
    data['assets'].extend(names);data['collision_preservation'].extend(deepcopy(r['collision_preservation']))
