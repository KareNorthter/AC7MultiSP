"""追加J-15T两个精确皮肤配装入口；不改变旧44布局及132资源。"""
from copy import deepcopy
import hashlib
import json

RECEIPT='j15t-runtime-source-20261104.json'
GEOMETRY='j15t-geometry-review-20261104.json'


def baseline_without_f22_geometry(data,root):
    baseline=deepcopy(data)
    for plane in baseline['planes']:
        if plane['code']=='f22a' and ('external_pod_bones' in plane or 'belly_socket_bones' in plane):
            pods=json.loads((root/'evidence/f22-unselected-pods-20261102.json').read_text(encoding='utf-8'))
            if (plane.get('external_pod_bones')!=pods['exterior_bones'] or
                    plane.get('belly_socket_bones')!=pods['belly_socket_bones']):
                raise ValueError('J-15T基线中的F-22附加几何资格不符')
            # 仅略过已核证的F-22附加资格；原44套布局、资源与编号仍按来源摘要严格比较。
            del plane['external_pod_bones'],plane['belly_socket_bones']
    return baseline


def append_j15t(data,root):
    receipt=root/'evidence'/RECEIPT
    record=json.loads(receipt.read_text(encoding='utf-8'))
    geometry=json.loads((root/'evidence'/GEOMETRY).read_text(encoding='utf-8'))
    baseline=baseline_without_f22_geometry(data,root)['planes']
    plane_digest=hashlib.sha256(json.dumps(baseline,ensure_ascii=False,sort_keys=True,
        separators=(',',':')).encode('utf-8')).hexdigest()
    if (len(data['planes'])!=44 or data['assets']!=record['baseline_assets'] or
            plane_digest!=record['baseline_planes_sha256'] or
            [p['code'] for p in record['planes']]!=['j15t','j15t_type2'] or
            geometry['runtime_source_sha256']!=hashlib.sha256(receipt.read_bytes()).hexdigest() or
            [r['code'] for r in geometry['rows']]!=['j15t','j15t_type2'] or
            any(len(r['combinations'])!=7 or any(c['cross_weapon_contacts'] or c['borrowed_weapon_contacts']
                for c in r['combinations']) for r in geometry['rows'])):
        raise ValueError('J-15T原基线、皮肤配装或十四组合静态资格不符')
    additions=record['appended_assets'];all_assets=data['assets']+additions
    reports={r['recipe']['name']:r for r in record['resource_reports']}
    audits={r['asset']:r for r in record['resource_audits']}
    if len(additions)!=4 or len(set(all_assets))!=len(all_assets) or set(reports)!=set(additions) or set(audits)!=set(additions):
        raise ValueError('J-15T四份派生挂架缺项或重名')
    for name in additions:
        r,a=reports[name],audits[name]
        if (not all(r.get(k) is True for k in ('asset_roundtrip','renamed_ac7_roundtrip','all_exports_payload_preserved',
                'non_index_bytes_preserved','sockets_and_materials_preserved')) or
                not a['passed'] or a['errors'] or r['encoded_hashes']!=a['encoded_hashes']):
            raise ValueError('J-15T派生挂架完整载荷或引用不符：'+name)
    classes=set()
    for plane in record['planes']:
        if plane['asset_code']!='j15t' or plane['native_code']!='j15t' or len(plane['plans'])!=8:
            raise ValueError('J-15T原生代码或七组合缺项')
        for pawn in plane['pawn_classes']:
            identity=(pawn['name'],pawn['package'])
            if identity in classes or not pawn['package'].endswith('/'+pawn['name'][:-2]):
                raise ValueError('J-15T皮肤类重复或包身份不完整')
            classes.add(identity)
        for mask,plan in enumerate(plane['plans'][1:],1):
            if len(plan['selected'])!=3 or len(plan['variants'])!=3 or plan.get('borrowed_positions') or plan['racks']&~7:
                raise ValueError('J-15T组合结构或未登记借位')
            for k,indices in enumerate(plan['selected']):
                g=plane['groups'][k]
                if (len(set(indices))!=len(indices) or any(not 0<=i<len(g['sockets']) for i in indices) or
                        bool(indices or (g['fixed'] and mask&(1<<k)))!=bool(mask&(1<<k))):
                    raise ValueError('J-15T兵装选位缺失、重复或越界')
                variant=plan['variants'][k]
                if variant>=0 and (not 132<=variant<len(all_assets) or reports[all_assets[variant]]['source']!=g['rack']):
                    raise ValueError('J-15T副本不是该池完整原架的分区')
            if sum(map(len,plan['selected']))>64:raise ValueError('J-15T显隐位置超出容量')
    if len(classes)!=14:raise ValueError('J-15T基础与十三皮肤的准确类表改变')
    data['planes'].extend(deepcopy(record['planes']));data['assets'].extend(additions)
    data['collision_preservation'].extend(deepcopy(record['collision_preservation']))
