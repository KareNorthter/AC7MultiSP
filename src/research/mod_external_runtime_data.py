"""追加九架Mod机体的精确身份、七组合和资源资格，不改变旧表编号。"""
from copy import deepcopy
import hashlib
import json

RECEIPT='mod-external-runtime-source-r5-20261104.json'
GEOMETRY='mod-external-geometry-review-r5-20261104.json'
CODES=['su27','f14b','rflc','su27m','su27mks','f15cx','f15d','su27ub','su35sx']


def append_mod_external(data,root):
    receipt=root/'evidence'/RECEIPT
    record=json.loads(receipt.read_text(encoding='utf-8'))
    geometry=json.loads((root/'evidence'/GEOMETRY).read_text(encoding='utf-8'))
    if (geometry['runtime_source_sha256']!=hashlib.sha256(receipt.read_bytes()).hexdigest() or
            [r['code'] for r in geometry['rows']]!=CODES or
            any(len(r['combinations'])!=7 or any(c['cross_weapon_contacts'] or c.get('borrowed_weapon_contacts',[])
                for c in r['combinations']) for r in geometry['rows'])):
        raise ValueError('Mod布局缺少同源的完整静态跨兵装接触核对')
    if (record['schema']!=1 or record['status']!='runtime_source_candidate_not_compiled' or
            data['assets']!=record['baseline_assets'] or len(data['planes'])!=35 or
            [p['code'] for p in record['planes']]!=CODES or set(CODES)&{p['code'] for p in data['planes']}):
        raise ValueError('Mod挂载的原35机基线、资源或追加顺序不符')
    additions=record['appended_assets']
    reports={r['recipe']['name']:r for r in record['resource_reports']}
    audits={r['asset']:r for r in record['resource_audits']}
    if len(set(data['assets']+additions))!=len(data['assets'])+len(additions) or set(reports)!=set(additions) or set(audits)!=set(additions):
        raise ValueError('Mod独立挂架资源缺项或重名')
    for name in additions:
        r,a=reports[name],audits[name]
        if (not all(r.get(k) is True for k in ('asset_roundtrip','renamed_ac7_roundtrip','all_exports_payload_preserved',
                'non_index_bytes_preserved','sockets_and_materials_preserved')) or
                not a['passed'] or a['errors'] or r['encoded_hashes']!=a['encoded_hashes']):
            raise ValueError('Mod挂架的完整载荷与实际cooked引用不符：'+name)
    all_assets=data['assets']+additions
    for plane in record['planes']:
        if len(plane['groups'])!=3 or len(plane['plans'])!=8 or not plane['mod_external']:
            raise ValueError('Mod三组身份或七组合不完整')
        for k,g in enumerate(plane['groups']):
            if not g['class_package'].endswith('/'+g['class'][:-2]) or not g['rack_package'].endswith('/'+g['rack']):
                raise ValueError('Mod类或挂架缺少准确包身份')
            if g['skeletal'] != (plane['code']=='su35sx' and k==2):
                raise ValueError('未登记的活动兵装混入静态批次')
        for mask,plan in enumerate(plane['plans'][1:],1):
            if len(plan['selected'])!=3 or len(plan['variants'])!=3 or plan['racks']&~7:
                raise ValueError('Mod组合结构无效')
            for k,indices in enumerate(plan['selected']):
                g=plane['groups'][k]
                if (len(set(indices))!=len(indices) or any(not 0<=i<len(g['sockets']) for i in indices) or
                        bool(indices or (g['fixed'] and mask&(1<<k)))!=bool(mask&(1<<k))):
                    raise ValueError('Mod组合未选兵装、重复选位或Socket越界')
                variant=plan['variants'][k]
                if variant>=0:
                    if not len(data['assets'])<=variant<len(all_assets):raise ValueError('Mod副本编号越界')
                    r=reports[all_assets[variant]]
                    if r['recipe']['aircraft']!=plane['code'] or r['source']!=g['rack']:
                        raise ValueError('Mod副本不是本组挂架')
            occupied={(k,i) for k,indices in enumerate(plan['selected']) for i in indices}
            borrowed=plan.get('borrowed_positions',[])
            for b in borrowed:
                if (plane['code']!='su27m' or not mask&2 or b!=dict(kind=1,pool=2,socket=0) or
                        plan['selected'][1]!=[2] or (b['pool'],b['socket']) in occupied):
                    raise ValueError('Mod借位超出Su-27M双枚机腹LGPB契约')
                occupied.add((b['pool'],b['socket']))
            if plane['code']=='su27m':
                if mask&2 and (len(borrowed)!=1 or len(plan['selected'][1])+len(borrowed)!=2):
                    raise ValueError('Su-27M的LGPB必须为机腹前后两枚')
                if len(plan['selected'][0])%2 or len(plan['selected'][2])%2:
                    raise ValueError('Su-27M导弹布局必须为偶数')
            if plane['code']=='su27mks' and mask==7 and list(map(len,plan['selected']))!=[2,4,2]:
                raise ValueError('Su-27MKS三挂必须为SAAM2、ODMM4、XLMM2')
            if sum(map(len,plan['selected']))+len(borrowed)>64:raise ValueError('Mod物理位置超过显隐容量')
    data['planes'].extend(deepcopy(record['planes']))
    data['assets'].extend(additions)
    data['collision_preservation'].extend(deepcopy(record['collision_preservation']))
