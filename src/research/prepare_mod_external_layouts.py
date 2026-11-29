"""生成九机七组合离线布局和Su-35SX固定炮体姿态依据，不启用运行模型。"""
import argparse
import hashlib
import json
from pathlib import Path

from mod_external_layouts import LAYOUTS, LABELS, COMMON_PENDING
from summarize_mount_assets import properties
from survey_aircraft_mounts import reference_bones, vector
from analyze_sp_switch_animations import animation_tracks, poses

ROOT = Path(__file__).resolve().parents[2]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(source):
    manifest = json.loads((source/'manifest.json').read_text(encoding='utf-8'))
    inspected = {p['code']: p for p in json.loads((source/'inspection.json').read_text(encoding='utf-8'))}
    for row in manifest:
        if digest(Path(row['json'])) != row['json_sha256']:
            raise ValueError('提取后原料改变：'+row['package'])

    def load(code, name):
        rows = [r for r in manifest if r['code'] == code and Path(r['package']).name.casefold() == name.casefold()]
        if len(rows) != 1:
            raise ValueError('未取得唯一的精确资源：'+code+'/'+name)
        return json.loads(Path(rows[0]['json']).read_text(encoding='utf-8-sig'))

    skeleton = load('su35sx', 'su35sx_SWP3_Skeleton')
    se = next(e for e in skeleton['Exports'] if e['ObjectName'] == 'su35sx_SWP3_Skeleton')
    bones = reference_bones(skeleton, se)
    tracks, summary = animation_tracks(load('su35sx', 'su35sx_SWP3_Anim'), bones)
    if set(tracks) != set(range(len(bones))) or len(bones) != 9 or summary['frames'] != 101:
        raise ValueError('Su-35SX的已核炮体姿态结构改变')
    full = poses(bones, tracks, summary['frames'])[-1]
    names = [b['name'] for b in bones]
    if names.count('sp31') != 1:
        raise ValueError('Su-35SX缺少唯一的原生炮口骨')
    emitter = names.index('sp31')
    fixed_pose = dict(
        requested_by_user=True, mesh='su35sx_SWP3', skeleton='su35sx_SWP3_Skeleton',
        anim_blueprint='su35sx_SWP3_AnimBP', sequence='su35sx_SWP3_Anim',
        sample_index=100, animation_summary=summary,
        interpretation='原序列末键作为固定展示候选；离线采样不证明已在游戏中固定此姿态',
        presentation_policy='多SP模型开启且方案选入EML时保持固定炮体；不随MSL/SP互切播放动画',
        native_emitter_bone='sp31', emitter_reference_position=full[emitter][0],
        emitter_reference_rotation=full[emitter][1],
        native_socket_export_count=0, native_emitter_bone_count=1,
        gameplay_policy='保留原生EML武器类、Helios弹丸、伤害、冷却和发射门槛；炮体不套库存显隐',
        ownership_policy='仅租用SWP3炮体姿态，不冻结整机或公共舱门；关闭模型、取消EML、失败及换机归还',
        pose=[dict(index=i, name=b['name'], parent=b['parent'],
                   component_position=full[i][0], component_rotation=full[i][1],
                   local_position=tracks[i]['translation'][-1], local_rotation=tracks[i]['rotation'][-1])
              for i, b in enumerate(bones)])
    aircraft = []
    for code, layouts in LAYOUTS.items():
        inspected_plane = inspected[code]
        groups = []
        for k, group in enumerate(inspected_plane['groups']):
            ref = group['component'].get('SkeletalMesh') or group['component']['StaticMesh']
            sockets = []
            for socket in group['sockets']:
                sockets.append(dict(name=socket['SocketName'], position=vector(socket['RelativeLocation']),
                                    rotation=socket.get('RelativeRotation')))
            groups.append(dict(label=LABELS[code][1][k], weapon_class=group['config']['WeaponClass'],
                               rack=ref, component_class=group['component']['component_class'],
                               component_transform_overrides={key:val for key,val in group['component'].items()
                                                              if key.startswith('Relative')},
                               native_defaults=group['defaults'], sockets=sockets,
                               weapon_mesh=next((m for m in group['meshes'] if m['object']=='Static Mesh' and m['package']),None)))
        combinations = []
        for mask in range(1, 8):
            selected = layouts.get(mask, ['all' if mask & (1 << k) else [] for k in range(3)])
            chosen = []
            occupied = []
            for k, (group, wanted) in enumerate(zip(groups, selected)):
                available = {s['name']:s for s in group['sockets']}
                names = list(available) if wanted == 'all' else wanted
                if len(set(names)) != len(names) or any(n not in available for n in names):
                    raise ValueError('选位重复或不是本组真实Socket：'+code)
                fixed = code == 'su35sx' and k == 2 and bool(mask & 4)
                if bool(names or fixed) != bool(mask & (1 << k)):
                    raise ValueError('组合缺少兵装或引用了未选兵装：'+code)
                for name in names:
                    p = available[name]['position']
                    if any(sum((a-b)**2 for a,b in zip(p,q)) < 1 for q in occupied):
                        raise ValueError('两个弹体占用近乎相同的原生位置：'+code)
                    occupied.append(p)
                chosen.append(dict(pool=k, label=group['label'], sockets=names,
                                   capacity=len(names), fixed_presentation='su35sx_static_eml' if fixed else None))
            combinations.append(dict(mask=mask, assignments=chosen,
                native_single=mask in (1,2,4) and not (code=='su35sx' and mask==4),
                integration_allowed=False, status='layout_draft_pending_geometry_and_runtime_identity',
                capacity_changes_ammunition=False, dynamic_clearance_verified=False))
        aircraft.append(dict(code=code, name=LABELS[code][0],
                             author_page='https://www.nexusmods.com/acecombat7skiesunknown/mods/'+str(LABELS[code][2]),
                             groups=groups, combinations=combinations, pending=list(COMMON_PENDING)))
    used = [r for r in manifest if r['code'] in LAYOUTS]
    sources = [{k:v for k,v in r.items() if k not in ('json','pak')} for r in used]
    return dict(schema=1, date='2026-11-03', baseline='43ab4dbd389a23feb3449789ffd08240ad70b75a',
        status='offline_layout_drafts_not_runtime_enabled', aircraft=aircraft, fixed_eml_pose=fixed_pose,
        source_manifest_sha256=digest(source/'manifest.json'), sources=sources,
        deferred=[dict(code='active', reason='MGP与LAGM共占翼下位置；单吊舱持续双发、炮口和真实伤害尚未核对')],
        compiled=False, tests_run=False, installed=False, gameplay_tested=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = build(args.source.resolve(strict=True))
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    print('已生成九机63项组合草案和Su-35SX固定炮体末键依据；未启用运行模型')
