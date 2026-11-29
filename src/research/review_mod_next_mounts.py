"""核对第二批最终静态组合及实际分区炮舱，输出三视图；不运行游戏。"""
import argparse,base64,hashlib,itertools,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from mod_next_source import Source
from mod_next_geometry import Geometry
from split_static_mount_asset import parse_mesh

def main(args):
    if args.output.exists() or args.receipt.exists():raise ValueError('只写新静态记录')
    args.output.mkdir(parents=True);r=json.loads(args.runtime.read_text(encoding='utf-8'));source=Source(args.source);geo=Geometry(source)
    names=r['baseline_assets']+r['appended_assets'];rows=[];font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
    def rack(p,k,plan):
        variant=plan['variants'][k]
        if variant<0:return geo.rack(p,k)
        name=names[variant];path=Path(r.get('resource_jsons',{}).get(name,str(Path(r['resources']).parent/name/'cooked-audit'/(name+'.json'))))
        d=json.loads(path.read_text(encoding='utf-8-sig'));e=next(e for e in d['Exports'] if e['ObjectName']==name)
        lod=parse_mesh(base64.b64decode(e['Extras']))['lods'][0];idx=np.array(lod['buffers'][0]['values']).reshape(-1,3)
        idx=idx[(idx[:,0]!=idx[:,1]) & (idx[:,1]!=idx[:,2]) & (idx[:,0]!=idx[:,2])]
        return geo.object(np.asarray(lod['points']),idx)
    for p in r['planes']:
        if p.get('models_disabled',False):continue
        combinations=[];three=[];three_racks=[]
        for mask,plan in enumerate(p['plans'][1:],1):
            native=plan.get('native_only',False);objects=[];borrowed=[];relocated=[]
            if not native:
                for k,g in enumerate(p['groups']):
                    if not mask&(1<<k):continue
                    if g['fixed']:objects.append((k,rack(p,k,plan)));continue
                    for i in plan['selected'][k]:
                        obj=geo.weapon(p,k,k,i,plan);objects.append((k,obj))
                        if str(k) in plan.get('socket_transform_overrides',{}) and g['sockets'][i] in plan.get('changed_socket_names',{}).get(str(k),g['sockets']):relocated.append(obj)
                for b in plan.get('borrowed_positions',[]):
                    obj=geo.weapon(p,b['kind'],b['pool'],b['socket'],plan);objects.append((b['kind'],obj));borrowed.append(obj)
            cross=[];same=[]
            for (a,oa),(b,ob) in itertools.combinations(objects,2):
                if a==b and oa not in borrowed+relocated and ob not in borrowed+relocated:continue
                if geo.contact(oa,ob):(cross if a!=b else same).append([a,b,oa,ob])
            body_hits=[o for o in borrowed if geo.contact(o,geo.body(p))]
            relocated_hits=[o for o in relocated if geo.contact(o,geo.body(p))]
            combinations.append(dict(mask=mask,native_only=native,cross_weapon_contacts=cross,borrowed_weapon_contacts=same,borrowed_body_contacts=body_hits,relocated_body_contacts=relocated_hits))
            if mask==7:
                three=objects
                if not native:three_racks=[(k,rack(p,k,plan)) for k,g in enumerate(p['groups']) if plan['racks']&(1<<k) and not g['fixed']]
        # 机身与三种兵装按实际参考姿态投影；图像不替代游戏动态观察。
        bp,bi,_,_=geo.objects[geo.body(p)];image=Image.new('RGB',(1500,700),'#f7f8fa');draw=ImageDraw.Draw(image)
        draw.text((20,8),p['code']+'  三SP静态布局'+('（原生退让）' if p['plans'][7].get('native_only') else ''),font=font,fill='#243746')
        for panel,axes in enumerate(((0,1),(0,2),(1,2))):
            pts=bp[:,axes];low=pts.min(0);high=pts.max(0);scale=min(450/max(high[0]-low[0],1),590/max(high[1]-low[1],1))
            def screen(x):return (x[:,axes]-(low+high)/2)*[scale,-scale]+[panel*500+250,370]
            projected=screen(bp)
            for tri in bi:draw.polygon([tuple(projected[i]) for i in tri],fill='#d7dfe5')
            for kind,obj in three_racks+three:
                points,indices,_,_=geo.objects[obj];projected=screen(points)
                for tri in indices:draw.polygon([tuple(projected[i]) for i in tri],fill=('#3187b9','#d17b37','#4d9a67')[kind])
        image.save(args.output/(p['code']+'.png'));rows.append(dict(code=p['code'],combinations=combinations))
        print(p['code'],'接触组合',[c['mask'] for c in combinations if c['cross_weapon_contacts'] or c['borrowed_weapon_contacts'] or c['borrowed_body_contacts'] or c['relocated_body_contacts']],flush=True)
    result=dict(schema=1,runtime_source_sha256=hashlib.sha256(args.runtime.read_bytes()).hexdigest(),rows=rows,
        disabled_profiles=[p['code'] for p in r['planes'] if p.get('models_disabled',False)],
        boundary='原包参考姿态及局部机构原序列末键；实际分区炮舱、跨兵装及借位接触；未证明动态离架、补装或性能',compiled=False,tests_run=False,game_verified=False)
    args.receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n');source.save()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('source','runtime','output','receipt'):p.add_argument('--'+name,type=Path,required=True)
    main(p.parse_args())
