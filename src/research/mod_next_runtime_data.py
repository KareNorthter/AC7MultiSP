"""接续46布局/139资源；第二批准确类、资源和七组合按来源逐项准入。"""
from copy import deepcopy
import hashlib,json

if __package__:
    from .j15t_runtime_data import baseline_without_f22_geometry
else:
    from j15t_runtime_data import baseline_without_f22_geometry

RECEIPT='mod-next-runtime-source-20261105.json'
GEOMETRY='mod-next-geometry-review-20261105.json'
SU37U_PERSISTENT='su37u-hgp-persistent-mesh-20261105.json'


def apply_su37u_persistent_mesh(planes,root):
    """持久池占位网格与投射物分开；仅接受Su-37U现场已核的准确资源及包。"""
    record=json.loads((root/'evidence'/SU37U_PERSISTENT).read_text(encoding='utf-8'));rule=record['runtime_override']
    aliases=[dict(mesh='w_bullet_SM',mesh_package='/Game/Vehicles/Weapons/w_bullet/w_bullet_SM')]
    codes=['su37u','su37u_s01','su37u_s11','su37u_s12']
    if record['schema']!=1 or rule['native_code']!='su37u' or rule['pool']!=1 or rule['profile_codes']!=codes or rule['persistent_mesh_alternatives']!=aliases:
        raise ValueError('Su-37U持久模型现场契约越界')
    selected=[p for p in planes if p['native_code']=='su37u']
    if [p['code'] for p in selected]!=codes or sum(len(p['pawn_classes']) for p in selected)!=14 or rule['exact_pawn_classes']!=14:
        raise ValueError('Su-37U准确布局或皮肤契约改变')
    for p in selected:
        g=p['groups'][1]
        expected=dict(weapon_class='plwp_hgp_x0_C',weapon_package='/Game/Blueprint/Weapons/Player/Base/plwp_hgp_x0',
            rack='su37u_SWP2_SM',rack_package='/Game/Vehicles/Aircraft/su37u/su37u_SWP2_SM',
            source_mesh='w_hgp_bullet_SM',source_mesh_package='/Game/Vehicles/Weapons/w_hgp_bullet/w_hgp_bullet_SM',
            sockets=['sp21','sp22','sp23','sp24'])
        actual=dict(weapon_class=g['class'],weapon_package=g['class_package'],rack=g['rack'],rack_package=g['rack_package'],
            source_mesh=g['mesh'],source_mesh_package=g['mesh_package'],sockets=g['sockets'])
        if actual!=expected or any(rule[k]!=v for k,v in expected.items()) or not all(g[k] for k in ['fixed','gun_pod','mapped_fixed']):
            raise ValueError('Su-37U HGP原生类、挂架或网格来源改变')
        g['persistent_mesh_alternatives']=deepcopy(aliases)

def append_next(data,root):
    path=root/'evidence'/RECEIPT;r=json.loads(path.read_text(encoding='utf-8'))
    geometry=json.loads((root/'evidence'/GEOMETRY).read_text(encoding='utf-8'))
    digest=hashlib.sha256(json.dumps(baseline_without_f22_geometry(data,root),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    if len(data['planes'])!=46 or len(data['assets'])!=139 or data['assets']!=r['baseline_assets'] or digest!=r['baseline_sha256']:
        raise ValueError('第二批原布局/资源基线改变')
    if geometry['runtime_source_sha256']!=hashlib.sha256(path.read_bytes()).hexdigest() or [p['code'] for p in r['planes']]!=[p['code'] for p in geometry['rows']]:
        raise ValueError('第二批几何资格与运行来源不一致')
    reports={a['recipe']['name']:a for a in r['resource_reports']};audits={a['asset']:a for a in r['resource_audits']}
    names=data['assets']+r['appended_assets']
    if len(set(names))!=len(names) or set(reports)!=set(r['appended_assets']) or set(audits)!=set(reports):raise ValueError('第二批资源缺项或重名')
    for name in reports:
        a,b=reports[name],audits[name]
        translated=name=='MSP_mod_active_lagm_inboard_pair_n3' and a['recipe'].get('kind')=='symmetric_support_translation' and a['recipe'].get('target_abs_y')==21
        fields=('all_exports_payload_roundtrip','registered_translation_bytes_only','indices_materials_collision_preserved','socket_names_and_count_preserved') if translated else ('all_exports_payload_preserved','non_index_bytes_preserved','sockets_and_materials_preserved')
        if not all(a.get(k) is True for k in ('asset_roundtrip','renamed_ac7_roundtrip')+fields) or not b['passed'] or b['errors'] or a['encoded_hashes']!=b['encoded_hashes']:
            raise ValueError('第二批完整载荷/引用不符：'+name)
    classes=set()
    for p,review in zip(r['planes'],geometry['rows']):
        if not p['next_batch'] or len(p['groups'])!=3 or len(p['plans'])!=8 or len(review['combinations'])!=7:raise ValueError('第二批三池/七组合缺项')
        for pawn in p['pawn_classes']:
            key=pawn['name'],pawn['package']
            if key in classes or not pawn['package'].endswith('/'+pawn['name'][:-2]):raise ValueError('第二批准确类重复或包不符')
            classes.add(key)
        for mask,plan in enumerate(p['plans'][1:],1):
            check=review['combinations'][mask-1]
            if check['mask']!=mask or check['cross_weapon_contacts'] or check['borrowed_weapon_contacts'] or check.get('borrowed_body_contacts') or check.get('relocated_body_contacts'):raise ValueError('第二批静态接触未结案')
            if plan.get('native_only'):
                if not check.get('native_only'):raise ValueError('第二批原生退让不一致')
                continue
            occupied=set()
            if plan.get('socket_transform_overrides'):
                if p['native_code']!='active' or mask not in (5,7) or plan['variants'][2]!=names.index('MSP_mod_active_lagm_inboard_pair_n3') or set(plan['socket_transform_overrides'])!={'2'}:
                    raise ValueError('挂点内移超出ACTIVE限定')
                for socket in plan['socket_transform_overrides']['2']:
                    if abs(abs(socket['RelativeLocation']['RelativeLocation']['Y'])-21)>1e-5:raise ValueError('ACTIVE对称内移位置改变')
            for k,indices in enumerate(plan['selected']):
                g=p['groups'][k]
                if len(indices)!=len(set(indices)) or any(not 0<=i<len(g['sockets']) for i in indices):raise ValueError('第二批Socket越界或重复')
                occupied.update((k,i) for i in indices);variant=plan['variants'][k]
                if variant>=0 and (not 139<=variant<len(names) or reports[names[variant]]['source'].casefold()!=g['rack'].casefold()):raise ValueError('第二批分区来源不符')
                if g['gun_pod'] and (not g['fixed'] or not g['mapped_fixed'] or g['skeletal']):raise ValueError('第二批炮舱超出静态架契约')
                if g['gun_pod'] and mask&(1<<k):
                    signs=set()
                    for i in indices:
                        v=g['socket_transforms'][i]['RelativeLocation']
                        while 'Y' not in v:v=next(iter(v.values()))
                        signs.add(v['Y']>0)
                    if len(signs)!=2 and not (p['native_code']=='y141' and mask in (3,6)):
                        raise ValueError('第二批炮舱须左右对称，受限Yak双挂除外')
            for b in plan.get('borrowed_positions',[]):
                k,pool,i=b['kind'],b['pool'],b['socket'];key=pool,i
                if key in occupied or k==pool or not (plan.get('full_borrowed_kinds',0)&(1<<k)) or p['groups'][k]['fixed'] or p['groups'][pool]['fixed'] or not 0<=i<len(p['groups'][pool]['sockets']):raise ValueError('第二批借位未完整登记')
                occupied.add(key)
            if mask not in (1,2,4) and len(occupied)>64:raise ValueError('第二批物理映射超过容量')
    if len(classes)!=195:raise ValueError('第二批准确类总数改变')
    apply_su37u_persistent_mesh(r['planes'],root)
    data['planes'].extend(deepcopy(r['planes']));data['assets'].extend(r['appended_assets']);data['collision_preservation'].extend(deepcopy(r['collision_preservation']))
    if __package__:
        from .su30mkm_gpb_runtime_data import append_clearance
    else:
        from su30mkm_gpb_runtime_data import append_clearance
    append_clearance(data,root)
    if __package__:
        from .mod_visual_feedback_runtime_data import append_feedback
    else:
        from mod_visual_feedback_runtime_data import append_feedback
    append_feedback(data,root)
    if __package__:
        from .su25tm_review_runtime_data import append_review
    else:
        from su25tm_review_runtime_data import append_review
    append_review(data,root)
    if __package__:
        from .j15t_static_lasm_runtime_data import apply_static_lasm
    else:
        from j15t_static_lasm_runtime_data import apply_static_lasm
    apply_static_lasm(data,root)
    if __package__:
        from .mod_flight_feedback_runtime_data import apply_flight_feedback
    else:
        from mod_flight_feedback_runtime_data import apply_flight_feedback
    apply_flight_feedback(data,root)
    if __package__:
        from .mod_f18c_rack_runtime_data import apply_rack_review
    else:
        from mod_f18c_rack_runtime_data import apply_rack_review
    apply_rack_review(data,root)
