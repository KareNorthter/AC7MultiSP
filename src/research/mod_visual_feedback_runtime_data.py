"""三机反馈的准确布局及资源准入；F-8E仅保留停用的研究槽，旧编号不移动。"""
from copy import deepcopy
import hashlib,json

if __package__:
    from .j15t_runtime_data import baseline_without_f22_geometry
else:
    from j15t_runtime_data import baseline_without_f22_geometry

RUNTIME='mod-visual-feedback-runtime-20261105.json'
GEOMETRY='mod-visual-feedback-geometry-20261105.json'
SPECIALIZED='mod-visual-feedback-specialized-20261105.json'


def append_feedback(data,root):
    path=root/'evidence'/RUNTIME;r=json.loads(path.read_text(encoding='utf-8'))
    digest=hashlib.sha256(json.dumps(baseline_without_f22_geometry(data,root),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if len(data['planes'])!=93 or len(data['assets'])!=202 or data['assets']!=r['baseline_assets'] or digest!=r['baseline_sha256']:
        raise ValueError('三机反馈必须接续MKM避让及Su-37U修订后的202资源基线')
    names=r['appended_assets']
    if len(names)!=9 or len(set(names))!=9 or set(names)&set(data['assets']) or len(r['resource_reports'])!=9 or len(r['resource_audits'])!=9:
        raise ValueError('三机反馈独立挂架缺项或重名')
    for name,report,audit in zip(names,r['resource_reports'],r['resource_audits']):
        if report['recipe']['name']!=name or audit['asset']!=name or not audit['passed'] or audit['errors'] or report['encoded_hashes']!=audit['encoded_hashes']:
            raise ValueError('反馈挂架完整cooked引用不符')
        if not all(report.get(k) is True for k in ['asset_roundtrip','renamed_ac7_roundtrip','all_exports_payload_preserved','non_index_bytes_preserved','sockets_and_materials_preserved']):
            raise ValueError('反馈挂架完整载荷、Socket或材质改变')
    geometry=json.loads((root/'evidence'/GEOMETRY).read_text(encoding='utf-8'));special=json.loads((root/'evidence'/SPECIALIZED).read_text(encoding='utf-8'))
    for review in [geometry,special]:
        if review['runtime_source_sha256']!=hashlib.sha256(path.read_bytes()).hexdigest() or review['disabled_profiles']!=['f08e','f08e_s01']:
            raise ValueError('三机反馈静态来源或撤除范围改变')
    codes=['f15n2','f15n2_s01','f15n2_s08','fck1','fck1_s01']
    if [p['code'] for p in geometry['rows']]!=codes:raise ValueError('反馈几何遗漏准确配装')
    for row in geometry['rows']:
        if len(row['combinations'])!=7 or any(c['cross_weapon_contacts'] or c['borrowed_weapon_contacts'] or c['borrowed_body_contacts'] or c['relocated_body_contacts'] for c in row['combinations']):
            raise ValueError('反馈跨兵装静态接触未结案')
    if len(special['f15m'])!=9 or len(special['fck1'])!=3:raise ValueError('专项资格缺项')
    for row in special['f15m']:
        if row['cross_weapon_aabb_overlaps'] or row['agm_self_contacts'] or row['cross_rack_contacts'] or (row['mask']&1 and row['hvaa_rear_only'] is not True):
            raise ValueError('F-15M后腹或导轨避让未结案')
    for k,row in enumerate(special['fck1']):
        if row['pool']!=k or len(row['removed_fuel_shells'])!=[3,2,1][k] or any(not x['fully_hidden'] for x in row['removed_fuel_shells']):
            raise ValueError('F-CK-1C完整油箱移除未结案')
    planes={p['code']:p for p in data['planes']};seen=set();all_names=data['assets']+names
    reports={x['recipe']['name']:x for x in r['resource_reports']}
    for item in r['plan_overrides']:
        code,mask=item['code'],item['mask'];p=planes[code];old=p['plans'][mask];new=item['replacement']
        if code not in codes or mask not in ((5,6,7) if code.startswith('f15n2') else (3,5,6,7)) or (code,mask) in seen:
            raise ValueError('反馈超出授权混挂组合')
        seen.add((code,mask))
        wanted=deepcopy(old);wanted['selected']=deepcopy(new['selected']);wanted['variants']=new['variants'][:]
        if old!=item['expected'] or new!=wanted:raise ValueError('反馈原选位或无关计划字段改变')
        if code.startswith('f15n2'):
            counts=[len(x) for x in new['selected']]
            expected=({5:[2,0,12],6:[0,4,14],7:[2,4,6]} if code=='f15n2_s08' else {5:[2,0,6],6:[0,4,6],7:[2,2,6]})[mask]
            if counts!=expected:raise ValueError('F-15M模型数量改变')
            if mask&1 and new['selected'][0]!=([3,5] if code=='f15n2_s08' else [2,3]):raise ValueError('HVAA必须仅占机腹后侧')
        elif new['selected']!=old['selected'] or new['variants']!=[202+k if mask&(1<<k) else -1 for k in range(3)]:
            raise ValueError('F-CK-1C只允许混挂换入三个无油箱架')
        for k,indices in enumerate(new['selected']):
            if len(indices)!=len(set(indices)) or any(not 0<=i<len(p['groups'][k]['sockets']) for i in indices):raise ValueError('反馈原生挂点越界')
            variant=new['variants'][k]
            if variant>=202 and (variant>=211 or reports[all_names[variant]]['source']!=p['groups'][k]['rack']):raise ValueError('反馈分区架来源不符')
        p['plans'][mask]=deepcopy(new)
    if len(seen)!=17:raise ValueError('反馈计划数量缺项')
    for code in ['f08e','f08e_s01']:
        p=planes[code]
        if len({(g['mesh'],g['mesh_package']) for g in p['groups']})!=1:raise ValueError('F-8E同模型撤除依据改变')
        p['models_disabled']=True
        p['models_disabled_reason']='作者确认三种SP导弹模型相同，撤除多SP模型接入；保留旧方案与资源作为研究'
    data['assets'].extend(names);data['collision_preservation'].extend(deepcopy(r['collision_preservation']))
