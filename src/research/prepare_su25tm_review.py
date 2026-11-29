"""两套Su-25TM的完整静态复核输入；不改库存/齐射，不编译或操作游戏。"""
import argparse,base64,hashlib,json,re
from copy import deepcopy
from pathlib import Path
from refine_mod_sukhoi_layouts import ROOT,append_resources,save_resources,sha
from prepare_mod_next_mounts import safe_boxes
from split_static_mount_asset import load_mesh,run_converter,encode_ac7_pair
from audit_mount_socket_references import audit_document
from summarize_mount_assets import properties

UGB_NAME='MSP_mod_su25a_ugb_inner_pair_review1'


def inner_ugb(record,source,tools,out,assets,sources):
    a,b=record['planes'];g=a['groups'][0]
    manifest=json.loads((source/'manifest.json').read_text(encoding='utf-8'))
    row,=[r for r in manifest if r['code']=='su25a' and r['package']==g['rack_package']]
    path=Path(row['json']);doc,export,raw,mesh=load_mesh(path)
    clone=deepcopy(doc);ci=doc['Exports'].index(export);clone['Exports'][ci]['ObjectName']=UGB_NAME
    old_paths=[n for n in clone['NameMap'] if n.endswith('/'+export['ObjectName'])]
    if len(old_paths)!=1:raise ValueError('UGB载体原路径不唯一')
    clone['NameMap']=[UGB_NAME if n==export['ObjectName'] else '/Game/AC7MultiSP/Research/'+UGB_NAME if n==old_paths[0] else n for n in clone['NameMap']]
    sockets=deepcopy(g['socket_transforms']);targets={}
    for i in (0,1):
        target=b['groups'][2]['socket_transforms'][i]['RelativeLocation']['RelativeLocation']
        sockets[i]['RelativeLocation']['RelativeLocation']=deepcopy(target);targets[g['sockets'][i]]=target
    moved=[]
    for i,e in enumerate(clone['Exports']):
        label=properties(e).get('SocketName','').lower()
        if label not in targets:continue
        loc=next(v for v in e['Data'] if v['Name']=='RelativeLocation')['Value'][0]['Value']
        for axis in 'XYZ':loc[axis]=targets[label][axis]
        moved.append(i)
    if len(moved)!=2:raise ValueError('UGB必须只调整sp1/sp2位置')
    for i,(old,new) in enumerate(zip(doc['Exports'],clone['Exports'])):
        if i not in [ci]+moved and old!=new:raise ValueError('UGB未登记子对象改变')
    if clone['Exports'][ci]['Extras']!=export['Extras']:raise ValueError('UGB载体渲染/碰撞字节改变')
    folder=out/UGB_NAME;folder.mkdir();jp=folder/(UGB_NAME+'.json');jp.write_text(json.dumps(clone,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    asset=folder/(UGB_NAME+'.uasset');run_converter(tools,['fromjson',jp,asset],asset)
    back=folder/'roundtrip';back.mkdir();bj=back/(UGB_NAME+'.json');run_converter(tools,['tojson',asset,bj,'VER_UE4_18'],bj)
    loaded=json.loads(bj.read_text(encoding='utf-8-sig'))
    for old,new in zip(clone['Exports'],loaded['Exports']):
        for key in ['ObjectName','Data','Extras','ClassIndex','OuterIndex','TemplateIndex','SuperIndex']:
            if old.get(key)!=new.get(key):raise ValueError('UGB完整目标载荷回读不符')
    if loaded['NameMap']!=clone['NameMap'] or loaded['Imports']!=clone['Imports']:raise ValueError('UGB名称或导入回读不符')
    key=(tools/'assets/AC7Key.bin').read_bytes();payload=encode_ac7_pair(asset.read_bytes(),asset.with_suffix('.uexp').read_bytes(),key,UGB_NAME)
    encoded=folder/'encoded';encoded.mkdir();target=encoded/asset.name;target.write_bytes(payload[0]);target.with_suffix('.uexp').write_bytes(payload[1])
    from inspect_mount_assets import decode_copy
    decoded=decode_copy(target,key)
    if decoded.read_bytes()!=asset.read_bytes() or decoded.with_suffix('.uexp').read_bytes()!=asset.with_suffix('.uexp').read_bytes():raise ValueError('UGB编码回读不符')
    audit_dir=folder/'cooked-audit';audit_dir.mkdir();aj=audit_dir/(UGB_NAME+'.json');run_converter(tools,['tojson',decoded,aj,'VER_UE4_18'],aj)
    audit=audit_document(aj)
    if not audit['passed'] or audit['errors']:raise ValueError('UGB cooked引用不符')
    hashes={'.uasset':sha(target),'.uexp':sha(target.with_suffix('.uexp'))};audit.update(asset=UGB_NAME,encoded_hashes=hashes)
    report=dict(source=path.stem,recipe=dict(name=UGB_NAME,source_asset=export['ObjectName'],source_extras_sha256=hashlib.sha256(raw).hexdigest(),kind='su25_ugb_socket_relocation',changed_socket_names=['sp1','sp2']),
        asset_roundtrip=True,renamed_ac7_roundtrip=True,all_exports_payload_roundtrip=True,registered_socket_positions_only=True,
        all_render_buffers_preserved=True,socket_names_and_count_preserved=True,encoded_hashes=hashes,json_sha256=sha(path),moved_socket_exports=moved,all_lods=len(mesh['lods']))
    record['resource_reports'].append(report);record['resource_audits'].append(audit);record['appended_assets'].append(UGB_NAME)
    body_index=int.from_bytes(raw[6:10],'little',signed=True)
    if body_index>0:
        body=doc['Exports'][body_index-1];match=re.fullmatch(r'(.+)_([0-9]+)',body['ObjectName'])
        record['collision_preservation'].append(dict(asset=UGB_NAME,source=g['rack'],source_package=g['rack_package'],
            body_name=match[1] if match else body['ObjectName'],body_number=int(match[2])+1 if match else 0,
            body_guid=list(base64.b64decode(body['Extras'])[:16])))
    record['resource_jsons'][UGB_NAME]=str(aj.resolve());index=len(assets);assets.append(UGB_NAME);sources[UGB_NAME]=encoded
    record['ugb_relocation']=dict(source='TM1原UGB sp1/sp2',target='TM2原SFFS最内侧一对位置；TM1机身/挂架几何另行复核',socket_transforms=sockets)
    return index,sockets


def main(args):
    if args.output.exists() or args.receipt.exists() or not args.output.resolve().is_relative_to(ROOT/'Temp/tasks'):raise ValueError('只写新的任务Temp')
    header=(args.baseline_header or ROOT/'src/mount_expansion_data.hpp').read_text(encoding='utf-8');baseline=json.loads(re.search(r'R"MSP\((.*)\)MSP"',header,re.S).group(1))
    if len(baseline['assets'])!=211 or len(baseline['planes'])!=93:raise ValueError('必须接续三机反馈后的211资源基线')
    planes=deepcopy([p for p in baseline['planes'] if p['code'] in ['su25a','su25b']]);manifest=json.loads((args.source/'manifest.json').read_text(encoding='utf-8'))
    if [p['code'] for p in planes]!=['su25a','su25b']:raise ValueError('两套Su-25TM准确布局改变')
    prior=json.loads((ROOT/'evidence/mod-visual-feedback-runtime-20261105.json').read_text(encoding='utf-8'))
    record=dict(schema=1,status='source_and_resources_prepared_not_compiled',baseline_assets=baseline['assets'],baseline_sha256=hashlib.sha256(json.dumps(baseline,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
        planes=planes,appended_assets=[],resource_reports=[],resource_audits=[],collision_preservation=[],resource_jsons=deepcopy(prior['resource_jsons']),source_manifest_sha256=sha(args.source/'manifest.json'),plan_overrides=[],group_overrides=[],compiled=False,tests_run=False,installed=False,game_verified=False,
        sffs_boundary='仅静态核对两现有取位入口；没有本次生成Actor现场，动态偏移原因未确证，不臆造固定补偿量；新增定向取位诊断')
    boxes=[('su25a',1,'rkt_inner',[[-10000,-31.85,-10000,10000,31.85,10000]]),
        ('su25a',1,'rkt_mid',[[-10000,-39.55,-10000,10000,-31.85,10000],[-10000,31.85,-10000,10000,39.55,10000]]),
        ('su25b',0,'mgp_inner_four',[[-10000,-31.85,-10000,10000,31.85,10000]]),
        ('su25b',0,'mgp_outer_four',[[-10000,-10000,-10000,10000,-31.85,10000],[-10000,31.85,-10000,10000,10000,10000]]),
        ('su25b',1,'rkt_outer_four',[[-10000,-10000,-10000,10000,-31.85,10000],[-10000,31.85,-10000,10000,10000,10000]])]
    recipes=[]
    for code,k,label,keep in boxes:
        p=next(p for p in planes if p['code']==code);row,=[r for r in manifest if r['code']==code and r['package']==p['groups'][k]['rack_package']]
        recipes.append((code,k,label,safe_boxes(Path(row['json']),keep)))
    args.output.mkdir(parents=True);assets,variants,sources=append_resources(record,args.source,args.tools,args.output,recipes,'review1')
    for name in record['appended_assets']:record['resource_jsons'][name]=str((args.output/name/'cooked-audit'/(name+'.json')).resolve())
    ugb,sockets=inner_ugb(record,args.source,args.tools,args.output,assets,sources)
    interleave=lambda start,n:[v for i in range(n) for v in [start+i,start+n+i]]
    for p in planes:
        old_group=deepcopy(p['groups'][1]);p['groups'][1].update(fixed=True,mapped_fixed=True,fixed_launcher=True)
        record['group_overrides'].append(dict(code=p['code'],pool=1,expected=old_group,replacement=deepcopy(p['groups'][1])))
        a=p['code']=='su25a'
        choices={3:[[0,1,2,3,4,5],interleave(0,20),[]],5:[[0,1,2,3],[],[0,1,2,3]],6:[[],interleave(40,20),[0,1,2,3]],7:[[0,1],interleave(40,20),[0,1,2,3]]} if a else {
            3:[[0,1,2,3],interleave(20,5)+interleave(30,5),[]],5:[[4,5,6,7],[],[0,1,2,3]],6:[[],interleave(20,5)+interleave(30,5),[0,1,2,3]]}
        for mask,selected in choices.items():
            old=deepcopy(p['plans'][mask]);new=deepcopy(old);new['selected']=selected
            if a:
                new['variants']=[ugb if mask in (3,5,7) else -1,variants['su25a','rkt_inner' if mask==3 else 'rkt_mid'] if mask&2 else -1,-1]
                if mask in (3,5,7):new.update(socket_transform_overrides={'0':deepcopy(sockets)},changed_socket_names={'0':['sp1','sp2']})
            else:new['variants']=[variants['su25b','mgp_inner_four' if mask==3 else 'mgp_outer_four'] if mask&1 else -1,variants['su25b','rkt_outer_four'] if mask&2 else -1,-1]
            p['plans'][mask]=new;record['plan_overrides'].append(dict(code=p['code'],mask=mask,expected=old,replacement=deepcopy(new)))
    save_resources(record,assets,sources,Path(prior['resources']),args.output,args.receipt)
    args.receipt.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Su-25TM完整复核输入',len(assets),'资源/',len(assets)*2,'成员；未编译或安装。')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('source','tools','output','receipt'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--baseline-header',type=Path,help='可传从a2c0d23恢复到Temp的211资源生成表')
    main(parser.parse_args())
