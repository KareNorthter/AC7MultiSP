"""第二批准确皮肤配装、局部固定姿态及原生挂点；不推测未登记皮肤。"""
from copy import deepcopy
from pathlib import Path
import hashlib,json,re
from mod_next_catalog import BASES
from mod_next_source import reference
from summarize_mount_assets import properties
from read_cooked_skeletal_mount import read_skeletal_mesh,reference_component
from survey_aircraft_mounts import reference_bones,vector
from analyze_sp_switch_animations import animation_tracks,poses

def merged_signature(row):
    return json.dumps(dict(body=row['context'][0]['mesh'],groups=[dict(config=g['config'],defaults=g['defaults'],
        component={k:v for k,v in g['component'].items() if k!='AnimClass'}) for g in row['groups']]),sort_keys=True)

def animation(source,code,pool,rack):
    mesh=read_skeletal_mesh(source.load(code,rack['package']),rack['name'])
    skeleton=next(reference(source.load(code,rack['package']),properties(e)['Skeleton']) for e in source.load(code,rack['package'])['Exports'] if e['ObjectName']==rack['name'])
    sk=source.load(code,skeleton['package']);bones=reference_bones(sk,next(e for e in sk['Exports'] if e['ObjectName']==skeleton['name']))
    common=dict(pool=pool,code='f18b3',skeleton=skeleton['name'],skeleton_package=skeleton['package'],
        bones=[dict(name=b['name'],parent=b['parent']) for b in bones],mesh_lods=len(mesh['lods']))
    if not any('Cover' in b['name'] for b in bones):
        # 特殊皮肤沿用了基础AnimClass，但网格无盖板且骨架不同；只核自身参考姿态，不套错误序列。
        full=reference_component(mesh['bones'])
        return dict(**common,mode='reference_guard',pose=[dict(name=b['name'],parent=b['parent'],
            component_position=full[i][0],component_rotation=full[i][1]) for i,b in enumerate(mesh['bones'])])
    ref=None
    for package in reversed(source.inspected[code]['pawn_chain']):
        doc=source.load(code,package)
        for exp in doc['Exports']:
            if exp['ObjectName']=='SWP'+str(pool+1)+'_GEN_VARIABLE':
                props=properties(exp)
                if props.get('AnimClass'):ref=reference(doc,props['AnimClass'])
    if not ref:raise ValueError('骨架挂架缺少准确AnimClass：'+code)
    doc=source.load(code,ref['package']);default=next(e for e in doc['Exports'] if e['ObjectName'].startswith('Default__'))
    nodes=[(k,v) for k,v in properties(default).items() if k.startswith('AnimGraphNode_FlightEngineBlend')]
    node,value=nodes[0] if len(nodes)==1 else (None,None)
    if node is None:raise ValueError('局部姿态不是单一FlightEngineBlend：'+code)
    seq=reference(doc,value['SequenceConfig']['Sequence']);sequence=source.load(code,seq['package'])
    se=next(e for e in sequence['Exports'] if e['ObjectName']==seq['name'])
    if reference(sequence,properties(se)['Skeleton'])!=skeleton:raise ValueError('盖板序列与自身骨架不一致：'+code)
    tracks,summary=animation_tracks(sequence,bones);full=poses(bones,tracks,summary['frames'])[-1]
    return dict(**common,mode='fixed_sequence',node=node,length=summary['asset_length'],
        animation=ref['name'],animation_package=ref['package'],sequence=seq['name'],sequence_package=seq['package'],
        pose=[dict(name=b['name'],parent=b['parent'],component_position=full[i][0],component_rotation=full[i][1]) for i,b in enumerate(bones)],
        sample_index=summary['frames']-1,summary=summary)

def profiles(source):
    signatures={};out=[]
    for code,raw in source.inspected.items():
        base=code.split('_s')[0]
        if base not in BASES:continue
        key=base,merged_signature(raw)
        if key in signatures:
            signatures[key]['pawn_classes'].append(dict(name=Path(raw['pawn_chain'][0]).name+'_C',package=raw['pawn_chain'][0]));continue
        profile=dict(code=code,source_code=code,native_code=base,asset_code=base,
            pawn_classes=[dict(name=Path(raw['pawn_chain'][0]).name+'_C',package=raw['pawn_chain'][0])],
            groups=[],plans=[None],mod_external=True,next_batch=True,requires_no_collision=True)
        for k,g in enumerate(raw['groups']):
            c=g['component'];rack=c.get('SkeletalMesh') or c['StaticMesh'];skeletal=c['component_class']=='SkeletalMeshComponent'
            wid=g['defaults'].get('WeaponID','');gun=wid=='EWeaponID::WID_mgp';fixed=gun or wid in ('EWeaponID::WID_tls','EWeaponID::WID_eml','EWeaponID::WID_plsl','EWeaponID::WID_ecm')
            visible=next((m for m in g['meshes'] if m['object']=='Static Mesh' and m['package']),None)
            group=dict(**{'class':g['config']['WeaponClass']['name']},class_package=g['config']['WeaponClass']['package'],
                rack=rack['name'],rack_package=rack['package'],mesh=visible['name'] if visible else None,mesh_package=visible['package'] if visible else None,
                window=g['defaults'].get('MaxLoadedCount',0),fixed=fixed,launcher=wid=='EWeaponID::WID_rkt',skeletal=skeletal,
                static_emitter=skeletal,skeletal_mount=False,mapped_fixed=gun,gun_pod=gun,
                sockets=[s['SocketName'].lower() for s in g['sockets']],socket_transforms=deepcopy(g['sockets']))
            if skeletal:
                pose=animation(source,code,k,rack);group['static_pose']=pose
                group['bones']=pose['bones'];group['skeleton']=pose['skeleton'];group['skeleton_package']=pose['skeleton_package']
                sockets=[p for p in pose['pose'] if re.fullmatch(r'sp\d+',p['name'],re.I)]
                group['sockets']=[p['name'].lower() for p in sockets]
                group['socket_transforms']=[dict(SocketName=p['name'],RelativeLocation=dict(zip('XYZ',p['component_position'])),Quaternion=p['component_rotation']) for p in sockets]
            if not group['sockets'] or (not fixed and not visible):raise ValueError('兵装缺少挂点或消耗弹网格：'+code+'/'+str(k))
            group['window_known']='MaxLoadedCount' in g['defaults'] # 未序列化的原生默认值保持未知，不猜装填窗口。
            profile['groups'].append(group)
        for mask in range(1,8):
            profile['plans'].append(dict(selected=[list(range(len(g['sockets']))) if mask&(1<<k) and (not g['fixed'] or g['gun_pod']) else [] for k,g in enumerate(profile['groups'])],racks=mask,variants=[-1]*3))
        body_ref=raw['context'][0]['mesh'];body=read_skeletal_mesh(source.load(code,body_ref['package']),body_ref['name'],allow_reference_scale=True)
        profile['body_geometry']=dict(complete=body['complete'],lods=len(body['lods']),vertex_count=sum(len(l['points']) for l in body['lods']))
        signatures[key]=profile;out.append(profile)
    return out
