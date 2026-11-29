"""专项静态几何核对：GPB原架中央Damocles与导弹，保留全部旧记录。"""
import argparse,json
from pathlib import Path
import numpy as np
from mod_next_source import Source,sha
from mod_next_geometry import Geometry,location


def main(args):
    if args.receipt.exists():raise ValueError('只写新几何记录')
    r=json.loads(args.runtime.read_text(encoding='utf-8'));geo=Geometry(Source(args.source));rows=[]
    old={(x['code'],x['mask']):x['expected'] for x in r['plan_overrides']}
    for p in r['planes']:
        g=p['groups'][2];points,indices=geo.mesh(p['source_code'],g['rack_package'],g['rack'])
        lateral=np.abs(points[indices,1]);inside=np.all(lateral<20,axis=1)
        if not inside.any() or np.any(np.any(lateral<20,axis=1)&~inside):raise ValueError('中央吊舱与翼下架之间没有完整空隙')
        selected=indices[inside];used,inverse=np.unique(selected,return_inverse=True)
        pod=geo.object(points[used],inverse.reshape(-1,3));combinations=[]
        for mask in (4,5,6,7):
            plan=p['plans'][mask];hits=[];missiles=[]
            if plan['variants'][2]!=-1:raise ValueError('GPB完整原架及Damocles不能分割')
            for kind in (0,1):
                for i in plan['selected'][kind]:
                    socket=p['groups'][kind]['socket_transforms'][i]
                    if abs(location(socket)[1])<20:raise ValueError('带GPB时仍使用机腹导弹位')
                    missiles.append([kind,i])
                    if geo.contact(geo.weapon(p,kind,kind,i),pod):hits.append([kind,i])
            if hits:raise ValueError('导弹与中央吊舱存在三角面接触')
            combinations.append(dict(mask=mask,missile_positions=missiles,pod_contacts=hits,full_gpb_rack_preserved=True))
        old_hits={}
        for mask in (5,7):
            old_hits[str(mask)]=[i for i in old[p['code'],mask]['selected'][0] if geo.contact(geo.weapon(p,0,0,i),pod)]
        rows.append(dict(code=p['code'],pod_bounds=[points[used].min(0).tolist(),points[used].max(0).tolist()],
            pod_vertices=len(used),pod_triangles=len(selected),old_aam_pod_contacts=old_hits,combinations=combinations))
        print(p['code'],'旧导弹/吊舱接触',old_hits,'新方案无接触',flush=True)
    result=dict(schema=1,runtime_source_sha256=sha(args.runtime),rows=rows,
        scope='完整GPB原架中|Y|<20且无跨界三角面的中央吊舱；LOD0参考姿态；不代替动态净空或实机验证',
        compiled=False,tests_run=False,game_verified=False)
    args.receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('source','runtime','receipt'):parser.add_argument('--'+name,type=Path,required=True)
    main(parser.parse_args())
