"""J-15T两套原包身份、固定炮体和独立七组合；只读取任务原料。"""
import base64
import hashlib
import json
from pathlib import Path

from summarize_mount_assets import properties
from survey_aircraft_mounts import reference_bones
from read_cooked_skeletal_mount import read_skeletal_mesh, reference_component, skin_points
from analyze_sp_switch_animations import animation_tracks, poses
from split_static_mount_asset import parse_mesh


AUTHOR_SOURCE = dict(url='https://www.nexusmods.com/acecombat7skiesunknown/mods/3738',
    checked='2026-11-04', author='Urvopteryx', page_version='2.0.', page_updated='2026-09-19',
    local_version='本机原包未带可读版本号，按PAK/资源摘要限定，不直接推定等同网页最新版',
    standard=['XLAA (PL-15)', 'LASM (YJ-91)', '2EML (PJC-X02)'],
    type2=['HCAA (PL-15)', 'LAAM (PL-17?)', 'LASM (YJ-91)'],
    type2_skin_numbers=[7, 8, 10], type2_skin_indices=[6, 7, 9],
    other_features='Q4MSL可连续发射四次；识别黄/未知目标更快；2EML两发、高伤害、长冷却；XLAA/HCAA制导增强',
    long_press='作者正文未说明，未知', player_names_verified='仅核作者名称，未逐项核对本Mod选装/HUD/F6显示',
    eml_policy='用户指定与Su-35SX相同，固定展开静态展示，保留原生双发和性能参数')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def profiles(source):
    manifest = json.loads((source/'manifest.json').read_text(encoding='utf-8'))
    inspections = json.loads((source/'inspection.json').read_text(encoding='utf-8'))
    inspected = {p['code']: p for p in inspections}
    def load(code, package):
        row, = [r for r in manifest if r['code']==code and r['package']==package]
        path = Path(row['json'])
        if digest(path) != row['json_sha256']:
            raise ValueError('J-15T原料变化：'+package)
        return json.loads(path.read_text(encoding='utf-8-sig'))
    def named(code, name):
        row, = [r for r in manifest if r['code']==code and Path(r['package']).name==name]
        return load(code, row['package']), row['package']
    signatures = {('plwp_4aam_c1_C','plwp_lasm_yj91_C','plwp_eml_pjc0_C'):'j15t',
                  ('plwp_hcaa_c0_C','plwp_laam_c2_C','plwp_lasm_yj91_C'):'j15t_type2'}
    pawn_classes = {key:[] for key in signatures.values()}
    for p in inspections:
        signature = tuple(g['config']['WeaponClass']['name'] for g in p['groups'])
        if signature not in signatures:
            raise ValueError('未登记的J-15T皮肤配装：'+p['code'])
        representative=inspected['j15t' if signatures[signature]=='j15t' else 'j15t_s06']
        for actual,expected in zip(p['groups'],representative['groups']):
            for key in ('component_class','StaticMesh','SkeletalMesh','RelativeLocation','RelativeRotation','RelativeScale'):
                if actual['component'].get(key)!=expected['component'].get(key):
                    raise ValueError('J-15T同配装皮肤改变挂架或变换：'+p['code']+'/'+key)
            if actual['config']['WeaponClass']!=expected['config']['WeaponClass'] or actual['defaults']!=expected['defaults']:
                raise ValueError('J-15T同配装皮肤改变兵装类或原生默认值：'+p['code'])
        if p['context'][0]['mesh']!=representative['context'][0]['mesh']:
            raise ValueError('J-15T同配装皮肤改变本体网格：'+p['code'])
        package = p['pawn_chain'][0]
        pawn_classes[signatures[signature]].append(dict(name=Path(package).name+'_C', package=package))
    if len(pawn_classes['j15t'])!=11 or len(pawn_classes['j15t_type2'])!=3:
        raise ValueError('J-15T基础类及十三种皮肤分配改变')
    output = []
    for code, source_code in [('j15t','j15t'), ('j15t_type2','j15t_s06')]:
        raw = inspected[source_code];groups = []
        for k, g in enumerate(raw['groups']):
            component = g['component'];skeletal = component['component_class']=='SkeletalMeshComponent'
            ref = component.get('SkeletalMesh') or component['StaticMesh']
            visible = next((m for m in g['meshes'] if m['object']=='Static Mesh' and m['package']), None)
            emitter = code=='j15t' and k==2
            group = dict(**{'class':g['config']['WeaponClass']['name']},
                class_package=g['config']['WeaponClass']['package'], rack=ref['name'], rack_package=ref['package'],
                mesh=visible['name'] if visible else None, mesh_package=visible['package'] if visible else None,
                sockets=[s['SocketName'].lower() for s in g['sockets']], window=g['defaults']['MaxLoadedCount'],
                fixed=emitter, launcher=False, skeletal=skeletal, static_emitter=emitter,
                skeletal_mount=skeletal and not emitter)
            if skeletal:
                model = read_skeletal_mesh(load(source_code, ref['package']), ref['name'])
                group['bones'] = [dict(name=b['name'], parent=b['parent']) for b in model['bones']]
                _, group['skeleton_package'] = named(source_code, ref['name']+'_Skeleton')
                group['skeleton'] = ref['name']+'_Skeleton'
                if emitter:
                    group['sockets'] = ['sp31','sp32']
                else:
                    reference = reference_component(model['bones'])
                    group['sockets'] = ['sp21','sp22','sp23','sp24']
                    points = {b['name']:reference[i] for i,b in enumerate(model['bones'])}
                    group['socket_transforms'] = [dict(SocketName=name, RelativeLocation=dict(zip(('X','Y','Z'),points[name][0])),
                        Quaternion=points[name][1]) for name in group['sockets']]
                    # 整份LASM架只由不参与开合的自身网格骨承载；不接管动画或拆写骨数组。
                    if any(s['bone_map']!=[1] for lod in model['lods'] for s in lod['sections']):
                        raise ValueError('J-15T第二套LASM载体蒙皮改变')
            groups.append(group)
        plans = [None]+[dict(selected=[list(range(len(g['sockets']))) if mask&(1<<k) and not g['fixed'] else []
                        for k,g in enumerate(groups)], racks=mask, variants=[-1]*3) for mask in range(1,8)]
        if code=='j15t':
            plans[3]['selected'] = [[0,2,4,5],[2,3],[]]
            plans[5]['selected'] = [list(range(6)),[],[]]
            plans[6]['selected'] = [[],list(range(4)),[]]
            plans[7]['selected'] = [[0,2,4,5],[2,3],[]]
        else:
            plans[3]['selected'] = [[0,2,4,5],[2,3],[]]
            plans[5]['selected'] = [[0,2,4,5],[],[2,3]]
            plans[6]['selected'] = [[],[0,1],[2,3]]
            plans[7]['selected'] = [[4,5],[0,1],[2,3]]
            # LAAM静态载体与LASM骨架载体逐三角面一致，复用分区后的LAAM载体呈现LASM支撑。
            plans[5]['racks'] = 3;plans[6]['racks'] = 2;plans[7]['racks'] = 3
        plane = dict(code=code, source_code=source_code, native_code='j15t', asset_code='j15t',
            pawn_classes=pawn_classes[code], groups=groups, plans=plans, mod_external=True, requires_no_collision=True)
        body_ref = raw['context'][0]['mesh']
        body = read_skeletal_mesh(load(source_code, body_ref['package']), body_ref['name'])
        plane['body_geometry'] = dict(complete=body['complete'], lods=len(body['lods']),
            vertex_count=sum(len(l['points']) for l in body['lods']))
        if code=='j15t':
            skeleton, skeleton_package = named(source_code, 'j15t_SWP3_Skeleton')
            bones = reference_bones(skeleton, next(e for e in skeleton['Exports'] if e['ObjectName']=='j15t_SWP3_Skeleton'))
            sequence, sequence_package = named(source_code, 'j15t_SWP3_Anim')
            tracks, summary = animation_tracks(sequence, bones)
            if len(bones)!=8 or set(tracks)!=set(range(8)) or summary['frames']!=101:
                raise ValueError('J-15T双EML原序列骨架改变')
            full = poses(bones, tracks, summary['frames'])[-1]
            animation, animation_package = named(source_code, 'j15t_SWP3_AnimBP')
            default = next(e for e in animation['Exports'] if e['ObjectName'].startswith('Default__'))
            node, = [key for key in properties(default) if key.startswith('AnimGraphNode_FlightEngineBlend')]
            plane['static_pose'] = dict(pool=2, code='j15t', node=node, length=summary['asset_length'],
                sequence='j15t_SWP3_Anim', sequence_package=sequence_package,
                animation='j15t_SWP3_AnimBP_C', animation_package=animation_package,
                skeleton='j15t_SWP3_Skeleton', skeleton_package=skeleton_package,
                bones=groups[2]['bones'], emitter_bones=['sp31','sp32'])
            plane['fixed_eml_pose'] = dict(sample_index=100, summary=summary,
                pose=[dict(name=b['name'], parent=b['parent'], component_position=full[i][0],
                           component_rotation=full[i][1]) for i,b in enumerate(bones)])
        else:
            static = load(source_code, groups[1]['rack_package'])
            se = next(e for e in static['Exports'] if e['ObjectName']==groups[1]['rack'])
            sl = parse_mesh(base64.b64decode(se['Extras']))['lods'][0]
            sk = read_skeletal_mesh(load(source_code, groups[2]['rack_package']), groups[2]['rack'])
            kl = sk['lods'][0];reference = reference_component(sk['bones'])
            pts = skin_points(sk, kl, {b['name']:reference[i] for i,b in enumerate(sk['bones'])})
            def canonical(points, indices):
                triangles = [tuple(sorted(tuple(round(float(c),3) for c in points[i]) for i in indices[t:t+3]))
                             for t in range(0,len(indices),3)]
                return hashlib.sha256(json.dumps(sorted(triangles), separators=(',',':')).encode()).hexdigest()
            a = canonical(sl['points'],sl['buffers'][0]['values']);b = canonical(pts,kl['indices'])
            if a!=b:
                raise ValueError('J-15T的LAAM/LASM载体三角面不同，拒绝借用载体')
            plane['carrier_bridge'] = dict(from_pool=1, to_pool=2, triangle_sha256=a,
                triangle_count=len(kl['indices'])//3, quantization=0.001,
                meaning='仅复用几何一致的可见载体；LASM弹体和真实发射仍用自身骨挂点')
        output.append(plane)
    return output
