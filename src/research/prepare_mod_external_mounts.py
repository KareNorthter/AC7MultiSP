"""准备九机运行数据与独立挂架，核对实际编码及碰撞载荷；不编译、打包或安装。"""
import argparse
import base64
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

from mod_external_layouts import LAYOUTS
from split_static_mount_asset import load_mesh, split_geometry, run_converter
from audit_mount_socket_references import audit_document
from read_cooked_skeletal_mount import read_skeletal_mesh
from summarize_mount_assets import properties
from survey_aircraft_mounts import vector

ROOT = Path(__file__).resolve().parents[2]
W = 1000


def band(lo, hi, xlo=-W, xhi=W):
    return [xlo,lo,-W,xhi,hi,W]


def outside(n):
    return [band(-W,-n),band(n,W)]


# 每份资源只分离本身几何，Socket、材质和完整碰撞子对象保持。
PARTS = {
 'f14b': {
  'laam_wing_rear':(0,outside(20)+[band(-10,10,xhi=14)]),
  'laam_belly':(0,[band(-10,10)]),'laam_rear':(0,[band(-10,10,xhi=14)]),
  'gpb_front':(1,[band(-10,10,xlo=14)]),'gpb_belly':(1,[band(-10,10)]),
 },
 'rflc': {'qaam_outer_belly':(2,outside(39)+[band(-20,20)])},
 'su27m': {
  'xlaa_wing_rear':(0,outside(20)+[band(-5,5,xhi=0)]),
  'lgpb_front':(1,[band(-5,5)]),
  'hcaa_outer_inner':(2,outside(40)+[band(-20,-5),band(5,20)]),
  'hcaa_outer_inner_rear':(2,outside(40)+[band(-20,-5),band(5,20),band(-5,5,xhi=0)]),
 },
 'su27mks': {
  'saam_outer':(0,outside(40)), 'odmm_inner_mid_center':(1,[band(-40,40)]),
  'saam_outer_mid_center':(0,outside(25)+[band(-5,5)]),
  'odmm_outer_mid_center':(1,outside(25)+[band(-5,5)]),
  'odmm_mid_center':(1,[band(-40,-25),band(25,40),band(-5,5)]),
  'xlmm_inner':(2,[band(-20,20)]),
 },
 'f15cx': {
  'aam_outer':(0,outside(30)),
 },
 'f15d': {'ugb_belly':(2,[band(-10,10)])},
 'su27ub': {
  'ugb_inner':(0,[band(-55,55)]),'qaam_outer':(1,outside(55)),
  'saam_inner':(2,[band(-55,55)]),'saam_outer':(2,outside(55)),
  'qaam_outer_left':(1,[band(-W,-55)]),'saam_outer_right':(2,[band(55,W)]),
 },
 'su35sx': {
  'aam_outer':(0,outside(25)), 'aam_outer_inner':(0,outside(5)),
  'lasm_inner_center':(1,[band(-25,25)]),
  'lasm_outer_inner':(1,outside(5)), 'lasm_inner':(1,[band(-25,-5),band(5,25)]),
 },
}

USES = {
 'f14b': {3:['laam_wing_rear','gpb_front'],5:['laam_belly'],6:['gpb_belly'],7:['laam_rear','gpb_front']},
 'rflc': {5:['qaam_outer_belly'],7:['qaam_outer_belly']},
 'su27m': {3:['xlaa_wing_rear','lgpb_front'],5:['hcaa_outer_inner'],6:['hcaa_outer_inner_rear'],
            7:['xlaa_wing_rear','lgpb_front','hcaa_outer_inner']},
 'su27mks': {3:['saam_outer','odmm_inner_mid_center'],5:['saam_outer_mid_center','xlmm_inner'],
              6:['odmm_outer_mid_center','xlmm_inner'],7:['saam_outer','odmm_mid_center','xlmm_inner']},
 'f15cx': {3:['aam_outer'],7:['aam_outer']},
 'f15d': {5:['ugb_belly'],7:['ugb_belly']},
 'su27ub': {3:['ugb_inner','qaam_outer'],5:['ugb_inner','saam_outer'],6:['qaam_outer','saam_inner'],
             7:['ugb_inner','qaam_outer_left','saam_outer_right']},
 'su35sx': {3:['aam_outer','lasm_inner_center'],5:['aam_outer_inner'],6:['lasm_outer_inner'],7:['aam_outer','lasm_inner']},
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, data):
    with path.open('x',encoding='utf-8',newline='\n') as stream:
        json.dump(data,stream,ensure_ascii=False,indent=2)
        stream.write('\n')


def main(args):
    out = args.output.resolve()
    if not out.is_relative_to(ROOT/'Temp/tasks') or (out.exists() and not args.resume) or args.receipt.exists():
        raise ValueError('只使用本任务Temp和新回执；恢复中断时须明确指定resume')
    out.mkdir(parents=True,exist_ok=args.resume)
    manifest = json.loads((args.source/'manifest.json').read_text(encoding='utf-8'))
    inspected = {p['code']:p for p in json.loads((args.source/'inspection.json').read_text(encoding='utf-8'))}
    draft = json.loads((ROOT/'evidence/mod-external-layout-drafts-20261103.json').read_text(encoding='utf-8'))
    from build_runtime_mount_data import build
    baseline = build(include_mods=False)
    assets = list(baseline['assets'])
    by_asset = {}
    def source(code,package):
        row, = [r for r in manifest if r['code']==code and r['package']==package]
        path=Path(row['json'])
        if sha(path)!=row['json_sha256']:
            raise ValueError('原料JSON改变：'+package)
        return path
    reports, audits, collision, planes, bodies = [], [], [], [], []
    for code in LAYOUTS:
        original=inspected[code]
        body_ref=original['context'][0]['mesh']
        body_json=source(code,body_ref['package'])
        body=read_skeletal_mesh(json.loads(body_json.read_text(encoding='utf-8-sig')),body_ref['name'])
        bodies.append(dict(code=code,complete=body['complete'],lods=len(body['lods']),
            vertex_count=sum(len(l['points']) for l in body['lods']),json_sha256=sha(body_json)))
        groups=[]
        for k,g in enumerate(original['groups']):
            skeletal=g['component']['component_class']=='SkeletalMeshComponent'
            ref=g['component'].get('SkeletalMesh') or g['component']['StaticMesh']
            mesh=next((m for m in g['meshes'] if m['object']=='Static Mesh' and m['package']),None)
            groups.append(dict(**{'class':g['config']['WeaponClass']['name']},
                class_package=g['config']['WeaponClass']['package'],rack=ref['name'],rack_package=ref['package'],
                mesh=None if skeletal else mesh['name'],mesh_package=None if skeletal else mesh['package'],
                sockets=['sp31'] if skeletal else [s['SocketName'].lower() for s in g['sockets']],
                window=g['defaults'].get('MaxLoadedCount',0),fixed=skeletal,launcher=False,skeletal=skeletal,
                static_emitter=skeletal))
        variants={}
        for label,(pool,boxes) in PARTS.get(code,{}).items():
            group=groups[pool]
            path=source(code,group['rack_package'])
            doc,export,raw,mesh=load_mesh(path)
            split_geometry(raw,mesh,boxes)
            name='MSP_mod_'+code+'_'+label+'_r1'
            recipe=dict(name=name,aircraft=code,source_asset=path.stem,source_extras_sha256=hashlib.sha256(raw).hexdigest(),keep_boxes=boxes)
            recipe_path=out/(name+'-recipe.json')
            if not recipe_path.exists():save(recipe_path,recipe)
            elif json.loads(recipe_path.read_text(encoding='utf-8'))!=recipe:raise ValueError('已有配方变化：'+name)
            target=out/name
            if not target.exists():
                subprocess.run([sys.executable,'-X','utf8',str(ROOT/'src/research/split_static_mount_asset.py'),
                    '--source-json',str(path),'--recipe',str(recipe_path),'--output',str(target),
                    '--tools-root',str(args.tools_root)],check=True,capture_output=True)
            report=json.loads((target/'report.json').read_text(encoding='utf-8'))
            if report['recipe']!=recipe or not all(report.get(k) is True for k in
                    ('asset_roundtrip','renamed_ac7_roundtrip','all_exports_payload_preserved','non_index_bytes_preserved')):
                raise ValueError('资源配方或回读不符：'+name)
            audits_dir=target/'cooked-audit';audits_dir.mkdir(exist_ok=True)
            audit_json=audits_dir/(name+'.json')
            if not audit_json.exists():
                run_converter(args.tools_root,['tojson',target/'encoded/decoded'/(name+'.uasset'),audit_json,'VER_UE4_18'],audit_json)
            audit=audit_document(audit_json)
            if not audit['passed']:raise ValueError('实际cooked引用无效：'+name+str(audit['errors']))
            audit.update(asset=name,encoded_hashes=report['encoded_hashes'])
            after=json.loads(audit_json.read_text(encoding='utf-8-sig'))
            # 包名改变仅影响序列化偏移；所有非网格导出完整载荷逐项保持。
            for a,b in zip(doc['Exports'],after['Exports']):
                if a is export:continue
                for key in ('ObjectName','Data','Extras','ClassIndex','OuterIndex','TemplateIndex','SuperIndex'):
                    if a.get(key)!=b.get(key):raise ValueError('完整子对象被改变：'+name+'/'+key)
            body_index=int.from_bytes(raw[6:10],'little',signed=True)
            if body_index>0:
                be=doc['Exports'][body_index-1]
                match=re.fullmatch(r'(.+)_([0-9]+)',be['ObjectName'])
                collision.append(dict(asset=name,source=group['rack'],source_package=group['rack_package'],
                    body_name=match[1] if match else be['ObjectName'],body_number=int(match[2])+1 if match else 0,
                    body_guid=list(base64.b64decode(be['Extras'])[:16])))
            assets.append(name);variants[label]=(pool,len(assets)-1)
            reports.append(report);audits.append(audit)
            by_asset[name]=target/'encoded'
            print('已准备',name,flush=True)
        plans=[None]*8
        for combo in next(p for p in draft['aircraft'] if p['code']==code)['combinations']:
            mask=combo['mask']
            chosen=[[groups[k]['sockets'].index(s.lower()) for s in a['sockets']] for k,a in enumerate(combo['assignments'])]
            # 固定EML的sp31是骨，不作为消耗弹的位置，也不按库存显隐。
            chosen[2]=[] if code=='su35sx' else chosen[2]
            if code=='su35sx' and mask in (1,2,4):
                chosen=[[i for i in range(len(g['sockets']))] if mask&(1<<k) and not g['fixed'] else [] for k,g in enumerate(groups)]
            # F-15CX的长LACM腹位占据前后弹路，双/三挂统一用翼下两枚，腹位让给AAM或GPB。
            if code=='f15cx' and mask in (5,6,7):
                chosen[2]=[0,1]
                if mask==5:chosen[0]=[0,1,2,3,6,7,8,9,10,11]
                if mask in (6,7):chosen[1]=[2,5,4,3]
            if mask in (3,5,6,7):
                # 原包枚举可能整侧排列或正Y在先；只对本批新混挂按实际坐标成对、负Y在先。
                for pool,indices in enumerate(chosen):
                    pending=set(indices);ordered=[]
                    points=[vector(s['RelativeLocation']) for s in original['groups'][pool]['sockets']]
                    for index in indices:
                        if index not in pending:continue
                        p=points[index]
                        peers=[i for i in indices if i in pending and i!=index and p[1]*points[i][1]<0 and
                               abs(p[0]-points[i][0])<.5 and abs(p[2]-points[i][2])<.5 and abs(p[1]+points[i][1])<.2]
                        if peers:
                            peer=min(peers,key=lambda i:sum((p[a]-points[i][a])**2 for a in (0,2)))
                            pair=sorted([index,peer],key=lambda i:points[i][1]);ordered.extend(pair);pending.difference_update(pair)
                        else:ordered.append(index);pending.remove(index)
                    chosen[pool]=ordered
            replacements=[-1]*3
            for label in USES.get(code,{}).get(mask,[]):
                pool,index=variants[label];replacements[pool]=index
            racks=mask
            # Su-27的两组翼尖导轨相同，只保一份；另一组弹体继续使用自身原生池。
            if code=='su27' and mask in (5,7):racks&=~4
            # CX的LACM整架含连成一体的CFT，不能按Y=25切开。
            # 翼LACM沿用自己的Socket，呈现借用同翼站的完整GPB支架，隐藏整份CFT架自身。
            if code=='f15cx' and mask in (5,6,7):racks=3 if mask in (5,7) else 2
            plans[mask]=dict(selected=chosen,racks=racks,variants=replacements)
        plane=dict(code=code,groups=groups,plans=plans,requires_no_collision=True,mod_external=True)
        if code=='su35sx':
            anim_path=next(Path(r['json']) for r in manifest if r['code']==code and Path(r['package']).name=='su35sx_SWP3_AnimBP')
            ad=json.loads(anim_path.read_text(encoding='utf-8-sig'))
            default=next(e for e in ad['Exports'] if e['ObjectName'].startswith('Default__'))
            nodes=[key for key in properties(default) if key.startswith('AnimGraphNode_FlightEngineBlend')]
            if len(nodes)!=1:raise ValueError('Su-35SX炮体动画驱动不唯一')
            plane['static_pose']=dict(pool=2,code=code,node=nodes[0],sequence='su35sx_SWP3_Anim',
                animation='su35sx_SWP3_AnimBP_C',length=draft['fixed_eml_pose']['animation_summary']['asset_length'],
                skeleton='su35sx_SWP3_Skeleton',bones=[dict(name=b['name'],parent=b['parent']) for b in draft['fixed_eml_pose']['pose']])
        planes.append(plane)
    resources=out/'source';resources.mkdir(exist_ok=True)
    for name in assets:
        for suffix in ('.uasset','.uexp'):
            before=(args.baseline if name in baseline['assets'] else by_asset[name])/(name+suffix)
            target=resources/before.name
            if target.exists() and sha(target)!=sha(before):raise ValueError('整套输入存在不同字节：'+name)
            if not target.exists():shutil.copy2(before,target)
    record=dict(schema=1,status='runtime_source_candidate_not_compiled',baseline_assets=baseline['assets'],
        appended_assets=assets[len(baseline['assets']):],planes=planes,resource_reports=reports,resource_audits=audits,
        collision_preservation=collision,body_geometry=bodies,source_manifest_sha256=sha(args.source/'manifest.json'),
        resources=str(resources),compiled=False,tests_run=False,installed=False,game_verified=False,
        position_order_policy='本批混挂按实际坐标配对，负Y在先；单挂保持原生枚举，不改原35机',
        source_files={r['package']:r['json_sha256'] for r in manifest if r['code'] in LAYOUTS})
    save(args.receipt,record)
    print('九机运行数据及资源输入已准备：',len(assets),'份资源；未编译、打包或安装')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--baseline',type=Path,required=True)
    parser.add_argument('--tools-root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--resume',action='store_true')
    main(parser.parse_args())
