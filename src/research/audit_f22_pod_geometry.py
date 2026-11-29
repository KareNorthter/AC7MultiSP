"""只读核对F-22翼下几何与腹舱的蒙皮隔离，生成资格记录，不修改资源。"""
import argparse
import hashlib
import json
from pathlib import Path

from read_cooked_skeletal_mount import read_skeletal_mesh

SOURCE_SHA256 = '7f84895ddb857d747c09271719201152ec726fa5fc743509f11f41b966a379e9'


def audit(source):
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError('原版F-22供位架来源改变')
    mesh = read_skeletal_mesh(json.loads(raw.decode('utf-8')), 'f22a_SWP3')
    if len(mesh['bones']) != 30 or [m['slot'] for m in mesh['materials']] != ['f22a_00_Inst', 'w_wpod_x0_Inst']:
        raise ValueError('原网格骨架或材质布局改变')
    outside, inside, reports = set(), set(), []
    for lod in mesh['lods']:
        owners = {}
        for section in lod['sections']:
            for vertex in range(section['start'], section['start'] + section['vertices']):
                weights = [(section['bone_map'][bone], weight) for bone, weight in lod['weights'][vertex] if weight]
                if len(weights) != 1 or weights[0][1] != 255:
                    raise ValueError('存在混合蒙皮，不能按独立组件空间骨缩放隐藏')
                bone = weights[0][0]
                owners[vertex] = bone
                y = abs(lod['points'][vertex][1])
                if y <= 9:
                    inside.add(bone)
                elif y >= 29:
                    outside.add(bone)
                else:
                    raise ValueError('内外几何间出现未确认顶点')
        counts = {'exterior_triangles': 0, 'interior_triangles': 0}
        for offset in range(0, len(lod['indices']), 3):
            bones = {owners[v] for v in lod['indices'][offset:offset + 3]}
            if len(bones) != 1:
                raise ValueError('存在跨骨三角面，零缩放可能留下拉伸面')
            bone = next(iter(bones))
            counts['exterior_triangles' if bone in outside else 'interior_triangles'] += 1
        reports.append({'vertices': len(lod['points']), 'sections': len(lod['sections']), **counts})
    if outside & inside or len(outside) != 15 or len(inside) != 15 or outside | inside != set(range(30)):
        raise ValueError('内外骨集合不是互斥完整分区')
    skeleton = source.with_name('f22a_SWP3_Skeleton.json')
    skeleton_raw = skeleton.read_bytes()
    sockets = {}
    for export in json.loads(skeleton_raw.decode('utf-8'))['Exports']:
        fields = {p['Name']: p.get('Value') for p in export.get('Data', [])}
        if fields.get('SocketName') in [f'sp{i}' for i in range(39, 45)]:
            sockets[fields['SocketName']] = fields['BoneName']
    if len(sockets) != 6 or any(name not in {mesh['bones'][i]['name'] for i in inside} for name in sockets.values()):
        raise ValueError('腹舱Socket落入外部骨或有缺项')
    return {'schema': 1, 'date': '2026-11-02', 'status': 'source_candidate_not_gameplay_validated',
            'source_json_sha256': SOURCE_SHA256, 'mesh': 'f22a_SWP3', 'lods': reports,
            'skeleton_json_sha256': hashlib.sha256(skeleton_raw).hexdigest(), 'belly_socket_bones': sockets,
            'exterior_bones': [{'index': i, 'name': mesh['bones'][i]['name']} for i in sorted(outside)],
            'interior_bones': [{'index': i, 'name': mesh['bones'][i]['name']} for i in sorted(inside)],
            'rigid_vertices_only': True, 'single_bone_triangles_only': True,
            'rule': '只在QAAM+XSDB(mask3)使用原SWP3供位时，令外部骨的已求值组件空间缩放为0；不递归隐藏Body，不改腹舱骨和Socket。',
            'scene_evidence': {'pid': 32440, 'version': '2.27.1 beta1', 'aircraft': 'f22a',
                               'configs': [0, 1, -1], 'kinds_mask': 3, 'rack_mask': 4,
                               'raw_snapshot': 'E:/AC7_MultiSP/Temp/tasks/20261101-f22-unselected-pods/racks-32440.json'},
            'compiled': False, 'tests_run': False, 'installed': False, 'gameplay_validated': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.source)
    with args.output.open('x', encoding='utf-8', newline='\n') as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write('\n')
    print(json.dumps({'lods': result['lods'], 'exterior_bones': len(result['exterior_bones'])}, ensure_ascii=False))
