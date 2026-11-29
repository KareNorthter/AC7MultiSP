"""核对九机静态混挂的跨兵装接触并输出三视图；不运行游戏或测试模块。"""
import argparse
import base64
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw,ImageFont
from read_cooked_skeletal_mount import read_skeletal_mesh,skin_points
from split_static_mount_asset import parse_mesh
from review_animated_sukhoi import triangle_contacts,rotator,quat_matrix
from survey_aircraft_mounts import vector

ROOT=Path(__file__).resolve().parents[2]


def main(args):
    if args.output.exists() or args.receipt.exists():raise ValueError('只使用新图目录和新回执')
    args.output.mkdir(parents=True)
    manifest=json.loads((args.source/'manifest.json').read_text(encoding='utf-8'))
    originals={p['code']:p for p in json.loads((args.source/'inspection.json').read_text(encoding='utf-8'))}
    runtime=json.loads(args.runtime.read_text(encoding='utf-8'))
    source_codes={p['code']:p.get('source_code',p['code']) for p in runtime['planes']}
    draft=json.loads((ROOT/'evidence/mod-external-layout-drafts-20261103.json').read_text(encoding='utf-8'))
    cache={}
    def load(code,package):
        code=source_codes.get(code,code)
        key=(code,package)
        if key not in cache:
            row,=[r for r in manifest if r['code']==code and r['package']==package]
            path=Path(row['json'])
            if hashlib.sha256(path.read_bytes()).hexdigest()!=row['json_sha256']:raise ValueError('原料改变')
            cache[key]=json.loads(path.read_text(encoding='utf-8-sig'))
        return cache[key]
    def static(code,package,name):
        d=load(code,package);e=next(e for e in d['Exports'] if e['ObjectName'].casefold()==name.casefold())
        mesh=parse_mesh(base64.b64decode(e['Extras']));lod=mesh['lods'][0]
        return np.array(lod['points']),np.array(lod['buffers'][0]['values']).reshape(-1,3)
    colors=['#3a86b8','#cf7632','#59975d']
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',20)
    small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
    rows=[];pair_cache={}
    for plane in runtime['planes']:
        code=plane['code'];original=originals[source_codes[code]]
        ref=original['context'][0]['mesh']
        body=read_skeletal_mesh(load(code,ref['package']),ref['name']);bl=body['lods'][0]
        body_points=np.array(bl['points']);body_indices=np.array(bl['indices']).reshape(-1,3)
        objects={}
        for k,g in enumerate(plane['groups']):
            if g['fixed']:continue
            pts,indices=static(code,g['mesh_package'],g['mesh'])
            for ordinal,s in enumerate(g.get('socket_transforms',original['groups'][k]['sockets'])):
                if 'Quaternion' not in s and 'RelativeRotation' not in s:raise ValueError('缺少原生弹体旋转')
                rotation=s['Quaternion'] if 'Quaternion' in s else rotator(s['RelativeRotation'])
                transformed=pts@quat_matrix(rotation).T+np.array(vector(s['RelativeLocation']))
                objects[k,ordinal]=(transformed,indices,s['SocketName'])
        # 借位弹体使用自身网格、供位池Socket的真实旋转/位置，与运行取位相同。
        def borrow_index(pool,socket):return -2-pool*64-socket
        for plan in plane['plans'][1:]:
            for b in plan.get('borrowed_positions',[]):
                k,pool,index=b['kind'],b['pool'],b['socket']
                g=plane['groups'][k];pts,indices=static(code,g['mesh_package'],g['mesh'])
                socket=original['groups'][pool]['sockets'][index]
                transformed=pts@quat_matrix(rotator(socket['RelativeRotation'])).T+np.array(vector(socket['RelativeLocation']))
                objects[k,borrow_index(pool,index)]=(transformed,indices,'SWP'+str(pool+1)+'/'+socket['SocketName'])
        def selection(plan):
            selected=[(k,i,objects[k,i]) for k,indices in enumerate(plan['selected'])
                      for i in indices if not plane['groups'][k]['fixed']]
            for b in plan.get('borrowed_positions',[]):
                k,i=b['kind'],borrow_index(b['pool'],b['socket'])
                selected.append((k,i,objects[k,i]))
            return selected
        eml=None
        if code=='su35sx':
            em=read_skeletal_mesh(load(code,'/Game/Vehicles/Aircraft/su35sx/su35sx_SWP3'),'su35sx_SWP3');el=em['lods'][0]
            pose={b['name']:(b['component_position'],b['component_rotation']) for b in draft['fixed_eml_pose']['pose']}
            eml=(np.array(skin_points(em,el,pose)),np.array(el['indices']).reshape(-1,3),'固定EML')
        elif plane.get('fixed_eml_pose'):
            group=plane['groups'][2]
            em=read_skeletal_mesh(load(code,group['rack_package']),group['rack']);el=em['lods'][0]
            pose={b['name']:(b['component_position'],b['component_rotation']) for b in plane['fixed_eml_pose']['pose']}
            eml=(np.array(skin_points(em,el,pose)),np.array(el['indices']).reshape(-1,3),'固定双EML')
        combos=[]
        for mask in range(1,8):
            selected=selection(plane['plans'][mask])
            if eml is not None and mask&4:selected.append((2,-1,eml))
            hits=[];borrowed_hits=[]
            for a,(ka,ia,oa) in enumerate(selected):
                for kb,ib,ob in selected[a+1:]:
                    if ka==kb and ia>=0 and ib>=0:continue
                    key=(code,ka,ia,kb,ib)
                    if key not in pair_cache:
                        count,env=triangle_contacts(oa[0][oa[1]],ob[0][ob[1]])
                        pair_cache[key]=(count,env)
                    count,env=pair_cache[key]
                    if count:
                        target=borrowed_hits if ka==kb else hits
                        target.append(dict(first=[ka,oa[2]],second=[kb,ob[2]],triangle_contacts=count,envelope=env))
            combos.append(dict(mask=mask,cross_weapon_contacts=hits,borrowed_weapon_contacts=borrowed_hits))
        image=Image.new('RGB',(1800,1120),'#f4f6f8');draw=ImageDraw.Draw(image)
        draw.text((30,20),code+' 三SP静态选位 / 原生参考姿态',font=font,fill='#193345')
        chosen=[(k,obj) for k,i,obj in selection(plane['plans'][7])]
        if eml is not None:chosen.append((2,eml))
        for xoff,yoff,width,height,axes,label in [(0,70,1000,1000,(1,0),'俯视'),(1000,70,800,500,(0,2),'侧视'),(1000,580,800,490,(1,2),'前视')]:
            mins=body_points[:,axes].min(0);maxs=body_points[:,axes].max(0);center=(mins+maxs)/2
            scale=min((width-100)/max(maxs[0]-mins[0],1),(height-110)/max(maxs[1]-mins[1],1))
            def screen(pts):
                a=(pts[:,axes]-center)*np.array([scale,-scale]);return a+np.array([xoff+width/2,yoff+height/2])
            draw.text((xoff+24,yoff+8),label,font=small,fill='#435d6b')
            p=screen(body_points)
            for t in body_indices:draw.polygon([tuple(p[i]) for i in t],fill='#d5dde3')
            for k,(points,indices,socket) in chosen:
                p=screen(points)
                for t in indices:draw.polygon([tuple(p[i]) for i in t],fill=colors[k])
        draw.text((30,1084),'颜色对应SP1 / SP2 / SP3；未采用游戏实时姿态，不能替代离架与动态净空观察。',font=small,fill='#506674')
        image.save(args.output/(code+'-three-sp.png'))
        borrowed=any(p.get('borrowed_positions') for p in plane['plans'][1:])
        rows.append(dict(code=code,combinations=combos,native_body_relation_preserved=not borrowed,
            boundary='使用自身弹体网格，借位按供位池真实Socket变换；核静态跨兵装和借位同种接触，不证明动态离架净空'))
        print(code,'有接触的组合',[c['mask'] for c in combos if c['cross_weapon_contacts'] or c['borrowed_weapon_contacts']],flush=True)
    result=dict(schema=1,runtime_source_sha256=hashlib.sha256(args.runtime.read_bytes()).hexdigest(),
        rows=rows,compiled=False,tests_run=False,game_verified=False)
    with args.receipt.open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--runtime',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--receipt',type=Path,required=True)
    main(parser.parse_args())
