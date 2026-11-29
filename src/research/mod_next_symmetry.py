"""ACTIVE双MGP方案：将自身LAGM左右完整挂架对称移到内侧，保留全部原生发射口。"""
from copy import deepcopy
from pathlib import Path
import base64,hashlib,json,re,struct,sys
from split_static_mount_asset import load_mesh,parse_mesh,run_converter,encode_ac7_pair
from audit_mount_socket_references import audit_document
from summarize_mount_assets import properties
from mod_next_source import sha

NAME='MSP_mod_active_lagm_inboard_pair_n3'

def prepare(record,source,tools,out,assets,sources):
    planes=[p for p in record['planes'] if p['native_code']=='active']
    if not planes:raise ValueError('缺少ACTIVE准确类')
    p=planes[0];g=p['groups'][2]
    if [x['class'] for x in p['groups']]!=['plwp_mgp_active_C','plwp_qaam_active_C','plwp_lagm_active_C'] or [len(x['sockets']) for x in p['groups']]!=[2,4,2]:
        raise ValueError('ACTIVE双炮舱契约改变')
    manifest=json.loads((source/'manifest.json').read_text(encoding='utf-8'))
    row,=[r for r in manifest if r['code']==p['source_code'] and r['package']==g['rack_package']]
    path=Path(row['json']);doc,export,raw,mesh=load_mesh(path)
    if sha(path)!=row['json_sha256']:raise ValueError('ACTIVE原料改变')
    target_y=21.0;old_sockets=g['socket_transforms'];old_y=abs(old_sockets[0]['RelativeLocation']['RelativeLocation']['Y'])
    if abs(old_y-29.27159309387207)>1e-5:raise ValueError('ACTIVE原生翼站改变')
    shift=target_y-old_y;candidate=bytearray(raw);allowed=set()
    for lod in mesh['lods']:
        for buffer in lod['buffers']:
            for start in range(0,len(buffer['values']),buffer['group']):
                signs={lod['points'][i][1]>0 for i in buffer['values'][start:start+buffer['group']]}
                if len(signs)!=1:raise ValueError('ACTIVE承载架跨越机体中线，禁止拆移')
        for i,point in enumerate(lod['points']):
            if abs(point[1])<20:raise ValueError('ACTIVE承载架包含未登记中央几何')
            offset=lod['position_offset']+i*12+4
            struct.pack_into('<f',candidate,offset,point[1]+(shift if point[1]>0 else -shift));allowed.update(range(offset,offset+4))
    candidate=bytes(candidate);parse_mesh(candidate)
    if any(i not in allowed and a!=b for i,(a,b) in enumerate(zip(raw,candidate))):raise ValueError('ACTIVE平移越过登记Y位置字节')
    clone=deepcopy(doc);ci=doc['Exports'].index(export);clone['Exports'][ci]['Extras']=base64.b64encode(candidate).decode()
    source_name=export['ObjectName'];clone['Exports'][ci]['ObjectName']=NAME
    old_paths=[n for n in clone['NameMap'] if n.casefold().endswith('/'+source_name.casefold())]
    if len(old_paths)!=1:raise ValueError('ACTIVE原包路径不唯一')
    clone['NameMap']=[NAME if n==source_name else '/Game/AC7MultiSP/Research/'+NAME if n==old_paths[0] else n for n in clone['NameMap']]
    moved=[]
    for i,e in enumerate(clone['Exports']):
        props=properties(e)
        if 'SocketName' not in props:continue
        loc=next(v for v in e['Data'] if v['Name']=='RelativeLocation')['Value'][0]['Value']
        original=loc['Y'];loc['Y']=target_y if original>0 else -target_y
        if abs(abs(original)-old_y)>1e-5:raise ValueError('ACTIVE出现未登记Socket位置')
        moved.append(i)
    if len(moved)!=2:raise ValueError('ACTIVE原生两口改变')
    folder=out/NAME;folder.mkdir();jp=folder/(NAME+'.json');jp.write_text(json.dumps(clone,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    asset=folder/(NAME+'.uasset');run_converter(tools,['fromjson',jp,asset],asset)
    back=folder/'roundtrip';back.mkdir();bj=back/(NAME+'.json');run_converter(tools,['tojson',asset,bj,'VER_UE4_18'],bj)
    loaded=json.loads(bj.read_text(encoding='utf-8-sig'))
    for a,b in zip(clone['Exports'],loaded['Exports']):
        for key in ('ObjectName','Data','Extras','ClassIndex','OuterIndex','TemplateIndex','SuperIndex'):
            if a.get(key)!=b.get(key):raise ValueError('ACTIVE完整载荷回读不符：'+key)
    if loaded['NameMap']!=clone['NameMap'] or loaded['Imports']!=clone['Imports']:raise ValueError('ACTIVE名称或导入回读不符')
    # 除准确Socket的Y坐标外，全部非网格子对象原样；BodySetup/NavCollision仍保持原始完整载荷。
    for i,(a,b) in enumerate(zip(doc['Exports'],clone['Exports'])):
        if i==ci or i in moved:continue
        if a!=b:raise ValueError('ACTIVE其他子对象改变')
    key=(tools/'assets/AC7Key.bin').read_bytes();encoded=folder/'encoded';encoded.mkdir()
    payload=encode_ac7_pair(asset.read_bytes(),asset.with_suffix('.uexp').read_bytes(),key,NAME)
    target=encoded/asset.name;target.write_bytes(payload[0]);target.with_suffix('.uexp').write_bytes(payload[1])
    from inspect_mount_assets import decode_copy
    decoded=decode_copy(target,key)
    if decoded.read_bytes()!=asset.read_bytes() or decoded.with_suffix('.uexp').read_bytes()!=asset.with_suffix('.uexp').read_bytes():raise ValueError('ACTIVE新名编码回读不符')
    audit_dir=folder/'cooked-audit';audit_dir.mkdir();aj=audit_dir/(NAME+'.json');run_converter(tools,['tojson',decoded,aj,'VER_UE4_18'],aj)
    audit=audit_document(aj)
    if not audit['passed'] or audit['errors']:raise ValueError('ACTIVE平移架引用不符')
    hashes={'.uasset':sha(target),'.uexp':sha(target.with_suffix('.uexp'))};audit.update(asset=NAME,encoded_hashes=hashes)
    report=dict(source=path.stem,recipe=dict(name=NAME,source_asset=source_name,source_extras_sha256=hashlib.sha256(raw).hexdigest(),kind='symmetric_support_translation',target_abs_y=target_y),
        asset_roundtrip=True,renamed_ac7_roundtrip=True,all_exports_payload_roundtrip=True,registered_translation_bytes_only=True,
        indices_materials_collision_preserved=True,socket_names_and_count_preserved=True,non_index_bytes_preserved=False,
        sockets_and_materials_preserved=False,encoded_hashes=hashes,json_sha256=sha(path),moved_socket_exports=moved,
        all_lods=len(mesh['lods']),meaning='仅各侧完整承载架及原生Socket同量平移；X/Z、旋转、法线、切线、UV、各索引和碰撞载荷不变')
    (folder/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    record.setdefault('resource_jsons',{})[NAME]=str(aj.resolve())
    index=len(assets);assets.append(NAME);record['appended_assets'].append(NAME);record['resource_reports'].append(report);record['resource_audits'].append(audit);sources[NAME]=encoded
    body_index=int.from_bytes(raw[6:10],'little',signed=True)
    if body_index>0:
        be=doc['Exports'][body_index-1];m=re.fullmatch(r'(.+)_([0-9]+)',be['ObjectName'])
        record['collision_preservation'].append(dict(asset=NAME,source=g['rack'],source_package=g['rack_package'],body_name=m[1] if m else be['ObjectName'],body_number=int(m[2])+1 if m else 0,body_guid=list(base64.b64decode(be['Extras'])[:16]),casefold_names=True))
    new_sockets=deepcopy(old_sockets)
    for socket in new_sockets:
        loc=socket['RelativeLocation']['RelativeLocation'];loc['Y']=target_y if loc['Y']>0 else -target_y
    for plane in planes:
        for mask in (3,5,7):
            plan=plane['plans'][mask];plan['selected'][0]=[0,1];plan['variants'][0]=-1
            if mask&4:
                plan['selected'][2]=[0,1];plan['variants'][2]=index;plan['socket_transform_overrides']={'2':new_sockets}
            plan.pop('borrowed_positions',None);plan.pop('full_borrowed_kinds',None)
    record['symmetric_active']=dict(source_socket_abs_y=old_y,target_socket_abs_y=target_y,mgp_positions=2,
        masks=[3,5,7],policy='MGP完整左右保留；含LAGM时以自身完整挂架内移，实际附着与离架共用新Socket')
    return assets,sources
