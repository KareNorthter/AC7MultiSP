"""限定应用作者的Su-27M/J-15T现场布局反馈；保留旧布局入口及资源编号。"""
from copy import deepcopy
import hashlib
import json

if __package__:
    from .j15t_runtime_data import baseline_without_f22_geometry
else:
    from j15t_runtime_data import baseline_without_f22_geometry

RECEIPT='mount-feedback-runtime-source-20261104.json'
GEOMETRY='mount-feedback-geometry-review-20261104.json'


def apply_feedback(data,root):
    path=root/'evidence'/RECEIPT;record=json.loads(path.read_text(encoding='utf-8'))
    geometry=json.loads((root/'evidence'/GEOMETRY).read_text(encoding='utf-8'))
    baseline=hashlib.sha256(json.dumps(baseline_without_f22_geometry(data,root),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    codes=['su27m','j15t','j15t_type2']
    if (record['baseline_sha256']!=baseline or record['baseline_assets']!=data['assets'] or len(data['planes'])!=46 or
            geometry['runtime_source_sha256']!=hashlib.sha256(path.read_bytes()).hexdigest() or
            [p['code'] for p in record['planes']]!=codes or [p['code'] for p in geometry['rows']]!=codes or
            any(len(p['combinations'])!=7 or any(c['cross_weapon_contacts'] or c['borrowed_weapon_contacts']
                for c in p['combinations']) for p in geometry['rows'])):
        raise ValueError('现场反馈的原基线或二十一组合静态资格不符')
    additions=record['appended_assets'];all_assets=data['assets']+additions
    reports={r['recipe']['name']:r for r in record['resource_reports']};audits={r['asset']:r for r in record['resource_audits']}
    if len(additions)!=3 or len(set(all_assets))!=len(all_assets) or set(reports)!=set(additions) or set(audits)!=set(additions):
        raise ValueError('现场反馈派生资源缺项或重名')
    for name in additions:
        r,a=reports[name],audits[name]
        if (not all(r.get(k) is True for k in ('asset_roundtrip','renamed_ac7_roundtrip','all_exports_payload_preserved',
                'non_index_bytes_preserved','sockets_and_materials_preserved')) or not a['passed'] or a['errors'] or
                r['encoded_hashes']!=a['encoded_hashes']):raise ValueError('反馈资源的完整载荷或引用未核对：'+name)
    for plane in record['planes']:
        index=next(i for i,p in enumerate(data['planes']) if p['code']==plane['code']);before=data['planes'][index]
        if any(plane[k]!=v for k,v in before.items() if k!='plans'):
            raise ValueError('反馈越过布局边界修改原机体身份或参数')
        for mask,plan in enumerate(plane['plans'][1:],1):
            occupied={(k,i) for k,indices in enumerate(plan['selected']) for i in indices}
            borrowed=plan.get('borrowed_positions',[])
            for b in borrowed:
                if b['pool']!=2 or (b['pool'],b['socket']) in occupied:raise ValueError('反馈借位重复占用')
                occupied.add((b['pool'],b['socket']))
            if plane['code']=='su27m':
                expected=[]
                if mask in (3,7):expected=[dict(kind=0,pool=2,socket=7),dict(kind=0,pool=2,socket=6)]
                if mask&2:expected.append(dict(kind=1,pool=2,socket=0))
                if borrowed!=expected:raise ValueError('Su-27M借位超出四枚XLAA/双LGPB限定')
                if mask&1 and len(plan['selected'][0])+sum(b['kind']==0 for b in borrowed)!=4:
                    raise ValueError('Su-27M含XLAA的组合必须保留四枚')
            if plane['code']=='j15t' and mask&4 and any(i in (4,5) for i in plan['selected'][0]):
                raise ValueError('J-15T有EML时不得使用机腹导弹位')
            for k,variant in enumerate(plan['variants']):
                if variant>=136 and (variant>=len(all_assets) or reports[all_assets[variant]]['source']!=plane['groups'][k]['rack']):
                    raise ValueError('反馈派生挂架与原生资源池不符')
        data['planes'][index]=deepcopy(plane)
    data['assets'].extend(additions);data['collision_preservation'].extend(deepcopy(record['collision_preservation']))
