"""按真实三角面筛选第二批独立组合；固定炮舱按完整侧站保留。"""
import base64,hashlib,itertools,json,math
import numpy as np
from split_static_mount_asset import parse_mesh
from read_cooked_skeletal_mount import read_skeletal_mesh,skin_points
from review_animated_sukhoi import triangle_contacts,rotator,quat_matrix
from survey_aircraft_mounts import vector

def location(socket):
    return vector(socket['RelativeLocation']) if socket.get('RelativeLocation') else (0,0,0)

class Geometry:
    def __init__(self,source):self.source=source;self.models={};self.pairs={};self.objects={};self.bodies={}
    def mesh(self,code,package,name,skeletal=False,pose=None):
        key=package,name,skeletal,json.dumps(pose,sort_keys=True) if pose else ''
        if key not in self.models:
            doc=self.source.load(code,package)
            if skeletal:
                m=read_skeletal_mesh(doc,name,allow_reference_scale=pose is None);lod=m['lods'][0]
                pts=skin_points(m,lod,{p['name']:(p['component_position'],p['component_rotation']) for p in pose}) if pose else lod['points']
                indices=lod['indices']
            else:
                exp=next(e for e in doc['Exports'] if e['ObjectName']==name);lod=parse_mesh(base64.b64decode(exp['Extras']))['lods'][0]
                pts=lod['points'];indices=lod['buffers'][0]['values']
            self.models[key]=np.asarray(pts),np.asarray(indices).reshape(-1,3)
        return self.models[key]
    def object(self,points,indices):
        key=hashlib.sha256(points.tobytes()+indices.tobytes()).hexdigest()
        if key not in self.objects:self.objects[key]=(points,indices,points.min(0),points.max(0))
        return key
    def contact(self,a,b):
        if a>b:a,b=b,a
        if (a,b) not in self.pairs:
            x,y=self.objects[a],self.objects[b]
            self.pairs[a,b]=False if np.any(x[3]<y[2]) or np.any(y[3]<x[2]) else bool(triangle_contacts(x[0][x[1]],y[0][y[1]])[0])
        return self.pairs[a,b]
    def weapon(self,p,kind,pool,index,plan=None):
        g=p['groups'][kind];provider=p['groups'][pool]
        s=(plan or {}).get('socket_transform_overrides',{}).get(str(pool),provider['socket_transforms'])[index]
        points,indices=self.mesh(p['source_code'],g['mesh_package'],g['mesh'])
        rotation=s.get('Quaternion') or rotator(s.get('RelativeRotation',dict(Pitch=0,Yaw=0,Roll=0)))
        return self.object(points@quat_matrix(rotation).T+np.array(location(s)),indices)
    def rack(self,p,kind,boxes=None):
        g=p['groups'][kind];points,indices=self.mesh(p['source_code'],g['rack_package'],g['rack'],g['skeletal'],g.get('static_pose',{}).get('pose'))
        if boxes:
            keep=np.array([any(all(b[a]<=v[a]<=b[a+3] for a in range(3)) for b in boxes) for v in points])
            indices=indices[np.all(keep[indices],axis=1)]
        return self.object(points,indices)
    def body(self,p):
        raw=self.source.inspected[p['source_code']];r=raw['context'][0]['mesh']
        return self.object(*self.mesh(p['source_code'],r['package'],r['name'],True))

def pair_sets(group):
    sockets=group['socket_transforms'];points=[location(s) for s in sockets]
    if group['launcher'] or group['gun_pod']:
        # 同一炮舱的近邻枪口、同一火箭巢的各管保持成组，禁止切半个载体。
        clusters=[]
        for i in sorted(range(len(points)),key=lambda i:points[i][1]):
            if not clusters or points[i][1]-points[clusters[-1][-1]][1]>3.5:clusters.append([])
            clusters[-1].append(i)
        pairs=[];used=set()
        for n,cluster in enumerate(clusters):
            if n in used:continue
            y=sum(points[i][1] for i in cluster)/len(cluster)
            choices=[(abs(y+sum(points[i][1] for i in other)/len(other)),j) for j,other in enumerate(clusters) if j!=n and j not in used]
            if not choices:continue
            distance,j=min(choices)
            if distance<=2.5:used.update((n,j));pairs.append(cluster+clusters[j])
        return pairs,clusters
    pairs=[];used=set();center=[]
    for i,a in enumerate(points):
        if abs(a[1])<1:center.append(i);continue
        if i in used:continue
        candidates=[(abs(a[1]+b[1])+abs(a[0]-b[0])*.2+abs(a[2]-b[2])*.2,j) for j,b in enumerate(points) if j!=i and j not in used and a[1]*b[1]<0]
        if candidates:
            distance,j=min(candidates)
            if distance<3:used.update((i,j));pairs.append([i,j])
    if len(center)>1:pairs.append(center)
    return pairs,[[i] for i in range(len(points))]

def boxes_for(group,indices):
    points=[location(s) for s in group['socket_transforms']]
    centers=sorted(set(round(p[1],1) for p in points));clusters=[]
    for y in centers:
        if not clusters or y-clusters[-1][-1]>4:clusters.append([])
        clusters[-1].append(y)
    means=[sum(c)/len(c) for c in clusters];keep=set(min(range(len(means)),key=lambda j:abs(points[i][1]-means[j])) for i in indices)
    boxes=[]
    for j in sorted(keep):
        lo=-10000 if j==0 else (clusters[j-1][-1]+clusters[j][0])/2
        hi=10000 if j==len(clusters)-1 else (clusters[j][-1]+clusters[j+1][0])/2
        boxes.append([-10000,lo,-10000,10000,hi,10000])
    # 机腹前后两个Socket可共享一个中央纵梁；载体整体保留，不从中间截断。
    return boxes

def options(p,kind,geo,mask):
    g=p['groups'][kind]
    if g['fixed'] and not g['gun_pod']:return [dict(selected=[],borrowed=[],objects=[geo.rack(p,kind)],score=2,boxes=None)]
    pairs,singles=pair_sets(g);sets=[]
    for n in range(1,min(len(pairs),4)+1):
        for subset in itertools.combinations(pairs,n):
            indices=[i for pair in subset for i in pair]
            if len(indices)<=48:sets.append((indices,0))
    # 挂位有限的小机体允许独立左右双挂；非对称三挂只作为低优先候选。
    for indices in singles:
        if len(indices)<=24:sets.append((indices,20))
    result=[]
    for indices,penalty in sets:
        indices=sorted(set(indices),key=lambda i:(abs(location(g['socket_transforms'][i])[1]),location(g['socket_transforms'][i])[0],location(g['socket_transforms'][i])[1]))
        boxes=boxes_for(g,indices)
        objects=[geo.rack(p,kind,boxes)] if g['gun_pod'] else [geo.weapon(p,kind,kind,i) for i in indices]
        # 布局容量不追随齐射数硬塞；多联弹适度多留，地面大弹与炮舱优先少量成对。
        ideal=min(len(g['sockets']),4 if not g['launcher'] and not g['gun_pod'] else len(indices))
        score=penalty+abs(len(indices)-ideal)*1.5
        result.append(dict(selected=indices,borrowed=[],objects=objects,score=score,boxes=boxes))
    if not g['fixed'] and not g['launcher'] and not g['skeletal']:
        for pool,provider in enumerate(p['groups']):
            if pool==kind or provider['fixed'] or provider['skeletal'] or provider['launcher']:continue
            pp,_=pair_sets(provider)
            for pair in pp:
                if len(pair)>4:continue
                objects=[geo.weapon(p,kind,pool,i) for i in pair]
                if any(geo.contact(o,geo.body(p)) for o in objects) or any(geo.contact(a,b) for a,b in itertools.combinations(objects,2)):continue
                result.append(dict(selected=[],borrowed=[dict(kind=kind,pool=pool,socket=i) for i in pair],objects=objects,score=8,boxes=None))
    return sorted(result,key=lambda x:x['score'])[:36]

def choose(p,geo):
    audit=[]
    for mask in range(1,8):
        if mask in (1,2,4):continue
        kinds=[k for k in range(3) if mask&(1<<k)];choices=[options(p,k,geo,mask) for k in kinds]
        best=None;bestscore=float('inf')
        for combination in itertools.product(*choices):
            score=sum(c['score'] for c in combination)
            if score>=bestscore:continue
            if sum(len(c['selected'])+len(c['borrowed']) for c in combination)>64:continue
            occupied=[]
            for k,c in zip(kinds,combination):occupied.extend((k,i) for i in c['selected']);occupied.extend((b['pool'],b['socket']) for b in c['borrowed'])
            if len(occupied)!=len(set(occupied)):continue
            if any(geo.contact(a,b) for ca,cb in itertools.combinations(combination,2) for a in ca['objects'] for b in cb['objects']):continue
            best,bestscore=combination,score
        if best is None:
            p['plans'][mask]=dict(selected=[[],[],[]],variants=[-1]*3,racks=0,native_only=True,
                native_reason='准确原包挂位不足，拒绝重叠或无支撑的混挂')
            audit.append(dict(mask=mask,native_only=True));continue
        plan=p['plans'][mask];plan['selected']=[[],[],[]];plan['partition_boxes']={};borrow=[]
        for k,c in zip(kinds,best):
            plan['selected'][k]=c['selected'];borrow.extend(c['borrowed'])
            if c['selected'] and not p['groups'][k]['skeletal'] and len(c['selected'])!=len(p['groups'][k]['sockets']):plan['partition_boxes'][str(k)]=c['boxes']
        if borrow:
            plan['borrowed_positions']=borrow;plan['full_borrowed_kinds']=sum(1<<k for k,c in zip(kinds,best) if c['borrowed'])
            for b in borrow:plan['racks']|=1<<b['pool']
        for pool,provider in enumerate(p['groups']):
            required=plan['selected'][pool]+[b['socket'] for b in borrow if b['pool']==pool]
            if required and not provider['skeletal'] and len(set(required))<len(provider['sockets']):
                plan['partition_boxes'][str(pool)]=boxes_for(provider,required)
            else:plan['partition_boxes'].pop(str(pool),None)
        audit.append(dict(mask=mask,native_only=False,score=bestscore,counts=[len(x) for x in plan['selected']],borrowed=borrow))
    return audit
