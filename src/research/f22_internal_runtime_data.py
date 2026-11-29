"""将F-22现场核对的网格骨序与内外布局追加至多挂源码表。"""
import copy
import hashlib
import json


def append_f22_internal(data, root):
    record = json.loads((root/'evidence/f22-internal-runtime-source-20261029.json').read_text(encoding='utf-8'))
    if (record['schema'] != 1 or record['status'] != 'runtime_source_candidate_not_validated'
            or len(data['planes']) != 33 or len(data['assets']) != 92
            or data['planes'][-1]['code'] != 'pkfa' or any(p['code'] == 'f22a' for p in data['planes'])):
        raise ValueError('F-22整合的33机/92资源基线改变')
    for key in ('design', 'observation'):
        if hashlib.sha256((root/record[key]).read_bytes()).hexdigest() != record[key+'_sha256']:
            raise ValueError('F-22候选证据已变化')
    design = json.loads((root/record['design']).read_text(encoding='utf-8'))
    observation = json.loads((root/record['observation']).read_text(encoding='utf-8'))
    plane = copy.deepcopy(design['plane_candidate'])
    if plane['code'] != 'f22a' or plane['local_pool'] != 2 or len(plane['plans']) != 8:
        raise ValueError('F-22候选机型或组合不完整')
    # 侧舱独占8AAM时，腹舱另一种兵装使用六个原生位置；共舱仍保持内二外四。
    for mask, kind, sockets in ((5, 0, (13, 12, 11, 10, 5, 4)),
                                (6, 1, (11, 10, 5, 4, 13, 12))):
        plan = plane['plans'][mask]
        if (plan['selected'][kind] or plan.get('full_borrowed_kinds') != 1 << kind
                or [p['socket'] for p in plan['borrowed_positions']] != list(sockets[:len(plan['borrowed_positions'])])
                or any(p['kind'] != kind or p['pool'] != 2 for p in plan['borrowed_positions'])):
            raise ValueError('F-22双SP腹舱原始供位改变')
        plan['borrowed_positions'] = [{'kind': kind, 'pool': 2, 'socket': socket} for socket in sockets]
    plane['groups'][2]['bones'] = observation['live_observation']['mesh_bones']
    pose = record['closed_side_pose']
    if [p['index'] for p in pose] != observation['live_observation']['side_candidates'] or any(
            plane['groups'][2]['bones'][p['index']]['name'] != p['name'] for p in pose):
        raise ValueError('F-22侧舱骨序或关闭姿态不符')
    plane['closed_side_pose'] = pose
    feedback = json.loads((root/'evidence/f22-feedback-animation-endpoints-20261029.json').read_text(encoding='utf-8'))
    if (feedback['schema'] != 1 or feedback['raw_record_sha256'] != observation['live_observation']['capture_sha256']
            or [p['index'] for p in feedback['side_pose']] != observation['live_observation']['side_candidates']
            or len(feedback['body_bones']) != 50 or len(feedback['body_pose']) != 9):
        raise ValueError('F-22反馈姿态来源或骨数改变')
    plane['body']['bones'] = feedback['body_bones']
    plane['body']['feedback_pose'] = feedback['body_pose']
    plane['feedback_side_pose'] = feedback['side_pose']
    racks = json.loads((root/'evidence/f22-rack-retraction-endpoints-20261029.json').read_text(encoding='utf-8'))
    rack_pose = racks['rack_belly_pose']
    side_indices = {p['index'] for p in feedback['side_pose']}
    rack_indices = [p['index'] for p in rack_pose]
    if (racks['schema'] != 1 or racks['source_capture_sha256'] != feedback['raw_record_sha256']
            or len(rack_pose) != 15 or len(set(rack_indices)) != 15
            or set(rack_indices) != set(range(1, 30)) - side_indices or any(
                plane['groups'][2]['bones'][p['index']]['name'] != p['name'] or len(p.get('keys', [])) != 5
                or p['keys'][0]['alpha'] != 0 or p['keys'][-1]['alpha'] != 1
                or any(a['alpha'] >= b['alpha'] for a, b in zip(p['keys'], p['keys'][1:]))
                for p in rack_pose)):
        raise ValueError('F-22腹部供位架端点、骨序或关键点改变')
    plane['feedback_rack_belly_pose'] = racks['rack_belly_pose']
    pods = json.loads((root/'evidence/f22-unselected-pods-20261102.json').read_text(encoding='utf-8'))
    if (pods['schema'] != 1 or pods['mesh'] != 'f22a_SWP3' or not pods['rigid_vertices_only']
            or not pods['single_bone_triangles_only'] or len(pods['exterior_bones']) != 15
            or {b['index'] for b in pods['exterior_bones']} != side_indices | {0}
            or set(pods['belly_socket_bones']) != {f'sp{i}' for i in range(39,45)}
            or not set(pods['belly_socket_bones'].values()) <= {b['name'] for b in rack_pose}
            or any(plane['groups'][2]['bones'][b['index']]['name'] != b['name'] for b in pods['exterior_bones'])):
        raise ValueError('F-22翼下几何的刚性骨隔离资格改变')
    plane['external_pod_bones'] = pods['exterior_bones']
    plane['belly_socket_bones'] = pods['belly_socket_bones']
    data['planes'].append(plane)
    return data
