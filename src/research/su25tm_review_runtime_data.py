"""限定接续211资源基线，接入两套Su-25TM静态复核结果。"""
from copy import deepcopy
import hashlib,json

if __package__:
    from .j15t_runtime_data import baseline_without_f22_geometry
else:
    from j15t_runtime_data import baseline_without_f22_geometry

RUNTIME='su25tm-review-runtime-20261105.json'
GEOMETRY='su25tm-review-geometry-20261105.json'
SPECIALIZED='su25tm-review-specialized-20261105.json'
UGB='MSP_mod_su25a_ugb_inner_pair_review1'


def resource_fields(report):
    if report['recipe']['name']==UGB:
        if report['recipe'].get('kind')!='su25_ugb_socket_relocation' or report['recipe'].get('changed_socket_names')!=['sp1','sp2']:
            raise ValueError('Su-25TM1挂点调整范围改变')
        return ('all_exports_payload_roundtrip','registered_socket_positions_only','all_render_buffers_preserved','socket_names_and_count_preserved')
    return ('all_exports_payload_preserved','non_index_bytes_preserved','sockets_and_materials_preserved')


def append_review(data,root):
    path=root/'evidence'/RUNTIME;r=json.loads(path.read_text(encoding='utf-8'))
    digest=hashlib.sha256(json.dumps(baseline_without_f22_geometry(data,root),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if len(data['planes'])!=93 or len(data['assets'])!=211 or data['assets']!=r['baseline_assets'] or digest!=r['baseline_sha256']:
        raise ValueError('Su-25TM复核必须接续三机反馈后的211资源基线')
    names=r['appended_assets'];reports=r['resource_reports'];audits=r['resource_audits']
    if len(names)!=6 or len(set(names))!=6 or set(names)&set(data['assets']) or len(reports)!=6 or len(audits)!=6 or names[-1]!=UGB:
        raise ValueError('Su-25TM六份资源缺项或重名')
    if [v['asset'] for v in r['collision_preservation']]!=names:raise ValueError('Su-25TM完整碰撞保持依据缺项')
    for name,report,audit in zip(names,reports,audits):
        if report['recipe']['name']!=name or audit['asset']!=name or not audit['passed'] or audit['errors'] or report['encoded_hashes']!=audit['encoded_hashes']:
            raise ValueError('Su-25TM cooked引用或编码依据不符')
        if not all(report.get(k) is True for k in ('asset_roundtrip','renamed_ac7_roundtrip')+resource_fields(report)):
            raise ValueError('Su-25TM完整载荷回读资格缺失')
    geometry=json.loads((root/'evidence'/GEOMETRY).read_text(encoding='utf-8'));special=json.loads((root/'evidence'/SPECIALIZED).read_text(encoding='utf-8'))
    for review in (geometry,special):
        if review['runtime_source_sha256']!=hashlib.sha256(path.read_bytes()).hexdigest() or review['game_verified'] is not False:
            raise ValueError('Su-25TM静态记录来源不符')
    if [p['code'] for p in geometry['rows']]!=['su25a','su25b'] or len(special['rows'])!=14 or len(special['pod_partitions'])!=9:
        raise ValueError('Su-25TM十四布局或完整炮舱复核缺项')
    for row in geometry['rows']:
        if len(row['combinations'])!=7 or any(c['cross_weapon_contacts'] or c['borrowed_weapon_contacts'] or c['borrowed_body_contacts'] or c['relocated_body_contacts'] for c in row['combinations']):
            raise ValueError('Su-25TM跨兵装或新增位置静态接触未结案')
    for row in special['rows']:
        if row['native_single']:continue
        if row['weapon_contacts'] or row['cross_rack_contacts'] or any(v['body_contact'] for v in row['relocated_ugb']):raise ValueError('Su-25TM专项接触未结案')
        if row['code']=='su25b' and row['mask'] in (3,5,6) and row['stations']!=8:raise ValueError('TM2双挂必须覆盖八站')
    planes={p['code']:p for p in data['planes']};seen=set()
    for item in r['group_overrides']:
        code,k=item['code'],item['pool']
        if code not in ('su25a','su25b') or k!=1 or code in seen:raise ValueError('火箭巢角色修订越界')
        seen.add(code);old=planes[code]['groups'][k];new=deepcopy(old);new.update(fixed=True,mapped_fixed=True,fixed_launcher=True)
        if old!=item['expected'] or new!=item['replacement'] or not old['launcher'] or old['gun_pod']:raise ValueError('火箭巢原角色改变')
        planes[code]['groups'][k]=new
    if len(seen)!=2:raise ValueError('缺少一套火箭巢角色')
    counts={'su25a':{3:[6,40,0],5:[4,0,4],6:[0,40,4],7:[2,40,4]},'su25b':{3:[4,20,0],5:[4,0,4],6:[0,20,4]}}
    seen=set();all_names=data['assets']+names
    for item in r['plan_overrides']:
        code,mask=item['code'],item['mask'];p=planes[code];old=p['plans'][mask];new=item['replacement']
        if code not in counts or mask not in counts[code] or (code,mask) in seen:raise ValueError('Su-25TM计划范围越界')
        seen.add((code,mask));wanted=deepcopy(old);wanted['selected']=deepcopy(new['selected']);wanted['variants']=new['variants'][:]
        if code=='su25a' and mask in (3,5,7):
            sockets=deepcopy(p['groups'][0]['socket_transforms'])
            for i in (0,1):sockets[i]['RelativeLocation']=deepcopy(planes['su25b']['groups'][2]['socket_transforms'][i]['RelativeLocation'])
            wanted.update(socket_transform_overrides={'0':sockets},changed_socket_names={'0':['sp1','sp2']})
            if all_names[new['variants'][0]]!=UGB:raise ValueError('UGB挂点调整与资源不一致')
        if item['expected']!=old or new!=wanted or [len(x) for x in new['selected']]!=counts[code][mask]:raise ValueError('Su-25TM无关字段或数量改变')
        for k,indices in enumerate(new['selected']):
            if len(indices)!=len(set(indices)) or any(not 0<=i<len(p['groups'][k]['sockets']) for i in indices):raise ValueError('Su-25TM挂点重复或越界')
            variant=new['variants'][k]
            if variant>=211 and (variant>=217 or reports[variant-211]['source']!=p['groups'][k]['rack']):raise ValueError('Su-25TM新架来源改变')
        p['plans'][mask]=deepcopy(new)
    if len(seen)!=7 or [planes[c] for c in ('su25a','su25b')]!=r['planes']:raise ValueError('Su-25TM整套准确记录不符')
    data['assets'].extend(names);data['collision_preservation'].extend(deepcopy(r['collision_preservation']))
